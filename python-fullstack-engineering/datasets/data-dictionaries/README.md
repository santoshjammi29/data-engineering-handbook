# Synthetic Banking Data Dictionaries

> **Navigation:** [Datasets Home](../README.md) · [Schemas](../schemas/README.md) · [Track Home](../../README.md)

## Data Classification & Sensitivity Rules
- **`PUBLIC`**: `exchange_rates`, `branches` (regional codes)
- **`INTERNAL`**: `merchants`, `pipeline_execution_events`, `operational_incidents`
- **`CONFIDENTIAL`**: `customers`, `accounts`, `account_balances`, `transactions`, `payments`, `loans`, `repayments`, `general_ledger_entries`, `reconciliation_records`
- **`RESTRICTED`**: `cards` (tokenized only: `SYNTH-CARD-TOKEN-*` and masked `XXXX-XXXX-XXXX-NNNN`), `risk_classifications` (AML/PEP flags), `audit_events` (tamper-evident security logs)

## Intentional Edge Cases for Testing & Labs
1. **Duplicates**: `transactions[2]` and `transactions[7]` are duplicated to test idempotency and deduplication pipelines.
2. **Null / Missing Amounts**: Every 31st transaction has `amount = None` (`status = QUARANTINE_CANDIDATE`).
3. **Invalid Currency**: Every 43rd transaction has `currency = INVALID_CCY`.
4. **Schema Evolution**: Every 17th transaction carries `schema_version = "1.1"` with an added `channel` column.
5. **Late-Arriving Events**: Every 23rd transaction has `event_timestamp` 36 hours prior to `business_date`.
6. **Reversals**: Every 5th transaction (`tx_type = REVERSAL`) carries a negative `Decimal` amount.
7. **Reconciliation Break**: `REC-0002` (`PAYMENTS_SETTLEMENT_VS_NOSTRO`) intentionally has a `12.50` variance (`BREAK_OPEN`).
