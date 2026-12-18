# 06.02 — File Formats & Metadata-Driven Ingestion

**Related whiteboards** · [Open File Formats & Storage Layout](../../../../assets/whiteboards/open_file_formats_storage_architecture.webp) · [Data Ingestion Strategy Matrix](../../../../assets/whiteboards/data_ingestion_strategy_matrix_architecture.webp)

> **Navigation:** [Level 06](../README.md) · [← Pandas, Polars & DuckDB](../01_pandas_polars_arrow_duckdb/README.md) · [Next: CDC & Data Quality →](../03_cdc_watermarking_contracts_dq/README.md)

## Objectives
- Compare row-oriented (**CSV**, **JSON**, **Avro**) vs columnar (**Parquet**, **Delta Lake**) storage formats for compression, schema evolution, and predicate pushdown.
- Read and write ZSTD-compressed **Apache Parquet** files with `pyarrow.parquet` and column projection.
- Design **metadata-driven ingestion** pipelines covering REST API pagination, RDBMS extracts, and SFTP file drops.

## Runnable Examples

```bash
uv run python curriculum/06_data_engineering/02_file_formats_and_ingestion/file_formats_and_ingestion.py
```

Functions in [`file_formats_and_ingestion.py`](file_formats_and_ingestion.py):
1. `example_csv_and_json_strict_ingestion` — Parses CSV and NDJSON payloads while enforcing required columns and non-null keys.
2. `example_parquet_zstd_projection_and_filter` — Writes a ZSTD Parquet file to a temp path and reads back with column projection + row-group filters.
3. `example_avro_vs_parquet_vs_delta_matrix` — Compares storage format capabilities (ACID, time travel, schema registry, columnar pushdown).
4. `example_paginated_api_and_sftp_ingestor` — Simulates deterministic cursor-paginated API + SFTP checksum-verified ingestion.
5. `example_metadata_driven_ingestion_runner` — Executes a YAML/dict-driven ingestion catalog routing multiple sources uniformly.
