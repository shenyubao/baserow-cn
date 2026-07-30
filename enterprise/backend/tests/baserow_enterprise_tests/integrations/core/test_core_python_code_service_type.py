from django.test import override_settings

import pytest
from cryptography.fernet import Fernet

from baserow.contrib.automation.nodes.tasks import dispatch_node_celery_task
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
        ENTERPRISE_PYTHON_RUNNER_ENABLED=True,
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
    with override_settings(
        ENTERPRISE_PYTHON_RUNNER_ENCRYPTION_KEYS=[new_key, old_key]
    ):
        assert decrypt_registry_secret(encrypted) == "secret-token"
        rotated = encrypt_registry_secret(decrypt_registry_secret(encrypted))
    with override_settings(ENTERPRISE_PYTHON_RUNNER_ENCRYPTION_KEYS=[new_key]):
        assert decrypt_registry_secret(rotated) == "secret-token"
