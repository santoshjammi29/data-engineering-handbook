# Project 08: Account & Transaction Services

## Business Requirements
Process account-to-account transfers enforcing double-entry conservation of money and durable `idempotency_key` deduplication.

## Architecture

```mermaid
flowchart LR
    CMD["Transfer Request"] --> IDEM{"Idempotency Key Seen?"}
    IDEM -->|"Yes"| REPLAY["Return Original Transfer"]
    IDEM -->|"No"| LEDGER["Double-Entry Debit +<br/>Credit"]
```

## Prerequisites
- Python `>=3.11` managed via `uv`
- Dependencies installed from `python-fullstack-engineering/pyproject.toml` (`uv sync --extra dev`)
- Synthetic datasets available under `datasets/synthetic/`

## Installation & Run Command

```bash
cd python-fullstack-engineering
uv run python projects/08_account_transaction_services/account_transaction_services.py
```

## Security Controls
- Prevents double-posting on retries, blocks negative amounts, and prevents overdrafts.
- Uses deterministic synthetic data only (zero real PII, PANs, IBANs, or production credentials).

## Limitations
- In-memory ledger store; production systems require database unique constraints and serializable/row-locked transactions.

## Troubleshooting
- Ensure `from_account` has sufficient balance before invoking `transfer()`.

## Extension Exercises
- Persist ledger entries in SQLAlchemy with a `UNIQUE(idempotency_key)` constraint.

## Interview Defense Questions
1. Why is an idempotency key mandatory for payment and ledger APIs?
2. How does double-entry bookkeeping guarantee conservation of money across accounts?
