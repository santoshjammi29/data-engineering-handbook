# ADR-003: Decimal Financial Ledger & Immutable Double-Entry Accounting

- **Status:** Accepted
- **Date:** 2026-04-01
- **Deciders:** Chief Risk Technology Officer, Principal Data Platform Architect, Financial Control Lead
- **Related:** [ADR-002](ADR-002-modular-monolith-first.md), [ADR-004](ADR-004-readonly-duckdb-analytics-sandbox.md)

## Context

IEEE 754 binary floating-point (`float`) cannot represent base-10 fractions such as `0.10` or `0.20` exactly (`0.1 + 0.2 == 0.30000000000000004`). Over millions of daily banking postings, interest accruals, FX conversions, and fee splits, binary rounding drift causes General Ledger (GL) out-of-balance breaks, failed regulatory reconciliations (BCBS 239), and audit findings. Furthermore, in-place `UPDATE` mutations on ledger rows destroy audit lineage.

## Options Considered

1. **IEEE 754 `float`:** Fast hardware arithmetic, but unacceptable silent precision loss for currency.
2. **Integer Minor Units (`int` cents/basis points):** Exact and fast, but error-prone across currencies with differing minor-unit scales (JPY `0` decimals, USD/GBP `2` decimals, KWD/BHD `3` decimals, FX rates `6–8` decimals).
3. **`decimal.Decimal` + SQL `NUMERIC(18, 4)` / `NUMERIC(20, 8)` + Immutable Double-Entry (Selected):** Exact base-10 arithmetic across arbitrary currency precisions with explicit rounding modes.

## Decision

1. **Mandatory Exact Arithmetic:** All monetary amounts, balances, fees, interest accruals, and FX rates MUST use Python `decimal.Decimal` initialized from strings or integers (never `Decimal(0.1)` from a `float`).
2. **Explicit Quantization:** Every currency-level posting MUST quantize using `ROUND_HALF_EVEN` (banker's rounding) to the ISO 4217 currency minor-unit scale (e.g., `Decimal("0.01")` for USD/EUR/GBP, `Decimal("1")` for JPY, `Decimal("0.001")` for KWD).
3. **Immutable Double-Entry Ledger:** Every financial event writes balanced debit and credit journal legs (`SUM(debits) == SUM(credits)` per journal batch and currency). Corrections NEVER `UPDATE` or `DELETE` posted rows; they append a compensating **reversal entry** linked via `reverses_entry_id`.
4. **Idempotency & Temporal Split:** Every posting requires a unique `idempotency_key` enforced by a database unique constraint, and explicitly separates `business_date: date` (value/accounting date) from `processed_at: datetime` (UTC system timestamp).

## Consequences

- **Positive:** Zero binary rounding drift, provable trial-balance invariant (`SUM(debits) - SUM(credits) == 0`), full point-in-time auditability, and seamless BCBS 239 reconciliation.
- **Negative:** Slight CPU overhead compared to `float` (negligible in OLTP; mitigated in bulk analytics by using Polars/Arrow `Decimal128` or scaled `Int64`).
- **Mitigation:** Pydantic v2 schemas coerce JSON string decimals (`"1250.50"`) directly into `Decimal` and reject raw `float` inputs in strict financial endpoints.
