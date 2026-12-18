# 06.04 — Medallion Architecture, SCD Type 1/2, Bitemporal Modeling & Reconciliation

> **Navigation:** [Level 06](../README.md) · [← CDC & Data Quality](../03_cdc_watermarking_contracts_dq/README.md) · [Next: Distributed PySpark & Lineage →](../05_distributed_pyspark_streaming_lineage/README.md)

## Objectives
- Implement a complete **Bronze -> Silver -> Gold** Medallion pipeline locally using `polars` / `duckdb`.
- Contrast **SCD Type 1** (overwrite) with **SCD Type 2** (effective-dated `valid_from` / `valid_to` / `is_current` history).
- Query **bitemporal** financial data across both *business validity time* and *system knowledge (`recorded_at`) time* for regulatory restatement audits.
- Perform deterministic **financial reconciliation** comparing core ledger vs payment gateway totals using `Decimal` precision.

## Runnable Examples

```bash
uv run python curriculum/06_data_engineering/04_medallion_scd_bitemporal_reconciliation/medallion_scd_bitemporal_reconciliation.py
```

Functions in [`medallion_scd_bitemporal_reconciliation.py`](medallion_scd_bitemporal_reconciliation.py):
1. `example_medallion_bronze_silver_gold` — Runs a 3-layer Bronze -> Silver -> Gold pipeline in `polars`.
2. `example_scd_type1_vs_type2` — Applies customer risk-tier updates as SCD Type 1 overwrite vs SCD Type 2 versioned history.
3. `example_bitemporal_as_of_query` — Answers "what did we believe the rate was on Jan 10 as of Jan 11 vs as of Jan 15?".
4. `example_financial_ledger_reconciliation` — Reconciles internal ledger vs external settlement feed with `Decimal` variance breaks.
5. `example_etl_vs_elt_decision_model` — Classifies pipeline requirements between ETL (pre-load transform) and ELT (in-warehouse/lakehouse transform).
