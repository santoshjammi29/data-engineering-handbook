# Hardened Multi-Stage Docker Images

Both [`Dockerfile.api`](Dockerfile.api) and [`Dockerfile.frontend`](Dockerfile.frontend) follow banking container security controls (`CTRL-17`, `CTRL-19`, `CTRL-26`):

1. **Pinned Base Images**: `python:3.11.11-slim-bookworm` and pinned `ghcr.io/astral-sh/uv:0.5.14` (pin by SHA256 digest in production CI).
2. **Multi-Stage Build**: Build tooling (`uv`) stays in the `builder` stage and is excluded from the final `runtime` image.
3. **Non-Root Execution**: Dedicated `appuser` (`UID 10001`, `GID 10001`) with `/usr/sbin/nologin`.
4. **Deterministic Dependencies**: `uv sync --frozen --no-dev` guarantees lockfile parity.
5. **Healthchecks**: Built-in stdlib Python health probes (no `curl` needed inside runtime images).

## Local Build Commands

```bash
cd /Users/santosh/Documents/antigravity/data-engineering-handbook/python-fullstack-engineering
docker build -f infrastructure/docker/Dockerfile.api -t bdeip-api:local .
docker build -f infrastructure/docker/Dockerfile.frontend -t bdeip-frontend:local .
```
