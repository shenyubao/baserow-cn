"""Tests for the assistant.skills module helpers used by the Kuma slash menu."""

import pytest

from baserow_enterprise.assistant.models import UserSkillConfig
from baserow_enterprise.assistant.skills import list_user_skills


def _stub_skill(name, description):
    from pathlib import Path

    from baserow_enterprise.assistant.skills import Skill

    return Skill(name=name, description=description, path=Path("/tmp"), content="")


@pytest.mark.django_db(transaction=True)
def test_list_user_skills_returns_allowed_skills_sorted_by_name(
    data_fixture, monkeypatch
):
    user = data_fixture.create_user()
    workspace = data_fixture.create_workspace(users=[user])

    monkeypatch.setattr(
        "baserow_enterprise.assistant.skills.discover_all_skills",
        lambda: {
            "alpha": _stub_skill("alpha", "Alpha skill"),
            "beta": _stub_skill("beta", "Beta skill"),
        },
    )

    UserSkillConfig.objects.create(user=user, allowlist=["beta"], denylist=[])

    result = list_user_skills(user, workspace)
    assert [item["name"] for item in result] == ["beta"]
    assert result[0]["description"] == "Beta skill"


@pytest.mark.django_db(transaction=True)
def test_list_user_skills_returns_empty_when_no_skills_configured(
    data_fixture, monkeypatch
):
    user = data_fixture.create_user()
    workspace = data_fixture.create_workspace(users=[user])

    monkeypatch.setattr(
        "baserow_enterprise.assistant.skills.discover_all_skills",
        lambda: {},
    )

    assert list_user_skills(user, workspace) == []


@pytest.mark.django_db(transaction=True)
def test_list_user_skills_denylist_excludes_only_denied_skills(
    data_fixture, monkeypatch
):
    user = data_fixture.create_user()
    workspace = data_fixture.create_workspace(users=[user])

    monkeypatch.setattr(
        "baserow_enterprise.assistant.skills.discover_all_skills",
        lambda: {
            "alpha": _stub_skill("alpha", "Alpha skill"),
            "beta": _stub_skill("beta", "Beta skill"),
        },
    )

    UserSkillConfig.objects.create(user=user, allowlist=[], denylist=["alpha"])

    result = list_user_skills(user, workspace)
    assert [item["name"] for item in result] == ["beta"]
