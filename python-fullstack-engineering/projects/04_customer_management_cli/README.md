# Project 04: Customer Management CLI

## Business Requirements
Search synthetic banking customers by segment while enforcing PII masking on email addresses by default.

## Architecture

```mermaid
flowchart LR
    CLI["CLI Operator"] -->|"Segment Filter"| LOAD["CSV Customer Reader"] --> MASK["PII Email Masker"] --> OUT["Masked Customer Summary"]
```

## Prerequisites
- Python `>=3.11` managed via `uv`
- Dependencies installed from `python-fullstack-engineering/pyproject.toml` (`uv sync --extra dev`)
- Synthetic datasets available under `datasets/synthetic/`

## Installation & Run Command

```bash
cd python-fullstack-engineering
uv run python projects/04_customer_management_cli/customer_management_cli.py
```

## Security Controls
- Regex-based email local-part masking (`cu***@example.com`) and synthetic RFC-compliant test data only.
- Uses deterministic synthetic data only (zero real PII, PANs, IBANs, or production credentials).

## Limitations
- Read-only CSV search without persistent updates.

## Troubleshooting
- Verify `datasets/synthetic/customers.csv` exists before running.

## Extension Exercises
- Wrap `search_customers` with `typer` subcommands and add role-based unmasking with audit logs.

## Interview Defense Questions
1. Why should operator CLIs mask PII by default even for internal staff?
2. How do you prevent sensitive customer attributes from leaking into shell history or logs?
