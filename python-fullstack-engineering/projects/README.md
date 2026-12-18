# 20 Progressive Banking Data Engineering Projects (`projects/`)

This directory contains **20 progressively architected, self-contained Python applications** that build from foundational `Decimal` financial arithmetic (Project 01) all the way to the unified 20-module **Banking Data Engineering & Intelligence Platform** (Project 20).

## Learning Progression

```mermaid
flowchart TB
    F1["01-05 Foundations<br/>(Decimal, Files, API,<br/>CLI, Profiling)"] --> F2["06-10 Full-Stack<br/>Services (Dashboard,<br/>REST API, Ledger, RBAC,<br/>Recon)"]
    F2 --> F3["11-15 Lakehouse &<br/>Streaming (ETL, DQ,<br/>Lakehouse, Real-Time,<br/>Databricks)"]
    F3 --> F4["16-20 Governance & AI<br/>(Lineage, DataOps,<br/>Observability, Governed<br/>AI, Unified Platform)"]
```

## Project Catalog

| # | Directory | Domain Focus | Key Engineering Controls |
| :-: | :--- | :--- | :--- |
| 01 | `01_transaction_calculator` | Financial arithmetic & FX | `Decimal`, `ROUND_HALF_EVEN`, zero binary float |
| 02 | `02_file_processing_engine` | CSV/JSON batch ingestion | Deterministic parsing & dead-letter quarantine |
| 03 | `03_api_ingestion_framework` | Resilient API ingestion | Retry/backoff, circuit breaker, schema contract |
| 04 | `04_customer_management_cli` | Operational CLI tooling | Validation, PII email masking, UTC timestamps |
| 05 | `05_data_profiling_application` | Automated dataset profiling | Nullity, cardinality, min/max & outlier checks |
| 06 | `06_interactive_financial_dashboard` | Executive financial KPIs | Multi-currency `Decimal` rollups & net flows |
| 07 | `07_banking_customer_api` | Governed Customer REST API | FastAPI, RBAC, BOLA object-level authorization |
| 08 | `08_account_transaction_services` | Ledger & transaction posting | Durable `idempotency_key`, double-entry invariant |
| 09 | `09_secure_administration_portal` | Admin & access controls | Four-Eyes Maker-Checker & SHA-256 audit chain |
| 10 | `10_financial_reconciliation_engine` | Control-total reconciliation | `Decimal` variance, tolerance & break triage |
| 11 | `11_metadata_driven_etl_framework` | Config-driven ETL | Declarative stage registry & Bronze/Silver/Gold |
| 12 | `12_data_quality_control_centre` | DQ rule engine | Severity-graded rules, quarantine & SLA pass rate |
| 13 | `13_banking_lakehouse` | Medallion Lakehouse | Polars + DuckDB Parquet Bronze -> Silver -> Gold |
| 14 | `14_realtime_transaction_analytics` | Streaming velocity & alerts | Sliding-window velocity & high-value anomaly flags |
| 15 | `15_databricks_management_portal` | Lakehouse job orchestration | Databricks SDK contract, job simulator & DBU FinOps |
| 16 | `16_data_lineage_metadata_portal` | Lineage & impact analysis | Directed lineage DAG & downstream impact traversal |
| 17 | `17_dataops_release_management` | Controlled DataOps releases | SemVer validation, change tickets & promotion gate |
| 18 | `18_observability_recovery_platform` | Reliability & recovery | SLI/SLO burn budgets, correlation IDs & runbooks |
| 19 | `19_governed_ai_engineering_assistant` | Safe enterprise AI | PII redaction, prompt-injection defense & HITL |
| 20 | `20_unified_banking_data_platform` | End-to-end flagship runner | Integrates `banking_platform` across all 20 modules |

## Running Any Project

```bash
cd python-fullstack-engineering
uv run python projects/01_transaction_calculator/transaction_calculator.py
```

## Verifying All 20 Projects

```bash
uv run pytest -q tests/test_projects_all_20.py
```
