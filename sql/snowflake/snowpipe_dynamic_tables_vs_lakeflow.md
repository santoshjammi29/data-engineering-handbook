# Snowpipe, Snowpipe Streaming & Dynamic Tables vs. Databricks Lakeflow

> **Navigation:** [Snowflake Track](README.md) · [Virtual Warehouse FinOps](virtual_warehouse_finops.md) · [Snowpark + dbt Lab](labs/snowpark_dbt_lab/README.md)

Modern lakehouses converge on **declarative incremental pipelines** and **open table formats**. This guide compares Snowflake's ingestion and transformation stack (**Snowpipe**, **Snowpipe Streaming**, **Dynamic Tables**, **Apache Iceberg / Polaris**) against Databricks (**Auto Loader**, **Lakeflow Declarative Pipelines / DLT**, **Delta Lake / UniForm**).

---

## 1. End-to-End Streaming & Declarative Architecture

```mermaid
flowchart LR
    subgraph Snowflake["Snowflake Declarative Stack"]
        K1["Kafka / App SDK"] -->|"gRPC Rowsets (~1-5s)"| SPS["Snowpipe Streaming"]
        S3_1["S3 / ADLS Files"] -->|"Event Notification (~1 min)"| SP["Snowpipe (File-Based)"]
        SPS --> Raw1["Bronze Table"]
        SP --> Raw1
        Raw1 -->|"TARGET_LAG = '1 minute'"| DT1["Dynamic Table (Silver)"]
        DT1 -->|"TARGET_LAG = '5 minutes'"| DT2["Dynamic Table (Gold)"]
    end

    subgraph Databricks["Databricks Lakeflow Stack"]
        K2["Kafka / Event Hubs"] -->|"Structured Streaming"| LS["Lakeflow Streaming Table"]
        S3_2["S3 / ADLS Files"] -->|"Auto Loader (cloudFiles)"| LS
        LS -->|"EXPECT / Apply Changes"| MV["Materialized View /<br/>Lakeflow Silver-Gold"]
    end
```

---

## 2. Ingestion Layer: Snowpipe vs. Snowpipe Streaming vs. Auto Loader

| Capability | Snowflake Snowpipe (Classic) | Snowflake Snowpipe Streaming | Databricks Auto Loader (`cloudFiles`) |
| :--- | :--- | :--- | :--- |
| **Input Granularity** | **Files** staged in S3 / ADLS / GCS | **In-memory rows** pushed via Java/Kafka SDK over gRPC | **Files** in S3 / ADLS / GCS (directory listing or file notifications) |
| **Typical Latency** | 45 seconds – 2 minutes | **1 – 5 seconds** (near real-time) | Seconds (Continuous) to minutes (Triggered `AvailableNow`) |
| **Billing Model** | Serverless compute + per-file overhead (0.06 cr per 1,000 files) | Throughput-based Serverless compute + client-side SDK | DBU compute (Serverless or classic cluster); zero per-file fee |
| **Schema Drift Handling** | `MATCH_BY_COLUMN_NAME`, `INFER_SCHEMA` | `ENABLE_SCHEMA_EVOLUTION = TRUE` on target table | `cloudFiles.schemaEvolutionMode` + `_rescued_data` column |
| **Best Fit** | Micro-batch JSON/Parquet landing in object storage | Direct Kafka Connect / CDC row streams without staging files | High-volume cloud storage ingestion (millions of files/day via RocksDB state) |

---

## 3. Declarative Transformations: Dynamic Tables vs. Lakeflow Declarative Pipelines (DLT)

Both **Snowflake Dynamic Tables** and **Databricks Lakeflow Declarative Pipelines (DLT)** replace brittle Airflow/cron `MERGE` DAGs with declarative `SELECT` queries whose incremental refresh schedule is managed by the engine.

| Feature | Snowflake Dynamic Tables | Databricks Lakeflow Declarative Pipelines (DLT) |
| :--- | :--- | :--- |
| **Core Abstraction** | `CREATE DYNAMIC TABLE ... TARGET_LAG = '5 minutes'` | `@dp.table` / `CREATE OR REFRESH STREAMING TABLE` / `MATERIALIZED VIEW` |
| **Freshness Control** | `TARGET_LAG` (`'1 minute'`, `'1 hour'`, or `'DOWNSTREAM'`) | Triggered vs Continuous mode + pipeline schedule |
| **Refresh Mechanism** | `REFRESH_MODE = AUTO` (chooses `INCREMENTAL` or `FULL` based on SQL operators) | Enzyme / Delta incrementalizer for Streaming Tables & Materialized Views |
| **Downstream Chaining** | Setting `TARGET_LAG = 'DOWNSTREAM'` cascades refresh only when downstream consumers need it | Automatic DAG resolution across Bronze -> Silver -> Gold inside pipeline |
| **Data Quality Expectations** | Not built into `CREATE DYNAMIC TABLE` syntax; use Data Metric Functions (DMFs) / dbt tests | First-class declarative expectations: `EXPECT`, `EXPECT OR DROP`, `EXPECT OR FAIL` + quarantine |
| **CDC / SCD Type 2** | Window `QUALIFY ROW_NUMBER()` or Streams + Tasks (`MERGE`) | Declarative `AUTO CDC INTO` (`APPLY CHANGES INTO`) supporting SCD Type 1 & SCD Type 2 |
| **Compute Engine** | Dedicated Virtual Warehouse (or Serverless Dynamic Tables) | Lakeflow Serverless or classic cluster with Photon C++ vectorized engine |

### Side-by-Side Code Comparison

#### Snowflake Dynamic Table (`TARGET_LAG` + `INCREMENTAL`)
```sql
CREATE OR REPLACE DYNAMIC TABLE silver_orders
  TARGET_LAG = '5 minutes'
  WAREHOUSE = WH_TRANSFORM_M
  REFRESH_MODE = AUTO
  INITIALIZE = ON_CREATE
AS
SELECT
    order_id,
    customer_id,
    status,
    amount_usd,
    updated_at
FROM bronze_orders_raw
QUALIFY ROW_NUMBER() OVER (
    PARTITION BY order_id
    ORDER BY updated_at DESC
) = 1;
```

#### Databricks Lakeflow Declarative SQL (`STREAMING TABLE` + `AUTO CDC`)
```sql
CREATE OR REFRESH STREAMING TABLE bronze_orders_raw
AS SELECT *, _metadata.file_path AS source_file
FROM STREAM read_files('/Volumes/prod/raw/orders', format => 'json');

CREATE OR REFRESH STREAMING TABLE silver_orders (
  CONSTRAINT valid_amount EXPECT (amount_usd >= 0) ON VIOLATION DROP ROW
);

CREATE FLOW silver_orders_cdc AS
AUTO CDC INTO silver_orders
FROM STREAM(bronze_orders_raw)
KEYS (order_id)
SEQUENCE BY updated_at
STORED AS SCD TYPE 1;
```

---

## 4. Open Table Formats: Apache Iceberg, Apache Polaris & Delta UniForm

| Capability | Snowflake + Apache Iceberg / Polaris | Databricks + Delta Lake / UniForm |
| :--- | :--- | :--- |
| **Primary Format** | Proprietary Snowflake Micro-Partitions (FDC) or **Snowflake-managed / Externally-managed Iceberg** | **Delta Lake 3.x** (with **UniForm** generating Iceberg metadata asynchronously) |
| **Open Catalog** | **Apache Polaris (incubating)** / Snowflake Open Catalog (Iceberg REST Catalog spec) | **Unity Catalog** (supports Iceberg REST Catalog API + Delta + Lakehouse Federation) |
| **Storage Ownership** | Customer external volume (S3/ADLS/GCS) for Iceberg tables — zero Snowflake storage lock-in | Customer S3/ADLS/GCS bucket governed by Unity Catalog Storage Credentials |
| **Multi-Engine Interop** | Spark, Trino, Flink, DuckDB read/write Iceberg via Polaris REST endpoints | Spark, Trino, Snowflake, BigQuery read Delta or Iceberg via UniForm / UC Iceberg REST |
| **Key Trade-Off** | Snowflake-managed Iceberg supports full DML & Dynamic Tables; externally-managed Iceberg is read-only inside Snowflake with catalog sync latency | UniForm enables one-copy Parquet files readable by Iceberg clients, though Deletion Vectors require compatible Iceberg v2/v3 readers |

---

## 5. When to Choose Which Pattern

1. **Choose Snowflake Dynamic Tables** when your SQL team wants zero-orchestrator incremental pipelines inside a single SQL warehouse footprint and already models transformations with SQL/dbt.
2. **Choose Snowpipe Streaming + Dynamic Tables** when Kafka/CDC rows must land in < 5 seconds without managing intermediary Parquet staging jobs.
3. **Choose Databricks Lakeflow (DLT)** when you need built-in `AUTO CDC` (SCD Type 1/2), row-level quality expectations with automatic quarantine routing, complex Python/PySpark UDFs, or Petabyte-scale Photon streaming.
4. **Choose Open Iceberg (Polaris / Unity Catalog)** when multiple query engines (Snowflake + Spark + Trino + DuckDB) must share one immutable Parquet copy without ETL duplication.
