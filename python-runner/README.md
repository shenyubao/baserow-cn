# Baserow Python Runner

Docker Compose starts a dedicated Docker-in-Docker daemon for the runner by
default. The backend and Celery services never mount the host
`/var/run/docker.sock`. The daemon only joins a dedicated internal control
network shared with the runner and a dedicated egress network used to pull and
run images. A deployment can still override `DOCKER_HOST` to use a separately
managed daemon.

Code containers which have network access enabled use Docker's `bridge` network
by default and can reach any destination permitted by the runner host, including
private networks. Set `PYTHON_RUNNER_EGRESS_NETWORK` to another Docker network
when a deployment needs custom routing or egress filtering. Images with network
access disabled always use Docker's `none` network.

The bootstrap redirects ordinary user stdout/stderr and reserves the attached
stdout channel for the JSON result protocol. Successful user logs are discarded.
