import importlib.util
import json
import time
from pathlib import Path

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
