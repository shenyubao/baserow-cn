import uuid

from django.test import override_settings

import pytest
from cryptography.fernet import Fernet

from baserow.contrib.automation.action_scopes import WorkflowActionScopeType
from baserow.contrib.automation.nodes.actions import UpdateAutomationNodeActionType
from baserow.contrib.automation.nodes.tasks import dispatch_node_celery_task
from baserow.core.action.handler import ActionHandler
from baserow.test_utils.pytest_conftest import FakeDispatchContext
from baserow_enterprise.apps import register_python_runner_features
from baserow_enterprise.python_runner.crypto import (
    decrypt_registry_secret,
    encrypt_registry_secret,
)
from baserow_enterprise.python_runner.models import PythonRuntimeImage

pytestmark = pytest.mark.django_db


class FakePythonRunner:
    def __init__(self):
        self.calls = []

    def execute(self, image, context, code):
        self.calls.append((image, context, code))
        return {"message": "ok", "input": context}


@pytest.fixture
def python_runner_registered(
    mutable_automation_node_type_registry,
    mutable_service_type_registry,
):
    mutable_automation_node_type_registry.registry.pop("python_code", None)
    mutable_service_type_registry.registry.pop("python_code", None)
    with override_settings(
        ENTERPRISE_PYTHON_RUNNER_URL="https://runner.example.com",
        ENTERPRISE_PYTHON_RUNNER_SHARED_SECRET="secret",
        ENTERPRISE_PYTHON_RUNNER_ENCRYPTION_KEYS=["key"],
    ):
        register_python_runner_features()
        yield


def test_python_code_dispatch_matches_javascript_result_shape(
    enterprise_data_fixture, monkeypatch, python_runner_registered
):
    image = PythonRuntimeImage.objects.create(
        name="Base",
        repository="example/python",
        tag="3.14-base",
        digest="sha256:" + "a" * 64,
        verification_status=PythonRuntimeImage.VerificationStatus.VERIFIED,
        is_selectable=True,
    )
    service = enterprise_data_fixture.create_enterprise_core_python_code_service(
        code="def main(context): return {'message': 'ok', 'input': context}",
        runtime_image=image,
        runtime_image_ref=image.canonical_reference,
    )
    service.injections.create(name="value", formula="get('value')")
    runner = FakePythonRunner()
    monkeypatch.setattr(
        "baserow_enterprise.integrations.core.service_types.get_python_runner",
        lambda: runner,
    )

    dispatch_result = service.get_type().dispatch(
        service, FakeDispatchContext(context={"value": 42})
    )

    assert dispatch_result.data == {"message": "ok", "input": {"value": 42}}
    assert "result" not in dispatch_result.data
    assert runner.calls == [
        (
            image,
            {"value": 42},
            "def main(context): return {'message': 'ok', 'input': context}",
        )
    ]


def test_python_code_uses_existing_automation_queue():
    assert dispatch_node_celery_task.queue == "automation_workflow"


@pytest.mark.undo_redo
def test_python_runtime_image_is_serializable_in_node_update_action(
    enterprise_data_fixture, python_runner_registered, settings
):
    settings.DEBUG = True
    session_id = str(uuid.uuid4())
    user = enterprise_data_fixture.create_user(session_id=session_id)
    workspace = enterprise_data_fixture.create_workspace(user=user)
    enterprise_data_fixture.enable_enterprise()
    automation = enterprise_data_fixture.create_automation_application(
        workspace=workspace
    )
    workflow = enterprise_data_fixture.create_automation_workflow(
        user, automation=automation
    )
    original_image = PythonRuntimeImage.objects.create(
        name="Original",
        repository="example/python",
        tag="original",
    )
    new_image = PythonRuntimeImage.objects.create(
        name="New",
        repository="example/python",
        tag="new",
    )
    service = enterprise_data_fixture.create_enterprise_core_python_code_service(
        runtime_image=original_image
    )
    node = enterprise_data_fixture.create_automation_node(
        workflow=workflow,
        type="python_code",
        service=service,
    )

    UpdateAutomationNodeActionType.do(
        user,
        node.id,
        {"service": {"runtime_image": new_image}},
    )

    service.refresh_from_db()
    assert service.runtime_image == new_image

    ActionHandler.undo(user, [WorkflowActionScopeType.value(workflow.id)], session_id)
    service.refresh_from_db()
    assert service.runtime_image == original_image

    ActionHandler.redo(user, [WorkflowActionScopeType.value(workflow.id)], session_id)
    service.refresh_from_db()
    assert service.runtime_image == new_image


def test_verified_runtime_image_digest_is_immutable():
    image = PythonRuntimeImage.objects.create(
        name="Base",
        repository="example/python",
        tag="base",
        digest="sha256:" + "a" * 64,
        verification_status=PythonRuntimeImage.VerificationStatus.VERIFIED,
    )
    image.digest = "sha256:" + "b" * 64

    with pytest.raises(Exception, match="verified digest"):
        image.save()


def test_runtime_image_allows_network_by_default():
    image = PythonRuntimeImage.objects.create(
        name="Base",
        repository="example/python",
        tag="base",
    )

    assert image.allow_network is True


def test_registry_credentials_support_key_rotation():
    old_key = Fernet.generate_key().decode()
    new_key = Fernet.generate_key().decode()
    with override_settings(ENTERPRISE_PYTHON_RUNNER_ENCRYPTION_KEYS=[old_key]):
        encrypted = encrypt_registry_secret("secret-token")
    with override_settings(ENTERPRISE_PYTHON_RUNNER_ENCRYPTION_KEYS=[new_key, old_key]):
        assert decrypt_registry_secret(encrypted) == "secret-token"
        rotated = encrypt_registry_secret(decrypt_registry_secret(encrypted))
    with override_settings(ENTERPRISE_PYTHON_RUNNER_ENCRYPTION_KEYS=[new_key]):
        assert decrypt_registry_secret(rotated) == "secret-token"
