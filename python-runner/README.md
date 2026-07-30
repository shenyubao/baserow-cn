# Baserow Python Runner

The runner must connect to a dedicated rootless Docker daemon. Do not mount the
host rootful `/var/run/docker.sock`. Configure `DOCKER_HOST` with the rootless
daemon socket or a TLS-protected remote Docker endpoint.

Code containers which have network access enabled use Docker's `bridge` network
by default and can reach any destination permitted by the runner host, including
private networks. Set `PYTHON_RUNNER_EGRESS_NETWORK` to another Docker network
when a deployment needs custom routing or egress filtering. Images with network
access disabled always use Docker's `none` network.

The bootstrap redirects ordinary user stdout/stderr and reserves the attached
stdout channel for the JSON result protocol. Successful user logs are discarded.
