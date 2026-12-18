# PY-DE-001: Polars Lazy + DuckDB Zero-Copy Medallion ETL

## Problem
Transform raw transaction JSON into cleaned Silver records using Polars LazyFrame pushdown, then run analytical Gold aggregations in DuckDB over Arrow without serializing intermediate CSVs.

## Files
- `polars_duckdb_etl_example.py` — Polars LazyFrame cleaning + DuckDB SQL aggregation over Arrow.
- `test_polars_duckdb_etl_example.py` — Unit tests verifying deduplication, filtering, and DuckDB aggregation totals.
- `polars_duckdb_etl_exercise.py` — Hands-on prompt to compute top-N accounts by net flow using DuckDB window functions.
- `polars_duckdb_etl_solution.py` — Reference solution using DuckDB `DENSE_RANK()`.
- `sample_data.json` — Synthetic multi-currency retail banking transactions.
