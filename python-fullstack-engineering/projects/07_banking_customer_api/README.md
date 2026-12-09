# Project 07: Banking Customer API

## Business Requirements
Expose a FastAPI customer lookup endpoint enforcing both Role-Based Access Control (RBAC) and object-level BOLA protection.

## Architecture

```mermaid
flowchart LR
    REQ["HTTP Request"] -->|"Headers / Role"| AUTHZ["RBAC + BOLA Guard"] -->|"Allowed"| CUST["Customer Store"]
    AUTHZ -->|"Denied"| E403["HTTP 403 Forbidden"]
```

## Prerequisites
- Python `>=3.11` managed via `uv`
- Dependencies installed from `python-fullstack-engineering/pyproject.toml` (`uv sync --extra dev`)
- Synthetic datasets available under `datasets/synthetic/`

## Installation & Run Command

```bash
cd python-fullstack-engineering
uv run python projects/07_banking_customer_api/banking_customer_api.py
```

## Security Controls
- Broken Object Level Authorization (BOLA) check verifies caller scope unless role is `ADMIN` or `AUDITOR`.
- Uses deterministic synthetic data only (zero real PII, PANs, IBANs, or production credentials).

## Limitations
- Uses header simulation for standalone simplicity; flagship platform uses signed JWTs.

## Troubleshooting
- Ensure `X-Assigned-Customer` matches the requested `customer_id` for `ANALYST` calls.

## Extension Exercises
- Replace header checks with OAuth2/JWT Bearer tokens and add rate limiting.

## Interview Defense Questions
1. What is BOLA (OWASP API1) and why is RBAC alone insufficient to prevent it?
2. Should unauthorized object lookups return 403 or 404, and what are the trade-offs?
