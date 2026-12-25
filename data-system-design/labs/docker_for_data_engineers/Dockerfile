# syntax=docker/dockerfile:1

# --- Stage 1: Dependency / Artifact Builder ---
FROM python:3.12-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /build

# Isolate runtime virtualenv so final stage stays minimal
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY app/ /build/app/

# --- Stage 2: Hardened Non-Root Runtime ---
FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH"

# Create non-root UID 10001 user & writable output directory
RUN groupadd --gid 10001 dataeng \
    && useradd --uid 10001 --gid 10001 --shell /usr/sbin/nologin --create-home dataeng \
    && mkdir -p /app /var/lib/etl_output \
    && chown -R 10001:10001 /app /var/lib/etl_output

WORKDIR /app

COPY --from=builder --chown=10001:10001 /opt/venv /opt/venv
COPY --from=builder --chown=10001:10001 /build/app /app/app

USER 10001:10001

HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
    CMD python -c "import sys; sys.exit(0)"

ENTRYPOINT ["python", "/app/app/pipeline.py"]
