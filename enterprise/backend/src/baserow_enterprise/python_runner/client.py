import hashlib
import hmac
import json
import time
import uuid
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from django.conf import settings

from .crypto import decrypt_registry_secret
from .exceptions import (
    PythonRunnerExecutionError,
    PythonRunnerImproperlyConfigured,
    PythonRunnerResultError,
)
from .models import PythonRuntimeImage


class PythonRunnerClient:
    def __init__(self):
        self.url = getattr(settings, "ENTERPRISE_PYTHON_RUNNER_URL", "").rstrip("/")
        self.secret = getattr(settings, "ENTERPRISE_PYTHON_RUNNER_SHARED_SECRET", "")

    def _request(self, path: str, payload: dict, timeout: int) -> dict:
        if not self.url or not self.secret:
            raise PythonRunnerImproperlyConfigured(
                "The Python runner URL or shared secret is not configured."
            )
        body = json.dumps(payload, separators=(",", ":"), allow_nan=False).encode()
        timestamp = str(int(time.time()))
        execution_id = payload["execution_id"]
        signature_payload = b"\n".join(
            [timestamp.encode(), execution_id.encode(), hashlib.sha256(body).hexdigest().encode()]
        )
        signature = hmac.new(
            self.secret.encode(), signature_payload, hashlib.sha256
        ).hexdigest()
        request = Request(
            f"{self.url}{path}",
            data=body,
            method="POST",
            headers={
                "Content-Type": "application/json",
                "X-Baserow-Timestamp": timestamp,
                "X-Baserow-Execution-Id": execution_id,
                "X-Baserow-Signature": signature,
            },
        )
        try:
            with urlopen(request, timeout=timeout) as response:  # nosec B310
                data = json.load(response)
        except HTTPError as exc:
            try:
                detail = json.load(exc)
                message = detail.get("error", {}).get("message", "Python runner failed.")
            except Exception:
                message = "Python runner failed."
            raise PythonRunnerExecutionError(message) from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise PythonRunnerExecutionError("The Python runner is unavailable.") from exc
        except (ValueError, TypeError) as exc:
            raise PythonRunnerResultError("The Python runner returned an invalid response.") from exc
        return data

    def execute(
        self, image: PythonRuntimeImage, context: dict[str, Any], code: str
    ) -> dict[str, Any]:
        payload = {
            "execution_id": str(uuid.uuid4()),
            "image": image.canonical_reference,
            "python_executable": image.python_executable,
            "code": code,
            "context": context,
            "timeout_seconds": image.timeout_seconds,
            "resource_profile": image.resource_profile,
            "allow_network": image.allow_network,
        }
        response = self._request(
            "/v1/executions", payload, timeout=image.timeout_seconds + 10
        )
        result = response.get("result")
        if not isinstance(result, dict):
            raise PythonRunnerResultError("The code must return an object.")
        return result

    def verify_image(self, image: PythonRuntimeImage) -> dict:
        payload = {
            "execution_id": str(uuid.uuid4()),
            "repository": image.repository,
            "tag": image.tag,
            "python_executable": image.python_executable,
            "is_system": image.is_system,
        }
        if image.registry_id:
            payload["registry"] = {
                "url": image.registry.url,
                "username": image.registry.username,
                "password": decrypt_registry_secret(
                    image.registry.encrypted_password
                ),
            }
        return self._request("/v1/images/verify", payload, timeout=180)


def get_python_runner() -> PythonRunnerClient:
    return PythonRunnerClient()
