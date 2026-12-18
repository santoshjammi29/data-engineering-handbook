# Project 13: Banking Lakehouse

## Business Requirements
Implement a local Medallion Lakehouse (Bronze -> Silver -> Gold) combining Polars for fast columnar transforms and DuckDB for SQL rollups.

## Architecture

```mermaid
flowchart TB
    RAW["Synthetic CSV"] -->|"Polars"| BRONZE["Bronze Frame"] -->|"Dedup + DQ"| SILVER["Silver Frame"] -->|"DuckDB DECIMAL(18,2)"| GOLD["Gold Currency Totals"]
```

## Prerequisites
- Python `>=3.11` managed via `uv`
- Dependencies installed from `python-fullstack-engineering/pyproject.toml` (`uv sync --extra dev`)
- Synthetic datasets available under `datasets/synthetic/`

## Installation & Run Command

```bash
cd python-fullstack-engineering
uv run python projects/13_banking_lakehouse/banking_lakehouse.py
```

## Security Controls
- Deduplicates by `idempotency_key`, quarantines non-numeric/negative amounts, and casts to `DECIMAL(18,2)` in DuckDB.
- Uses deterministic synthetic data only (zero real PII, PANs, IBANs, or production credentials).

## Limitations
- Runs in memory on local synthetic data; scale to Delta Lake / Unity Catalog in production.

## Troubleshooting
- Ensure `polars` and `duckdb` are installed via `uv sync`.

## Extension Exercises
- Persist Bronze/Silver/Gold layers as partitioned Parquet or Delta tables with Z-Order/Liquid Clustering.

## Interview Defense Questions
1. Why pair Polars/DuckDB for local development and medium datasets alongside Spark/Databricks for petabyte scale?
2. What responsibilities belong strictly in Bronze vs Silver vs Gold?
