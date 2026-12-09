# Project 11: Metadata-Driven ETL Framework

## Business Requirements
Execute declarative Bronze -> Silver -> Gold pipeline stages while rejecting invalid backward layer transitions.

## Architecture

```mermaid
flowchart TB
    META["Stage Metadata List"] --> VAL["Layer Order Validator"] --> EXEC["Deterministic Stage<br/>Runner"] --> LOG["Execution Summary"]
```

## Prerequisites
- Python `>=3.11` managed via `uv`
- Dependencies installed from `python-fullstack-engineering/pyproject.toml` (`uv sync --extra dev`)
- Synthetic datasets available under `datasets/synthetic/`

## Installation & Run Command

```bash
cd python-fullstack-engineering
uv run python projects/11_metadata_driven_etl_framework/metadata_driven_etl_framework.py
```

## Security Controls
- Enforces strict forward Medallion progression (`BRONZE -> SILVER -> GOLD`).
- Uses deterministic synthetic data only (zero real PII, PANs, IBANs, or production credentials).

## Limitations
- Simulates stage execution without writing physical tables.

## Troubleshooting
- Ensure stages are ordered monotonically across `BRONZE`, `SILVER`, and `GOLD`.

## Extension Exercises
- Load stage specs from YAML and dispatch each stage to Polars or Spark executors.

## Interview Defense Questions
1. What are the maintainability advantages of metadata-driven ETL over bespoke scripts?
2. How do you version and test metadata configuration changes safely?
