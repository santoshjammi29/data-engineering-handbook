# 06.03 — CDC, Watermarking, Data Contracts & Data Quality

> **Navigation:** [Level 06](../README.md) · [← File Formats](../02_file_formats_and_ingestion/README.md) · [Next: Medallion & SCD2 →](../04_medallion_scd_bitemporal_reconciliation/README.md)

## Objectives
- Implement **high-watermark incremental loading** with safe lookback windows to prevent boundary drops.
- Apply **Change Data Capture (CDC)** `I`/`U`/`D` events deterministically in LSN/timestamp order.
- Enforce **Data Contracts** and distinguish backward-compatible schema evolution (adding nullable columns) from breaking changes (narrowing types or dropping columns).
- Profile datasets and route malformed rows to a **quarantine table** rather than silently dropping or halting non-critical feeds.

## Runnable Examples

```bash
uv run python curriculum/06_data_engineering/03_cdc_watermarking_contracts_dq/cdc_watermarking_contracts_dq.py
```

Functions in [`cdc_watermarking_contracts_dq.py`](cdc_watermarking_contracts_dq.py):
1. `example_high_watermark_incremental_load` — Extracts only rows strictly newer than the last committed watermark and advances state atomically.
2. `example_cdc_event_merge_applier` — Applies ordered `I` (insert), `U` (update), and `D` (delete) CDC events to a target state table.
3. `example_data_contract_and_schema_evolution` — Detects breaking vs backward-compatible schema changes between contract versions.
4. `example_column_data_profiler` — Computes completeness, distinct count, min, and max metrics in `polars`.
5. `example_deduplication_and_quarantine_router` — Deduplicates by business key + latest `updated_at` and quarantines invalid records.
