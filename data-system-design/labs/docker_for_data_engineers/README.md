# Docker for Data Engineers — Hands-On Local Pipeline Lab

> **Purpose:** Bridge local laptop Python ETL scripts to reproducible, hardened containers before graduating to enterprise Kubernetes, Databricks Asset Bundles, and Terraform DataOps pipelines.

## Architecture

```mermaid
flowchart LR
    HOST["Host ./data Volume (Read-Only Landing)"] -->|"Bind Mount"| ETL["etl-worker Container (Non-Root UID 10001)"]
    ETL -->|"Internal Bridge Network (data_net)"| PG[("postgres:16-alpine (pgdata Named Volume)")]
    ETL -->|"Idempotent JSON / SQLite State"| OUT["etl_output Named Volume"]
```

## Key Container Engineering Invariants Taught Here

1. **Multi-Stage Builds:** Compile wheels or virtual environments in a `builder` stage (`python:3.12-slim`) and copy only the runtime artifacts into the final image so build tools (`gcc`, `pip` cache) never ship to production.
2. **Non-Root Execution (`UID 10001`):** Containers run as a dedicated unprivileged user (`dataeng`), preventing container escape escalation on shared hosts or Kubernetes nodes.
3. **Deterministic Python Env:** `PYTHONDONTWRITEBYTECODE=1` and `PYTHONUNBUFFERED=1` prevent stale `.pyc` clutter and ensure structured JSON logs stream immediately to stdout.
4. **Compose Networking & Volumes:** `etl-worker` reaches `postgres` over Docker's internal DNS (`postgres:5432`) on a private bridge network (`data_net`), while `pgdata` persists across container restarts and `etl-worker` waits for `service_healthy`.
5. **Resource Guardrails:** Memory (`512M` / `1G`) and CPU (`1.0`) limits prevent runaway Python dataframes from starving the host OS.

## Quickstart Commands

```bash
# Run the pure-stdlib pipeline locally without Docker
python3 data-system-design/labs/docker_for_data_engineers/app/pipeline.py

# Run the lab verification suite (checks Dockerfile, Compose YAML, and pipeline output)
python3 data-system-design/labs/docker_for_data_engineers/verify_docker_lab.py

# Build & run with Docker Compose (requires Docker Desktop / Engine)
cd data-system-design/labs/docker_for_data_engineers
docker compose up --build --abort-on-container-exit
```

## Cross-Links

- [Data System Design Track Home](../../README.md)
- [Beginner-to-Prod DataOps Guide: Git, Docker & Local Dev](../../../dataops-cicd/docs/beginner-to-prod-dataops-guide/01-foundations-git-docker-local-dev.md)
- [40 Data Engineering Terms](../../../docs/40_data_engineering_terms.md)
