# Level 06 — Data Engineering with Python

> **Navigation:** [Curriculum Index](../README.md) · [← Level 05](../05_backend_engineering/README.md) · [Level 07 →](../07_cloud_platform_engineering/README.md)

## Level Overview

Level 06 takes Python from single-node analytical engines (**Pandas**, **Polars**, **Apache Arrow**, **DuckDB**) through file formats, metadata-driven ingestion, **CDC & Data Contracts**, **Medallion / SCD Type 2 / Bitemporal Reconciliation**, and distributed **PySpark, Streaming & OpenLineage** patterns.

```mermaid
flowchart TB
    A["01 Engines<br/>Python / Pandas / Polars<br/>/ DuckDB"] --> B["02 Formats & Ingestion<br/>CSV / JSON / Parquet /<br/>Delta"]
    B --> C["03 CDC & Data Quality<br/>Watermarks + Contracts +<br/>Quarantine"]
    C --> D["04 Medallion & SCD2<br/>Bitemporal +<br/>Reconciliation"]
    D --> E["05 Distributed & Lineage<br/>PySpark + Streaming +<br/>OpenLineage"]
```

## Modules

| # | Module | Key Topics | Runnable Examples |
| :--- | :--- | :--- | :--- |
| 01 | [Pandas, Polars, Arrow & DuckDB](01_pandas_polars_arrow_duckdb/README.md) | Identical banking aggregation across 4 engines + Arrow zero-copy + PySpark scale guidance | [`examples.py`](01_pandas_polars_arrow_duckdb/pandas_polars_arrow_duckdb.py) |
| 02 | [File Formats & Metadata-Driven Ingestion](02_file_formats_and_ingestion/README.md) | CSV, JSON, Avro, Parquet, Delta, API/DB/SFTP ingestion, metadata specs | [`examples.py`](02_file_formats_and_ingestion/file_formats_and_ingestion.py) |
| 03 | [CDC, Watermarking, Contracts & Data Quality](03_cdc_watermarking_contracts_dq/README.md) | Incremental watermarks, CDC merge, schema evolution, profiling, dedup, quarantine | [`examples.py`](03_cdc_watermarking_contracts_dq/cdc_watermarking_contracts_dq.py) |
| 04 | [Medallion, SCD Type 1/2, Bitemporal & Reconciliation](04_medallion_scd_bitemporal_reconciliation/README.md) | ETL vs ELT, Bronze/Silver/Gold, SCD1/SCD2, bitemporal queries, ledger reconciliation | [`examples.py`](04_medallion_scd_bitemporal_reconciliation/medallion_scd_bitemporal_reconciliation.py) |
| 05 | [Distributed PySpark, Streaming & OpenLineage](05_distributed_pyspark_streaming_lineage/README.md) | Skew/salting, broadcast vs SMJ, checkpoints, watermarks, replay, OpenLineage | [`examples.py`](05_distributed_pyspark_streaming_lineage/distributed_pyspark_streaming_lineage.py) |

## Cross-Track References
- [PySpark Track](../../../pyspark/README.md)
- [Databricks Track](../../../databricks/README.md)
- [SQL & dbt Track](../../../sql/README.md)

## Verification

```bash
uv run pytest -q tests/test_curriculum_l4_l9.py -k "06_data_engineering"
```
