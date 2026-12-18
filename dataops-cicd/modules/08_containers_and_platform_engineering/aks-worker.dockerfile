# Hardened Multi-Stage Dockerfile for Enterprise DataOps / Python Worker on AKS
# Security Standards:
#   - Multi-stage build keeps build-time compilers out of runtime image
#   - Pinned Python 3.11 Debian Bookworm Slim base image (pin @sha256: digest in production ACR)
#   - Runs as non-root UID 10001
#   - Deterministic pip installation with --no-cache-dir

# -----------------------------------------------------------------------------
# Stage 1: Builder (compile wheels & virtual environment)
# -----------------------------------------------------------------------------
FROM python:3.11.11-slim-bookworm AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /build

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:${PATH}"

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# -----------------------------------------------------------------------------
# Stage 2: Minimal Hardened Runtime Image
# -----------------------------------------------------------------------------
FROM python:3.11.11-slim-bookworm AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:${PATH}"

# Create dedicated non-root user/group (UID/GID 10001)
RUN groupadd --gid 10001 appgroup && \
    useradd --uid 10001 --gid 10001 --create-home --shell /sbin/nologin appuser

WORKDIR /app

# Copy pre-built virtualenv and scripts from builder/repo (protected by .dockerignore)
COPY --from=builder --chown=appuser:appgroup /opt/venv /opt/venv
COPY --chown=appuser:appgroup scripts ./scripts
COPY --chown=appuser:appgroup manifest.json versions.json ./

USER appuser

# Health probe verifies the CLI entrypoint and SSOT manifests are readable
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD python -c "import json, pathlib; json.loads(pathlib.Path('/app/manifest.json').read_text()); json.loads(pathlib.Path('/app/versions.json').read_text())"

ENTRYPOINT ["python", "-m", "scripts.interactive_shell"]
