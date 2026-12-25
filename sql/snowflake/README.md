# Snowflake Data Cloud & Lakehouse Track

> **Navigation:** [Monorepo Hub](../../README.md) · [SQL Handbook](../README.md) · [Databricks Track](../../databricks/README.md) · [AWS Reference](../../databricks/aws-reference/README.md) · [GCP Reference](../../databricks/gcp-reference/README.md)

A production-tested guide to **Snowflake architecture, Virtual Warehouse FinOps, Snowpipe Streaming, Dynamic Tables, Apache Iceberg / Polaris, and Snowpark Python + dbt-Snowflake**.

---

## Architecture Overview: Storage, Compute & Cloud Services

Snowflake decouples **Cloud Services** (optimizer, metadata, RBAC, transaction manager), **Virtual Warehouses** (stateless MPP compute clusters with local NVMe SSD cache), and **Storage** (immutable micro-partitions ~16 MB compressed in S3 / ADLS Gen2 / GCS, or customer-managed **Iceberg** buckets).

```mermaid
flowchart LR
    Ingest["Event Producers / Kafka"] -->|"Snowpipe Streaming (gRPC)"| Micro["Immutable Micro-Partitions<br/>(or Iceberg Parquet)"]
    Batch["Cloud Object Storage<br/>(S3 / ADLS / GCS)"] -->|"COPY INTO / Snowpipe"| Micro
    Micro -->|"Incremental Refresh (TARGET_LAG)"| DT["Dynamic Tables<br/>(Bronze -> Silver -> Gold)"]
    DT -->|"Read / Cache (NVMe SSD)"| VW["Virtual Warehouse<br/>(XS to 6XL MPP Compute)"]
    CS["Cloud Services Layer<br/>(Metadata, Optimizer, RBAC)"] -.->|"Query Plan & Pruning"| VW
    VW --> BI["BI / dbt / Snowpark"]
```

---

## Track Contents

| Guide / Lab | Focus Area | Key Topics |
| :--- | :--- | :--- |
| [**Virtual Warehouse FinOps**](virtual_warehouse_finops.md) | Compute Cost & Scaling | Credit burn (XS–6XL), `AUTO_SUSPEND = 60`, multi-cluster `ECONOMY` vs `STANDARD`, QAS, Serverless break-even |
| [**Snowpipe & Dynamic Tables vs. Lakeflow**](snowpipe_dynamic_tables_vs_lakeflow.md) | Streaming & Declarative ETL | Snowpipe vs Snowpipe Streaming, Dynamic Tables `TARGET_LAG`, Lakeflow Declarative Pipelines (DLT), Iceberg/Polaris |
| [**Snowpark Python + dbt Lab**](labs/snowpark_dbt_lab/README.md) | Hands-On Runnable Lab | Pure-stdlib Snowpark DataFrame simulation, deterministic deduplication, dbt incremental merge SQL & self-tests |

---

## Quickstart: Run the Local Snowpark + dbt Contract Lab

```bash
python3 sql/snowflake/labs/snowpark_dbt_lab/verify_snowflake_lab.py
```

---

## Core Architectural Rules of Thumb

1. **Right-Size Before Scaling Out**: Doubling a warehouse (`M` -> `L`) doubles hourly credits (`4` -> `8` cr/hr) and halves runtime *only* when queries are CPU/memory/spill-bound. If a query spends 80% of time scanning unpruned micro-partitions or queuing on locks, add clustering keys / search optimization instead of resizing up.
2. **Default to `AUTO_SUSPEND = 60` + `AUTO_RESUME = TRUE`**: Never set `AUTO_SUSPEND = 300` on interactive or ELT warehouses unless local SSD cache warmth is provably saving more than the idle credit burn.
3. **Separate Workloads by SLA, Not by Team**: Isolate *Ingestion* (XS/S), *dbt Batch Transform* (M/L), and *BI Concurrency* (multi-cluster `S`/`M` with `ECONOMY` or `STANDARD` scaling) so BI dashboards never queue behind heavy `MERGE` jobs.
4. **Monitor Remote Disk Spill (`BYTES_SPILLED_TO_REMOTE_STORAGE`)**: Local SSD spill degrades latency 2–5x; remote object storage spill degrades latency 10–50x and signals an undersized warehouse or skewed join.
