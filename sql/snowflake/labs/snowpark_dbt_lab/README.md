# Snowpark Python + dbt-Snowflake Incremental Merge Lab

> **Navigation:** [Snowflake Track](../../README.md) · [Virtual Warehouse FinOps](../../virtual_warehouse_finops.md) · [Snowpipe & Dynamic Tables vs. Lakeflow](../../snowpipe_dynamic_tables_vs_lakeflow.md)

A deterministic, pure-stdlib runnable Python lab modeling **Snowpark Python DataFrame transformations** paired with a **dbt-Snowflake incremental `MERGE` contract** (`models_spec.sql`).

---

## What This Lab Validates

1. **Snowpark-Style Lazy Transform & Deterministic Deduplication (`pipeline.py`)**:
   - Normalizes raw order events (filters invalid negative/zero quantities, standardizes currency to `USD`, trims whitespace).
   - Performs deterministic `ROW_NUMBER()`-equivalent deduplication over `(order_id)` ordered by `(updated_at DESC, ingestion_seq DESC)` to ensure idempotent replay.
   - Simulates Snowflake Virtual Warehouse credit & `AUTO_SUSPEND` FinOps calculation (`estimate_warehouse_cost`).
2. **dbt-Snowflake Incremental Contract (`models_spec.sql`)**:
   - Defines `{{ config(materialized='incremental', unique_key='order_id', incremental_strategy='merge', ...) }}` with `is_incremental()` lookback window (`DATEADD('hour', -2, ...)` for late-arriving events) and a companion Dynamic Table SQL spec.
3. **Self-Tests (`verify_snowflake_lab.py`)**:
   - Validates idempotent deduplication, late-arriving incremental `MERGE` updates, quarantined bad rows, SQL contract invariants, and Virtual Warehouse FinOps math.

---

## Run Locally

```bash
python3 sql/snowflake/labs/snowpark_dbt_lab/verify_snowflake_lab.py
```
