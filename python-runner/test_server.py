import importlib.util
import json
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

spec = importlib.util.spec_from_file_location(
    "python_runner_server", Path(__file__).with_name("server.py")
)
server = importlib.util.module_from_spec(spec)
spec.loader.exec_module(server)


def test_validate_result_accepts_nested_json_object():
    server.validate_result({"message": "ok", "values": [1, True, None]})


def test_validate_result_rejects_oversized_integer():
    with pytest.raises(ValueError, match="integer"):
        server.validate_result({"value": 2**64})


def test_hmac_authentication_rejects_replay(monkeypatch):
    monkeypatch.setattr(server, "SHARED_SECRET", "secret")
    server.replay_cache.clear()
    body = json.dumps({"execution_id": "id"}).encode()
    timestamp = str(int(time.time()))
    import hashlib
    import hmac

    signed = "\n".join(
        [timestamp, "id", hashlib.sha256(body).hexdigest()]
    ).encode()
    headers = {
        "X-Baserow-Timestamp": timestamp,
        "X-Baserow-Execution-Id": "id",
        "X-Baserow-Signature": hmac.new(
            b"secret", signed, hashlib.sha256
        ).hexdigest(),
    }

    assert server.verify_auth(headers, body) is True
    assert server.verify_auth(headers, body) is False


def test_system_image_verification_uses_keyless_github_identity(monkeypatch):
    calls = []
    digest = "sha256:" + "a" * 64
    canonical = f"example/python@{digest}"

    def fake_docker(*args, **kwargs):
        calls.append(args)
        if args[:2] == ("image", "inspect"):
            return SimpleNamespace(
                stdout=json.dumps([{"RepoDigests": [canonical]}]).encode(),
                stderr=b"",
                returncode=0,
            )
        if "--entrypoint" in args:
            return SimpleNamespace(
                stdout=b"Python 3.14.0\n", stderr=b"", returncode=0
            )
        return SimpleNamespace(stdout=b"", stderr=b"", returncode=0)

    monkeypatch.setattr(server, "docker", fake_docker)
    monkeypatch.setattr(server, "SYSTEM_IMAGE_COSIGN_KEY", "")

    result = server.verify_image(
        {
            "repository": "example/python",
            "tag": "base",
            "python_executable": "/usr/local/bin/python",
            "is_system": True,
        }
    )

    assert result == {"digest": digest, "python_version": "Python 3.14.0"}
    assert (
        "run",
        "--rm",
        "gcr.io/projectsigstore/cosign",
        "verify",
        "--certificate-identity-regexp",
        server.SYSTEM_IMAGE_CERTIFICATE_IDENTITY_REGEXP,
        "--certificate-oidc-issuer",
        server.SYSTEM_IMAGE_CERTIFICATE_OIDC_ISSUER,
        canonical,
    ) in calls
