import hashlib
import hmac
import json
import math
import os
import re
import subprocess  # nosec
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SHARED_SECRET = os.environ.get("PYTHON_RUNNER_SHARED_SECRET", "")
PORT = int(os.environ.get("PYTHON_RUNNER_PORT", "8080"))
MAX_CONCURRENCY = int(os.environ.get("PYTHON_RUNNER_MAX_CONCURRENCY", "4"))
EGRESS_NETWORK = os.environ.get("PYTHON_RUNNER_EGRESS_NETWORK", "bridge")
SYSTEM_IMAGE_COSIGN_KEY = os.environ.get("PYTHON_RUNNER_SYSTEM_IMAGE_COSIGN_KEY", "")
COSIGN_IMAGE = os.environ.get(
    "PYTHON_RUNNER_COSIGN_IMAGE", "gcr.io/projectsigstore/cosign:v2.5.2"
)
SYSTEM_IMAGE_CERTIFICATE_IDENTITY_REGEXP = os.environ.get(
    "PYTHON_RUNNER_SYSTEM_IMAGE_CERTIFICATE_IDENTITY_REGEXP",
    r"https://github\.com/.+/.github/workflows/publish-release-images\.yml@refs/.+",
)
SYSTEM_IMAGE_CERTIFICATE_OIDC_ISSUER = os.environ.get(
    "PYTHON_RUNNER_SYSTEM_IMAGE_CERTIFICATE_OIDC_ISSUER",
    "https://token.actions.githubusercontent.com",
)
IMAGE_RE = re.compile(r"^[a-zA-Z0-9./:_-]+@sha256:[a-f0-9]{64}$")
REPLAY_TTL = 300
MAX_BODY = 2 * 1024 * 1024
RESULT_LIMIT = 1024 * 1024
MIN_INTEGER = -(2**63)
MAX_INTEGER = 2**64 - 1
semaphore = threading.BoundedSemaphore(MAX_CONCURRENCY)
replay_cache = {}
replay_lock = threading.Lock()

BOOTSTRAP = r"""
import contextlib, io, json, math, sys, traceback
payload = json.load(sys.stdin)
protocol_stdout = sys.stdout
try:
    namespace = {}
    logs_out, logs_err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(logs_out), contextlib.redirect_stderr(logs_err):
        exec(compile(payload["code"], "<baserow-python-code>", "exec"), namespace)
        main = namespace.get("main")
        if not callable(main):
            raise TypeError("The code must define a callable main(context).")
        result = main(payload["context"])
    print(json.dumps({"result": result}, allow_nan=False, separators=(",", ":")), file=protocol_stdout)
except BaseException as exc:
    print(json.dumps({"error": {"code": "user_error", "message": str(exc)[:1000]}}), file=protocol_stdout)
"""


def docker(*args, input_data=None, timeout=30, check=True):
    return subprocess.run(  # noqa: S603
        ["docker", *args],
        input=input_data,
        capture_output=True,
        timeout=timeout,
        check=check,
    )


def cleanup_orphans():
    result = docker(
        "ps", "-aq", "--filter", "label=baserow.python-runner=true", check=False
    )
    ids = result.stdout.decode().split()
    if ids:
        docker("rm", "-f", *ids, check=False)


def validate_result(value, depth=0):
    if depth > 64:
        raise ValueError("The result exceeds the maximum nesting depth.")
    if value is None or isinstance(value, (str, bool)):
        return
    if isinstance(value, int):
        if not MIN_INTEGER <= value <= MAX_INTEGER:
            raise ValueError("The result contains an integer outside the supported range.")
        return
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("The result contains a non-finite number.")
        return
    if isinstance(value, list):
        for child in value:
            validate_result(child, depth + 1)
        return
    if isinstance(value, dict):
        for key, child in value.items():
            if not isinstance(key, str):
                raise ValueError("The result contains a non-string object key.")
            validate_result(child, depth + 1)
        return
    raise ValueError("The result contains a value which is not JSON serializable.")


def read_result(data):
    if len(data) > RESULT_LIMIT:
        raise ValueError("The code result exceeds 1 MiB.")
    lines = [line for line in data.splitlines() if line.strip()]
    if not lines:
        raise ValueError("The code did not return a result.")
    return json.loads(lines[-1])


def execute(payload):
    image = payload.get("image", "")
    if not IMAGE_RE.fullmatch(image):
        raise ValueError("An exact image digest is required.")
    timeout = min(max(int(payload.get("timeout_seconds", 30)), 1), 120)
    profile = payload.get("resource_profile", "base")
    memory = {"base": "256m", "data": "768m", "private": "1g"}.get(profile, "256m")
    cpus = "2" if profile == "private" else "1"
    name = f"baserow-python-{payload['execution_id']}"
    network = EGRESS_NETWORK if payload.get("allow_network") else "none"
    command = [
        "create", "--name", name, "--label", "baserow.python-runner=true",
        "--user", "65532:65532", "--read-only", "--tmpfs", "/tmp:rw,noexec,nosuid,size=64m",
        "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
        "--pids-limit", "64", "--ulimit", "nofile=128:128",
        "--memory", memory, "--memory-swap", memory, "--cpus", cpus,
        "--network", network, "--entrypoint", payload["python_executable"],
        "-i", image, "-I", "-c", BOOTSTRAP,
    ]
    try:
        docker(*command)
        request = json.dumps(
            {"code": payload["code"], "context": payload["context"]},
            allow_nan=False,
        ).encode()
        try:
            completed = docker(
                "start", "-a", "-i", name, input_data=request, timeout=timeout
            )
        except subprocess.TimeoutExpired:
            docker("kill", name, check=False)
            raise TimeoutError("The code timed out.")
        state = json.loads(
            docker("inspect", "--format", "{{json .State}}", name).stdout
        )
        if state.get("OOMKilled"):
            raise MemoryError("The code exceeded the memory limit.")
        response = read_result(completed.stdout)
    finally:
        docker("rm", "-f", name, check=False)
    if "error" in response:
        return response
    result = response.get("result")
    if not isinstance(result, dict):
        raise ValueError("The code must return an object.")
    validate_result(result)
    encoded = json.dumps(result, allow_nan=False, separators=(",", ":")).encode()
    if len(encoded) > RESULT_LIMIT:
        raise ValueError("The code result exceeds 1 MiB.")
    return {"result": result}


def verify_image(payload):
    reference = f"{payload['repository']}:{payload['tag']}"
    registry = payload.get("registry")
    if registry and registry.get("username"):
        login = docker(
            "login",
            registry["url"],
            "--username",
            registry["username"],
            "--password-stdin",
            input_data=registry.get("password", "").encode(),
            timeout=30,
            check=False,
        )
        if login.returncode != 0:
            raise ValueError("The private registry credentials were rejected.")
    try:
        docker("pull", reference, timeout=180)
    finally:
        if registry:
            docker("logout", registry["url"], check=False)
    inspect = json.loads(docker("image", "inspect", reference).stdout)[0]
    digests = inspect.get("RepoDigests") or []
    if not digests:
        raise ValueError("The registry did not return an immutable digest.")
    canonical = digests[0]
    if payload.get("is_system"):
        cosign_command = ["run", "--rm"]
        if SYSTEM_IMAGE_COSIGN_KEY:
            cosign_command.extend(
                [
                    "-v",
                    f"{SYSTEM_IMAGE_COSIGN_KEY}:/key:ro",
                    COSIGN_IMAGE,
                    "verify",
                    "--key",
                    "/key",
                    canonical,
                ]
            )
        else:
            cosign_command.extend(
                [
                    COSIGN_IMAGE,
                    "verify",
                    "--certificate-identity-regexp",
                    SYSTEM_IMAGE_CERTIFICATE_IDENTITY_REGEXP,
                    "--certificate-oidc-issuer",
                    SYSTEM_IMAGE_CERTIFICATE_OIDC_ISSUER,
                    canonical,
                ]
            )
        docker(*cosign_command, timeout=60)
    version = docker(
        "run", "--rm", "--entrypoint", payload["python_executable"],
        canonical, "--version", timeout=20
    )
    return {
        "digest": canonical.rsplit("@", 1)[1],
        "python_version": (version.stdout or version.stderr).decode().strip(),
    }


def verify_auth(headers, body):
    timestamp = headers.get("X-Baserow-Timestamp", "")
    execution_id = headers.get("X-Baserow-Execution-Id", "")
    signature = headers.get("X-Baserow-Signature", "")
    try:
        timestamp_value = int(timestamp)
    except ValueError:
        return False
    if abs(time.time() - timestamp_value) > REPLAY_TTL or not execution_id:
        return False
    signed = "\n".join(
        [timestamp, execution_id, hashlib.sha256(body).hexdigest()]
    ).encode()
    expected = hmac.new(SHARED_SECRET.encode(), signed, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(signature, expected):
        return False
    now = time.time()
    with replay_lock:
        for key, created in list(replay_cache.items()):
            if now - created > REPLAY_TTL:
                del replay_cache[key]
        if execution_id in replay_cache:
            return False
        replay_cache[execution_id] = now
    return True


class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, value):
        body = json.dumps(value, separators=(",", ":")).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path != "/ready":
            return self.send_json(404, {"error": {"message": "Not found."}})
        result = docker("info", "--format", "{{json .}}", check=False)
        details = {}
        if result.returncode == 0:
            details = json.loads(result.stdout)
        security_options = " ".join(details.get("SecurityOptions") or [])
        checks = {
            "docker": result.returncode == 0,
            "rootless": "rootless" in security_options,
            "cgroup_v2": str(details.get("CgroupVersion")) == "2",
            "memory_limit": bool(details.get("MemoryLimit")),
            "pids_limit": bool(details.get("PidsLimit")),
        }
        ready = all(
            checks[name] for name in ("docker", "memory_limit", "pids_limit")
        )
        return self.send_json(200 if ready else 503, {"ready": ready, "checks": checks})

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0 or length > MAX_BODY:
            return self.send_json(413, {"error": {"message": "Request too large."}})
        body = self.rfile.read(length)
        if not SHARED_SECRET or not verify_auth(self.headers, body):
            return self.send_json(401, {"error": {"message": "Invalid authentication."}})
        try:
            payload = json.loads(body)
            if not semaphore.acquire(timeout=5):
                return self.send_json(503, {"error": {"message": "Runner is busy."}})
            try:
                if self.path == "/v1/executions":
                    response = execute(payload)
                elif self.path == "/v1/images/verify":
                    response = verify_image(payload)
                else:
                    return self.send_json(404, {"error": {"message": "Not found."}})
            finally:
                semaphore.release()
            return self.send_json(200, response)
        except TimeoutError as exc:
            return self.send_json(408, {"error": {"code": "timeout", "message": str(exc)}})
        except MemoryError as exc:
            return self.send_json(422, {"error": {"code": "oom", "message": str(exc)}})
        except subprocess.CalledProcessError:
            return self.send_json(
                500,
                {"error": {"code": "runner_error", "message": "Container execution failed."}},
            )
        except Exception as exc:
            return self.send_json(
                422, {"error": {"code": "invalid_result", "message": str(exc)[:1000]}}
            )

    def log_message(self, format, *args):
        return


if __name__ == "__main__":
    cleanup_orphans()
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
