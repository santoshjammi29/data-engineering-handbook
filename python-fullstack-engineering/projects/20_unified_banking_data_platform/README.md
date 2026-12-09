# Project 20: Unified Banking Data Platform

## Business Requirements
Integrate the complete 20-module `banking_platform` service layer (synthetic seeding, DQ, Decimal reconciliation, governed AI, and hash-chained audit verification) into a single runnable entry point.

## Architecture

```mermaid
flowchart LR
    P20["Project 20 Runner"] --> SVC["BankingPlatformService<br/>(20 Modules)"]
    SVC --> DB[("SQLite / PostgreSQL")]
    SVC --> DQ["DQ + Decimal<br/>Reconciliation"]
    SVC --> AI["Governed AI + Audit<br/>Chain"]
```

## Prerequisites
- Python `>=3.11` managed via `uv`
- Dependencies installed from `python-fullstack-engineering/pyproject.toml` (`uv sync --extra dev`)
- Synthetic datasets available under `datasets/synthetic/`

## Installation & Run Command

```bash
cd python-fullstack-engineering
uv run python projects/20_unified_banking_data_platform/unified_banking_data_platform.py
```

## Security Controls
- Exercises full RBAC, synthetic data isolation, Decimal reconciliation, governed AI, and SHA-256 audit chain verification.
- Uses deterministic synthetic data only (zero real PII, PANs, IBANs, or production credentials).

## Limitations
- Runs against an in-memory SQLite database for instant, zero-Docker verification.

## Troubleshooting
- Run `uv run pytest -q flagship-platform/tests` to verify the full FastAPI HTTP surface.

## Extension Exercises
- Launch the FastAPI server and Streamlit Control Centre simultaneously via `compose.yml`.

## Interview Defense Questions
1. Why is a modular monolith often preferable to premature microservices for an internal banking data platform?
2. How do end-to-end invariant tests (idempotency, BOLA, Maker-Checker, audit tamper detection) protect against regressions?
