# 06.01 — Pure Python, Pandas, Polars, Apache Arrow & DuckDB

> **Navigation:** [Level 06](../README.md) · [Next: File Formats & Ingestion →](../02_file_formats_and_ingestion/README.md)

## Objectives
- Implement the **exact same banking branch-level aggregation** using **Pure Python (`Decimal`)**, **Pandas**, **Polars**, and **DuckDB** and verify bit-for-bit parity.
- Exchange columnar memory with zero serialization overhead using **Apache Arrow (`pyarrow`)**.
- Apply clear data-volume thresholds to decide when single-node Polars/DuckDB beats distributed **PySpark** (and when PySpark/Photon becomes mandatory).

## Scale Selection Heuristic
- **< 100 MB**: Pure Python or Pandas/Polars (sub-100ms, minimal overhead).
- **100 MB – 50 GB (single node)**: **Polars** (lazy streaming) or **DuckDB** (out-of-core columnar SQL) — avoids JVM/cluster startup latency.
- **> 50 GB / multi-TB / shared Delta Lake governance**: **PySpark + Databricks Photon + Unity Catalog** (see [`../../../../pyspark/README.md`](../../../../pyspark/README.md)).

## Runnable Examples

```bash
uv run python curriculum/06_data_engineering/01_pandas_polars_arrow_duckdb/pandas_polars_arrow_duckdb.py
```

Functions in [`pandas_polars_arrow_duckdb.py`](pandas_polars_arrow_duckdb.py):
1. `example_pure_python_decimal_aggregation` — Aggregates synthetic banking transactions in pure Python using `Decimal`.
2. `example_pandas_aggregation` — Runs the identical aggregation in `pandas` using integer minor units (pence).
3. `example_polars_lazy_aggregation` — Runs the identical aggregation in `polars` lazy mode with predicate pushdown.
4. `example_duckdb_sql_aggregation` — Queries the same dataset in `duckdb` SQL over an Arrow table.
5. `example_arrow_zero_copy_and_scale_guide` — Converts Polars -> PyArrow -> DuckDB cleanly and maps dataset sizes to target engines.
