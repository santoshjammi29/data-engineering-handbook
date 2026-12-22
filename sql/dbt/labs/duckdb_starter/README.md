# dbt + DuckDB Zero-Cost Starter Lab

Run full dbt model compilation, contracts, and data quality tests locally with zero warehouse cost.

## Quickstart
```bash
pip install dbt-duckdb
cd sql/dbt/labs/duckdb_starter
dbt build --profiles-dir .
```

## What This Lab Verifies
- `stg_orders` (view): normalizes cents to EUR and casts timestamps.
- `fct_orders` (table, `contract: enforced`): exact-grain order fact table (`not_null`, `unique` on `order_id`).
- Supports `dbt build --select state:modified+ --defer` Slim CI experimentation.
