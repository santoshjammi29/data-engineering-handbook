# Module 02.05 — SQL & HTTP Connectors, Parameterized Queries & Retries

> **Navigation:** [← Module 04](../04_packaging_uv_pytest_logging/README.md) · [Level 02 Home](../README.md) · [Next: Level 03 Advanced Python →](../../03_advanced_python/README.md)

## Mental Model

Real data platforms bridge **relational databases** and **external HTTP APIs**. Two non-negotiable engineering rules govern connectors:
1. **SQL**: Always use parameterized queries (`?` / `:name`) to eliminate SQL injection, wrap multi-statement ledger writes in atomic transactions, and store exact money as integer minor units or text `Decimal` (never SQL `REAL`).
2. **HTTP**: Wrap raw HTTP clients behind a narrow adapter interface with explicit timeouts, deterministic retry/backoff on transient failures (`429`/`503`), and idempotency keys on every mutating request.

```mermaid
flowchart TB
    A["Application Service"] -->|"Repository Port"| B["SQLite Parameterized<br/>Connector"]
    A -->|"Gateway Port"| C["Retrying HTTP Adapter"]
    B -->|"Atomic Transaction"| D["Ledger Table"]
    C -->|"Idempotency-Key<br/>Header"| E["External Clearing API"]
```

## Progressive Concepts

1. **Parameterized `sqlite3` Queries**: Inserting and querying ledger entries safely with `?` placeholders.
2. **SQL Injection Defense**: Proving that hostile input (`"' OR '1'='1"`) is treated strictly as literal data.
3. **Atomic Double-Entry Transactions**: Rolling back automatically when a debit succeeds but the matching credit fails.
4. **HTTP Client Abstraction**: Decoupling domain logic from transport details using a `Protocol` and fake transport for offline tests.
5. **Bounded Exponential Backoff Retries**: Retrying transient `503` responses while failing fast on `400` client errors.
6. **Separation of Concerns**: Keeping SQL/HTTP transport code out of pure domain calculations.

## Run Locally

```bash
uv run python curriculum/02_intermediate_python/05_sql_and_http_connectors/sql_and_http_connectors.py
```
