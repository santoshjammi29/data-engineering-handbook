# Banking Data Engineering & Intelligence Platform (`flagship-platform/`)

A strictly typed (`mypy --strict`), modular-monolith reference implementation uniting **20 enterprise banking data engineering, governance, analytics, and governed-AI modules** in a single runnable Python platform.

## Architecture Overview

```mermaid
flowchart TB
    UI["Streamlit Control Centre<br/>(20 Modules)"] -->|"Service / REST"| API["FastAPI REST API (JWT +<br/>RBAC + BOLA)"]
    CLI["Typer CLI (bdeip)"] --> SVC["BankingPlatformService"]
    WRK["Reconciliation & DQ<br/>Worker"] --> SVC
    API --> SVC
    SVC -->|"SQLAlchemy 2.0"| DB[("SQLite Local /<br/>PostgreSQL")]
    SVC -->|"Read-Only Guard"| DUCK[("DuckDB Analytics")]
    SVC -->|"SHA-256 Hash Chain"| AUD[("Audit Trail")]
    PIPE["Polars + DuckDB<br/>Medallion Pipeline"] -->|"Bronze to Silver to Gold"| DUCK
```

## Quickstart (Zero-Docker Local Execution)

```bash
cd python-fullstack-engineering

# 1. Seed synthetic banking datasets & check health via CLI
uv run bdeip seed
uv run bdeip health
uv run bdeip audit-verify

# 2. Run the FastAPI backend
uv run uvicorn flagship-platform.apps.api.main:app --reload --port 8000

# 3. Launch the Streamlit Control Centre (20 modules)
uv run streamlit run flagship-platform/apps/frontend/app.py

# 4. Run the Polars + DuckDB Medallion pipeline
uv run python flagship-platform/pipelines/medallion_pipeline.py

# 5. Execute the full verification suite
uv run mypy
uv run pytest -q flagship-platform/tests
```

## All 20 Platform Modules

| # | Module | Endpoint / Entrypoint | Core Control / Invariant |
| :-: | :--- | :--- | :--- |
| 01 | Platform Overview | `GET /api/v1/overview` | Live counts + audit hash-chain status |
| 02 | Data Source Administration | `GET/POST /api/v1/data-sources` | RBAC (`DATA_ENGINEER`, `ADMIN`) + classification tags |
| 03 | Synthetic Customer & Account Explorer | `GET /api/v1/customers`, `/accounts` | BOLA object-level scope + PII email masking |
| 04 | Transaction Ingestion | `POST /api/v1/transactions` | Durable `idempotency_key` deduplication + `Decimal` |
| 05 | Pipeline Configuration | `GET/POST /api/v1/pipelines` | Medallion layer contracts (`BRONZE`/`SILVER`/`GOLD`) |
| 06 | Pipeline Execution & Monitoring | `GET/POST /api/v1/pipeline-runs` | Quarantine tracking + UTC event timestamps |
| 07 | SQL Analytics Workspace | `POST /api/v1/sql/query` | Read-only DuckDB sandbox blocking DDL/DML + row cap |
| 08 | Python / PySpark Execution Workspace | `GET /api/v1/jobs/templates`, `POST /execute` | Allowlisted job templates only (zero `eval`/`exec`) |
| 09 | Databricks Job Administration | `POST /api/v1/databricks/jobs/trigger` | Local simulator + Databricks SDK contract + DBU estimate |
| 10 | Data Quality Management | `GET /api/v1/dq/rules`, `POST /dq/check` | Positive amount, ISO currency, idempotency checks |
| 11 | Financial Reconciliation | `POST /api/v1/reconciliations` | `Decimal` `ROUND_HALF_EVEN` control totals + break detection |
| 12 | Metadata & Lineage Graph | `GET /api/v1/lineage` | Source-to-Gold DAG with owner & classification metadata |
| 13 | Operational Exception Management | `GET/POST /api/v1/incidents` | Severity-tracked operational incident register |
| 14 | Release & Change Management | `GET/POST /api/v1/releases` | SemVer (`vX.Y.Z`) + change ticket (`CHG-xxxx`) evidence |
| 15 | User Access & Maker-Checker Approvals | `POST /api/v1/approvals`, `/{id}/decision` | Four-Eyes enforcement (`maker_id != checker_id`) |
| 16 | Audit Event Explorer | `GET /api/v1/audit/events`, `/verify` | Append-only SHA-256 hash-chained tamper detection |
| 17 | Platform Observability | `GET /api/v1/observability` | `X-Correlation-ID` propagation + SLI/SLO snapshot |
| 18 | Cost & Performance Analytics | `GET /api/v1/finops/costs` | FinOps DBU/compute cost estimation & tuning hints |
| 19 | Governed AI Assistant | `POST /api/v1/ai/query` | PII redaction + prompt-injection blocking + HITL flag |
| 20 | Learning & Documentation Centre | `GET /api/v1/learning` | 20-project progressive curriculum catalog |

## Security & Banking Guardrails
- **Financial Precision**: All amounts use `decimal.Decimal` quantized with `ROUND_HALF_EVEN` (never binary `float`).
- **Temporal Separation**: `business_date: date` is strictly separated from timezone-aware UTC `event_timestamp` and `processed_at`.
- **RBAC & BOLA**: Every `/api/v1/*` route validates a Bearer JWT and enforces both role permissions and customer-level object scope.
- **Four-Eyes Maker-Checker**: Self-approval is rejected with HTTP `403` (`MAKER_CHECKER_VIOLATION`).
- **Tamper-Evident Audit Log**: Every state change appends a SHA-256 hash-chained record; any post-hoc row modification breaks `/api/v1/audit/verify`.
- **Read-Only SQL Sandbox**: Rejects multi-statement queries and destructive keywords (`DROP`, `DELETE`, `INSERT`, `UPDATE`, `ALTER`, `ATTACH`, `COPY`, `PRAGMA`).
- **Governed AI**: Redacts emails/PANs/IBANs/SSNs before retrieval, blocks prompt-injection attempts, and marks all responses `requires_human_review=true`.
