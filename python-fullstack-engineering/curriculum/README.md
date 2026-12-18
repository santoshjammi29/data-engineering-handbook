# Python Full-Stack Data Engineering Curriculum (Levels 00–09)

> **Navigation:** [Track Home](../README.md) · [Learning Paths](../LEARNING_PATHS.md) · [20 Projects](../projects/README.md) · [Interview Hub](../interview/README.md)

## Curriculum Overview

A progressive 10-level curriculum moving from absolute Python fundamentals to Staff/Principal distributed banking & AI platform architecture. Every module pairs concise architectural guidance with deterministic, runnable Python examples verified in CI.

```mermaid
flowchart TD
    L0["00–03 Core Python\nBeginner<br/>-> Foundations -><br/>Intermediate -> Advanced"] --> L4["04 Frontend Engineering\nJinja2<br/>/ HTMX / Streamlit<br/>/ Dash / Enterprise UI"]
    L4 --> L5["05 Backend Engineering\nFastAPI<br/>/ OAuth2 / SQLAlchemy<br/>2 / Resilience"]
    L5 --> L6["06 Data Engineering\nPolars<br/>/ DuckDB / CDC<br/>/ Medallion / PySpark"]
    L6 --> L7["07 Cloud & Platform\nAzure<br/>/ Databricks / Kafka / K8s / IaC"]
    L7 --> L8["08 Production Engineering\nZero<br/>Trust / DevSecOps<br/>/ Banking Controls / SRE"]
    L8 --> L9["09 Staff & Principal<br/>Architecture\nDistributed<br/>Systems / Data Mesh<br/>/ ADRs / Governed AI"]
```

## All 10 Levels

| Level | Directory | Focus Area |
| :--- | :--- | :--- |
| **Level 00** | [00 — Absolute Beginner](00_absolute_beginner/README.md) | Environment setup, `uv`, variables, types, control flow, first CLI scripts |
| **Level 01** | [01 — Python Foundations](01_python_foundations/README.md) | Data structures, functions, modules, `Decimal` & UTC `datetime`, file I/O, exceptions |
| **Level 02** | [02 — Intermediate Python](02_intermediate_python/README.md) | OOP, dataclasses, typing, comprehensions, generators, decorators, `pytest` |
| **Level 03** | [03 — Advanced Python](03_advanced_python/README.md) | Internals, `asyncio`, concurrency, memory/profiling, packaging, clean architecture |
| **Level 04** | [04 — Frontend Engineering](04_frontend_engineering/README.md) | Jinja2 SSR, HTMX, Pyodide, Streamlit, Plotly Dash, Reflex/NiceGUI/Panel, RBAC, WCAG 2.2 AA |
| **Level 05** | [05 — Backend Engineering](05_backend_engineering/README.md) | FastAPI, Pydantic v2, ASGI, OAuth2/OIDC/JWT/BOLA, SQLAlchemy 2/Alembic, caching, idempotency |
| **Level 06** | [06 — Data Engineering](06_data_engineering/README.md) | Pandas, Polars, Arrow, DuckDB, Parquet/Delta, CDC, contracts, Medallion/SCD2, PySpark/OpenLineage |
| **Level 07** | [07 — Cloud & Platform Engineering](07_cloud_platform_engineering/README.md) | Azure SDK/Identity/ADLS, Databricks SDK/DABs/UC/Lakeflow, Kafka/Debezium/Airflow/Dagster/dlt, K8s/IaC |
| **Level 08** | [08 — Production Engineering](08_production_engineering/README.md) | Zero Trust, OWASP, STRIDE, DevSecOps/SBOM/Cosign, BCBS 239/DORA/GDPR/PCI, OTel/SRE/BC-DR/FinOps |
| **Level 09** | [09 — Staff & Principal Architecture](09_staff_principal_architecture/README.md) | DDD, CAP/PACELC, Outbox/Saga/CQRS, Multi-Region/Data Mesh, Strangler Fig/ADRs/ORR, Governed AI & MRM |

## Running Verification

```bash
uv run pytest -q tests/test_curriculum_l4_l9.py
```
