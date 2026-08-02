"""Tests for the user-facing GET /assistant/available-skills/ endpoint."""

from pathlib import Path

import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from baserow_enterprise.assistant.models import UserSkillConfig
from baserow_enterprise.assistant.skills import Skill


def _stub_skill(name, description):
    return Skill(name=name, description=description, path=Path("/tmp"), content="")


@pytest.mark.django_db(transaction=True)
def test_available_skills_endpoint_returns_allowed_skills(
    enterprise_data_fixture, enable_enterprise, monkeypatch
):
    user, token = enterprise_data_fixture.create_user_and_token()
    workspace = enterprise_data_fixture.create_workspace(users=[user])

    monkeypatch.setattr(
        "baserow_enterprise.assistant.skills.discover_all_skills",
        lambda: {
            "alpha": _stub_skill("alpha", "Alpha skill"),
            "beta": _stub_skill("beta", "Beta skill"),
        },
    )

    response = APIClient().get(
        reverse("assistant:available_skills"),
        data={"workspace_id": workspace.id},
        HTTP_AUTHORIZATION=f"JWT {token}",
    )
    assert response.status_code == 200, response.json()
    assert response.json() == [
        {"name": "alpha", "description": "Alpha skill"},
        {"name": "beta", "description": "Beta skill"},
    ]


@pytest.mark.django_db(transaction=True)
def test_available_skills_endpoint_respects_user_allowlist(
    enterprise_data_fixture, enable_enterprise, monkeypatch
):
    user, token = enterprise_data_fixture.create_user_and_token()
    workspace = enterprise_data_fixture.create_workspace(users=[user])

    monkeypatch.setattr(
        "baserow_enterprise.assistant.skills.discover_all_skills",
        lambda: {
            "alpha": _stub_skill("alpha", "Alpha skill"),
            "beta": _stub_skill("beta", "Beta skill"),
        },
    )
    UserSkillConfig.objects.create(user=user, allowlist=["beta"], denylist=[])

    response = APIClient().get(
        reverse("assistant:available_skills"),
        data={"workspace_id": workspace.id},
        HTTP_AUTHORIZATION=f"JWT {token}",
    )
    assert response.status_code == 200, response.json()
    assert response.json() == [{"name": "beta", "description": "Beta skill"}]


@pytest.mark.django_db(transaction=True)
def test_available_skills_endpoint_returns_empty_when_no_skills_configured(
    enterprise_data_fixture, enable_enterprise, monkeypatch
):
    user, token = enterprise_data_fixture.create_user_and_token()
    workspace = enterprise_data_fixture.create_workspace(users=[user])

    monkeypatch.setattr(
        "baserow_enterprise.assistant.skills.discover_all_skills",
        lambda: {},
    )

    response = APIClient().get(
        reverse("assistant:available_skills"),
        data={"workspace_id": workspace.id},
        HTTP_AUTHORIZATION=f"JWT {token}",
    )
    assert response.status_code == 200, response.json()
    assert response.json() == []


@pytest.mark.django_db(transaction=True)
def test_available_skills_endpoint_rejects_user_not_in_workspace(
    enterprise_data_fixture, enable_enterprise
):
    user, token = enterprise_data_fixture.create_user_and_token()
    other_user, _ = enterprise_data_fixture.create_user_and_token()
    workspace = enterprise_data_fixture.create_workspace(users=[other_user])

    response = APIClient().get(
        reverse("assistant:available_skills"),
        data={"workspace_id": workspace.id},
        HTTP_AUTHORIZATION=f"JWT {token}",
    )
    assert response.status_code == 400
    body = response.json()
    assert body["error"] == "ERROR_USER_NOT_IN_GROUP"
