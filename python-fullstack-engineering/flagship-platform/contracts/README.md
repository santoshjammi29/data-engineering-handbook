# Data Contracts (`flagship-platform/contracts/`)

Versioned JSON Schema contracts enforce schema evolution discipline between producers (core banking rails, synthetic generators) and consumers (Bronze/Silver pipelines, FastAPI ingestion endpoints).

## Active Contracts

| Contract | Version | Producer | Consumer | Evolution Policy |
| :--- | :--- | :--- | :--- | :--- |
| `transaction_v1.json` | `1.0` | Core Banking / API Ingestion | `bronze_transactions_ingest` -> `silver_transactions` | Backward-compatible additive fields only; breaking changes require `v2`. |

## Validation Rules
- Monetary `amount` MUST be represented as a decimal string matching `^\d+\.\d{2}$` (never binary float).
- `idempotency_key` MUST be globally unique per business transaction.
- `business_date` (ISO date `YYYY-MM-DD`) is strictly separated from UTC `event_timestamp` and `processed_at`.
