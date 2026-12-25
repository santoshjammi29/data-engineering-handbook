# Databricks Free Edition — Zero-to-E2E Quickstart (Including Genie & AI/BI)

> **Goal:** Take a learner from zero workspace setup on **Databricks Free Edition** (Serverless compute + Unity Catalog) through historical & incremental Medallion ingestion (`Bronze -> Silver -> Gold`), **Databricks Genie** natural-language analytics, and AI/BI dashboard publishing.

## End-to-End Flow

```mermaid
flowchart LR
    SRC["Sample CSV / Parquet or External Cloud Data"] -->|"Upload or Read (Volume)"| BRZ["Bronze Delta Table (Raw Append)"]
    BRZ -->|"Historical + Incremental MERGE"| SLV["Silver Delta Table (Typed & Deduped)"]
    SLV -->|"Star Schema / OBT Aggregation"| GLD["Gold Analytics Table (Liquid Clustered)"]
    GLD -->|"Curated Instructions & Sample SQL"| GENIE["Databricks Genie Space"]
    GLD -->|"KPI Tiles & Filters"| AIBI["AI/BI Lakeview Dashboard"]
```

## 1. Free Edition Workspace & Serverless Setup

1. **Provisioning & Compute Model:** Databricks Free Edition provides managed **Serverless Compute** out of the box (no cloud IAM/VPC bootstrapping required to run notebooks, SQL queries, or workflows).
2. **Free Edition Guardrails (Know Before Building):**
   - Serverless compute enforces per-session memory, concurrency, and daily quota caps — keep learning datasets compact (thousands to low millions of rows) and avoid unbounded `collect()` or wide cross-joins.
   - Use **Unity Catalog Volumes** (`/Volumes/<catalog>/<schema>/<volume_name>/`) for raw landing files instead of legacy DBFS root paths (`/FileStore` or `dbfs:/`).
3. **Catalog Hierarchy:** Organize objects under `<catalog>.<schema>.<table>` (e.g., `workspace.bronze`, `workspace.silver`, `workspace.gold`).

## 2. Step-by-Step Medallion Pipeline (Historical + Incremental)

### Step A — Create Schemas & Volume
```sql
CREATE SCHEMA IF NOT EXISTS workspace.bronze;
CREATE SCHEMA IF NOT EXISTS workspace.silver;
CREATE SCHEMA IF NOT EXISTS workspace.gold;
CREATE VOLUME IF NOT EXISTS workspace.bronze.raw_landing;
```

### Step B — Bronze Ingestion (Historical Backfill + File Arrival Metadata)
```python
from pyspark.sql import functions as F

raw_df = (
    spark.read.format("csv")
    .option("header", "true")
    .option("inferSchema", "true")
    .load("/Volumes/workspace/bronze/raw_landing/fmcg_orders/")
    .withColumn("_ingested_at", F.current_timestamp())
    .withColumn("_source_file", F.col("_metadata.file_path"))
)

raw_df.write.format("delta").mode("append").saveAsTable("workspace.bronze.orders_raw")
```

### Step C — Silver Incremental Upsert (`MERGE INTO` with Deduplication)
Real-world feeds deliver both initial historical loads and late-arriving updates. Deduplicate each batch by `(order_id)` keeping the latest `updated_at` before running `MERGE`:

```sql
CREATE TABLE IF NOT EXISTS workspace.silver.orders_clean (
    order_id STRING NOT NULL,
    customer_id STRING NOT NULL,
    sku_id STRING NOT NULL,
    order_date DATE NOT NULL,
    net_amount DECIMAL(18, 2) NOT NULL,
    updated_at TIMESTAMP NOT NULL
)
USING DELTA
CLUSTER BY (order_date, customer_id);

MERGE INTO workspace.silver.orders_clean AS tgt
USING (
    SELECT order_id, customer_id, sku_id,
           CAST(order_date AS DATE) AS order_date,
           CAST(net_amount AS DECIMAL(18, 2)) AS net_amount,
           CAST(updated_at AS TIMESTAMP) AS updated_at
    FROM workspace.bronze.orders_raw
    QUALIFY ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY updated_at DESC) = 1
) AS src
ON tgt.order_id = src.order_id
WHEN MATCHED AND src.updated_at > tgt.updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;
```

### Step D — Gold Serving Layer (Star Schema or Wide OBT)
```sql
CREATE OR REPLACE TABLE workspace.gold.daily_sku_revenue
CLUSTER BY (order_date) AS
SELECT
    order_date,
    sku_id,
    COUNT(DISTINCT order_id) AS order_count,
    COUNT(DISTINCT customer_id) AS active_customers,
    SUM(net_amount) AS total_net_revenue
FROM workspace.silver.orders_clean
GROUP BY order_date, sku_id;
```

## 3. Configuring Databricks Genie Spaces

**Databricks Genie** translates natural-language business questions into Unity Catalog SQL over your Gold tables. Accuracy depends primarily on **metadata hygiene**:

1. **Add Table & Column Comments in Unity Catalog:**
   ```sql
   COMMENT ON TABLE workspace.gold.daily_sku_revenue IS
     'Daily net revenue (after discounts, excluding tax) aggregated by order_date and sku_id.';
   COMMENT ON COLUMN workspace.gold.daily_sku_revenue.total_net_revenue IS
     'Sum of net_amount in USD after returns and promotions.';
   ```
2. **Keep Gold Schemas Narrow & Unambiguous:** Expose 2–5 clean Gold tables/views (either a crisp Star Schema or a pre-joined One Big Table) rather than raw Bronze tables with cryptic flags.
3. **Seed Genie Instructions & Sample SQL:**
   - Define fiscal calendar rules (e.g., `"Fiscal year starts April 1"`).
   - Pin 3–5 verified SQL examples (e.g., month-over-month growth, top 10 SKUs by net revenue) so Genie learns your exact KPI definitions.
   - Add **Benchmarks** in the Genie UI so changes to tables or instructions can be regression-tested against expected SQL results.

## 4. Publishing an AI/BI Dashboard & Stakeholder Review

1. Create an **AI/BI Dashboard** directly from `workspace.gold.daily_sku_revenue` with global date-range and `sku_id` parameter filters.
2. Add **SQL Warehouse / Serverless** schedule refreshes or link the notebook workflow to refresh Gold tables daily before 07:00 UTC.
3. Share the dashboard and Genie space with read-only `SELECT` Unity Catalog permissions on `workspace.gold.*` while keeping `bronze` and `silver` restricted to engineering roles.

## Cross-Links

- [Databricks Track Home](../README.md)
- [Lakeflow Designer & Declarative Streaming](lakeflow_designer_declarative_streaming.md)
- [OBT vs. Star Schema vs. Data Vault 2.0](../../data-system-design/docs/obt_vs_star_schema_vs_data_vault.md)
