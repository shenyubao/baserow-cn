"""
Skills integration for the Baserow assistant.

Implements the standard markdown ``SKILL.md`` skill format (YAML frontmatter
with ``name``/``description`` plus Markdown instructions, optional resource
files) — the same shape used by pydantic-deep / Claude Code skills — without
depending on the pydantic-deep package.

A skill is a folder containing a ``SKILL.md`` file. Skills are loaded on
demand by the agent via three tools:

- ``list_skills``   — list available skill names + short descriptions
- ``load_skill``    — load the full SKILL.md instructions for one skill
- ``read_skill_resource`` — read a supplementary file from a skill folder

Skill *scripts* (executable ``.py``) are intentionally **not** supported:
running arbitrary code in a multi-tenant backend is unsafe. Only
documentation/resource files can be read.

Per-user allow/deny is enforced by ``UserSkillConfig`` (see ``models.py``).
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml
from django.conf import settings
from pydantic_ai import RunContext
from pydantic_ai.toolsets import FunctionToolset

from baserow_enterprise.assistant.models import UserSkillConfig

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Skill:
    """A discovered skill: its identity plus on-disk location."""

    name: str
    description: str
    path: Path  # directory containing SKILL.md
    content: str = ""  # full SKILL.md body (instructions)


def _get_skills_dir() -> str:
    """Return the configured skills directory, or empty string if disabled."""

    return getattr(settings, "BASEROW_SKILLS_DIR", "") or ""


def _parse_skill_md(skill_md: Path) -> tuple[str, str, str]:
    """
    Parse a ``SKILL.md`` file into ``(name, description, body)``.

    The file may start with a YAML frontmatter block delimited by ``---``
    lines. Falls back to the filename (minus extension) as the name when no
    frontmatter is present.
    """

    raw = skill_md.read_text(encoding="utf-8")
    name = skill_md.parent.name
    description = ""
    body = raw

    if raw.startswith("---"):
        # Split off the first --- ... --- block.
        parts = raw.split("---", 2)
        if len(parts) >= 3:
            frontmatter = parts[1]
            body = parts[2].lstrip("\n")
            try:
                meta = yaml.safe_load(frontmatter) or {}
                name = str(meta.get("name", name)).strip() or name
                description = str(meta.get("description", "")).strip()
            except yaml.YAMLError as exc:
                logger.warning("[assistant] Failed to parse skill frontmatter: %s", exc)

    return name, description, body


def discover_all_skills() -> dict[str, Skill]:
    """
    Discover every skill in ``BASEROW_SKILLS_DIR`` (unfiltered).

    Returns a dict keyed by skill name. Empty when the directory is disabled
    or unreadable.
    """

    skills_dir = _get_skills_dir()
    if not skills_dir:
        return {}

    root = Path(skills_dir)
    if not root.is_dir():
        logger.warning("[assistant] BASEROW_SKILLS_DIR does not exist: %s", skills_dir)
        return {}

    skills: dict[str, Skill] = {}
    for skill_md in root.rglob("SKILL.md"):
        try:
            name, description, body = _parse_skill_md(skill_md)
            if name in skills:
                logger.warning("[assistant] Duplicate skill name '%s'; skipping %s", name, skill_md)
                continue
            skills[name] = Skill(
                name=name, description=description, path=skill_md.parent, content=body
            )
        except OSError as exc:
            logger.warning("[assistant] Could not read skill %s: %s", skill_md, exc)

    return skills


def build_user_skill_config(user: Any) -> UserSkillConfig:
    """Return the ``UserSkillConfig`` for *user*, creating an empty one if
    absent (default = all skills allowed)."""

    config, _ = UserSkillConfig.objects.get_or_create(user=user)
    return config


def create_skills_toolset(user: Any) -> FunctionToolset | None:
    """
    Build a ``FunctionToolset`` of skill tools filtered by the user's config.

    Returns ``None`` when the skills directory is disabled, so callers can
    safely include the result in ``toolsets=[...]`` without branching.
    """

    all_skills = discover_all_skills()
    if not all_skills:
        return None

    config = build_user_skill_config(user)
    allowed = {
        name for name, skill in all_skills.items() if config.is_skill_allowed(name)
    }
    if not allowed:
        # User is allowed zero skills → no toolset.
        return None

    skills = {name: all_skills[name] for name in allowed}
    return _SkillsToolset(skills)


def build_skills_manifest(
    toolset: FunctionToolset | None,
    builtin_tools: str = "",
) -> str:
    """Return a compact ``<available_skills>`` manifest for the system prompt.

    Lists each available skill's name and description (frontmatter only), so
    the agent knows what it can load on demand. Returns empty string when
    skills are disabled.

    ``builtin_tools`` is an optional compact manifest of Baserow's built-in
    agent tools (database/builder/automation), appended under a separate
    section so the model is aware of them too.
    """

    if not isinstance(toolset, _SkillsToolset):
        return ""

    if not toolset._skills and not builtin_tools:
        return ""

    parts: list[str] = []
    if toolset._skills:
        lines = ["<available_skills>"]
        for name, skill in sorted(toolset._skills.items()):
            lines.append(f"- {name}: {skill.description}")
        lines.append("</available_skills>")
        parts.append("\n".join(lines))
        parts.append(
            "\nWhen a task falls within a skill's domain, call list_skills/load_skill "
            "to read its instructions and follow them."
        )

    if builtin_tools:
        parts.append("\n<built_in_tools>")
        parts.append(builtin_tools)
        parts.append(
            "\nThese Baserow built-in tools are always available. Use them directly "
            "(no load step required). switch_mode() toggles which subset is active."
        )
        parts.append("</built_in_tools>")

    return "\n".join(parts)


class _SkillsToolset(FunctionToolset):
    """A pydantic-ai toolset exposing skill discovery/loading for the agent."""

    def __init__(self, skills: dict[str, Skill]):
        super().__init__()
        self._skills = skills

        @self.tool
        async def list_skills(ctx: RunContext) -> str:
            """List all available skills with their short descriptions.

            Call this first to discover which skills can help with the current
            task. Returns skill names and one-line descriptions.
            """
            if not self._skills:
                return "No skills are available."
            lines = [f"- {name}: {s.description}" for name, s in sorted(self._skills.items())]
            return "\n".join(lines)

        @self.tool
        async def load_skill(ctx: RunContext, skill_name: str) -> str:
            """Load the full instructions for a specific skill.

            Call this when a task falls within a skill's domain to get its
            detailed guidance. Use the exact skill name from list_skills.
            """
            skill = self._skills.get(skill_name)
            if skill is None:
                available = ", ".join(sorted(self._skills)) or "none"
                return f"Skill '{skill_name}' not found. Available: {available}."
            return skill.content

        @self.tool
        async def read_skill_resource(ctx: RunContext, skill_name: str, resource: str) -> str:
            """Read a supplementary file (template, doc, data) from a skill.

            Resource paths are relative to the skill folder (e.g.
            "checklist.md" or "templates/pytest.py"). Scripts are not executed.
            """
            skill = self._skills.get(skill_name)
            if skill is None:
                return f"Skill '{skill_name}' not found."
            target = (skill.path / resource).resolve()
            # Prevent path traversal outside the skill folder.
            if target != skill.path.resolve() and skill.path.resolve() not in target.parents:
                return f"Resource '{resource}' is outside the skill folder."
            if not target.is_file():
                return f"Resource '{resource}' not found in skill '{skill_name}'."
            try:
                return target.read_text(encoding="utf-8")
            except OSError as exc:
                return f"Failed to read resource: {exc}"


def list_user_skills(user: Any, workspace: Any) -> list[dict[str, str]]:
    """Return skill metadata for *user* in *workspace*, filtered by their allow/deny config.

    Each entry contains ``name`` and ``description``. Results are sorted by
    ``name`` ascending. Returns an empty list when the skills directory is
    disabled or the user is not allowed any skill.
    """

    all_skills = discover_all_skills()
    if not all_skills:
        return []

    config = build_user_skill_config(user)
    allowed_names = sorted(
        name for name in all_skills if config.is_skill_allowed(name)
    )
    return [
        {"name": name, "description": all_skills[name].description}
        for name in allowed_names
    ]


def load_skill_toolset_for_user(
    user: Any, requested_skills: list[str]
) -> tuple["FunctionToolset | None", list[str]]:
    """Build a per-message skill toolset for *user*.

    Returns ``(toolset, resolved_names)``. ``resolved_names`` is the
    intersection of *requested_skills* with skills the user is allowed to
    load, in their original order. Returns ``(None, [])`` when nothing
    matches so callers can pass the result through to
    ``agent.run_stream`` without special-casing.
    """

    all_skills = discover_all_skills()
    if not all_skills or not requested_skills:
        return None, []

    config = build_user_skill_config(user)
    resolved: list[str] = []
    for name in requested_skills:
        if name in all_skills and config.is_skill_allowed(name) and name not in resolved:
            resolved.append(name)
    if not resolved:
        return None, []

    skills = {name: all_skills[name] for name in resolved}
    return _SkillsToolset(skills), resolved
