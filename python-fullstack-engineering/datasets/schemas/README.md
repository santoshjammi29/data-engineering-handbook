# Synthetic Banking Schemas & Data Contracts

> **Navigation:** [Datasets Home](../README.md) · [Track Home](../../README.md)

## Schema Registry Summary
All 17 synthetic entities follow strict schema contracts enforced via Pydantic v2 models in [`../../flagship-platform/src/banking_platform/schemas.py`](../../flagship-platform/src/banking_platform/schemas.py) and JSON contracts in [`../../flagship-platform/contracts/`](../../flagship-platform/contracts/README.md):

| Entity | Primary Key | Foreign Key(s) | Monetary Fields (`Decimal`) | Temporal Fields |
| :--- | :--- | :--- | :--- | :--- |
| `branches` | `branch_id` | — | — | — |
| `merchants` | `merchant_id` | — | — | — |
| `exchange_rates` | `rate_id` | — | `rate` (4dp) | `business_date`, `effective_date` |
| `customers` | `customer_id` | `branch_id` | — | `effective_date`, `created_at` |
| `risk_classifications` | `risk_id` | `customer_id` | — | `effective_date`, `review_due_date` |
| `accounts` | `account_id` | `customer_id`, `branch_id` | — | `opened_date` |
| `account_balances` | `balance_id` | `account_id` | `ledger_balance`, `available_balance` | `business_date`, `as_of_timestamp` |
| `transactions` | `transaction_id` | `account_id`, `merchant_id` | `amount` | `business_date`, `event_timestamp`, `processed_at` |
| `payments` | `payment_id` | `source_account_id`, `target_account_id` | `amount` | `business_date`, `event_timestamp` |
| `cards` | `card_token` | `account_id` | — | `effective_date` |
| `loans` | `loan_id` | `customer_id` | `principal_amount`, `interest_rate_apr` | `origination_date` |
| `repayments` | `repayment_id` | `loan_id` | `scheduled_amount`, `paid_amount` | `business_date`, `event_timestamp` |
| `general_ledger_entries` | `gl_entry_id` | — | `amount` | `business_date`, `posted_at` |
| `reconciliation_records` | `reconciliation_id` | — | `source_total`, `target_total`, `variance` | `business_date` |
| `pipeline_execution_events` | `run_id` | — | — | `business_date`, `event_timestamp` |
| `audit_events` | `audit_id` | — | — | `event_timestamp` |
| `operational_incidents` | `incident_id` | — | — | `opened_at` |
