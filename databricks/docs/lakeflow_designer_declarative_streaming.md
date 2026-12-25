# Lakeflow Designer & Declarative Streaming Walkthrough

> **Core Shift:** **Lakeflow Declarative Pipelines** (evolved from Delta Live Tables / DLT) separate *what* your Medallion graph should compute from *how* checkpoints, retries, schema evolution, and autoscaling clusters are orchestrated. **Lakeflow Designer** adds a visual low-code canvas that compiles directly into version-controlled declarative SQL/Python pipeline code.

## 1. Visual Authoring to Git-Backed Code

```mermaid
flowchart LR
    MQ["Cloud Message Queue / Storage (SQS+S3, Event Hubs, Kafka)"] -->|"Streaming Ingestion (Auto Loader / Connector)"| BRZ["Bronze Streaming Table (Append-Only)"]
    BRZ -->|"Data Quality Expectations"| EXP{"EXPECT OR DROP / QUARANTINE"}
    EXP -->|"Valid Rows"| SLV["Silver Streaming Table (AUTO CDC / SCD2)"]
    EXP -->|"Violations"| QRT["Quarantine Delta Table (Audit)"]
    SLV -->|"Incremental Refresh"| GLD["Gold Materialized View (BI & Genie)"]
    LD["Lakeflow Designer Canvas"] -.->|"Generates & Syncs"| CODE["Declarative SQL / Python in Git (DABs)"]
```

## 2. How Lakeflow Designer Works

| Feature | Visual Canvas (Lakeflow Designer) | Underlying Declarative Engine |
| :--- | :--- | :--- |
| **Target Audience** | Analysts & analytics engineers building fast Medallion DAGs | Data & platform engineers governing CI/CD via Databricks Asset Bundles (`DABs`) |
| **Output Artifact** | Visual node graph (Sources -> Transforms -> Targets) | Clean declarative SQL (`CREATE STREAMING TABLE`, `CREATE MATERIALIZED VIEW`) or Python (`@dlt.table` / `dp.table`) |
| **Schema & Lineage** | Automatic column-level lineage & inline data previews | Unity Catalog lineage + automatic topological dependency resolution |
| **Deployment** | One-click dev dry-run & pipeline validation | Automated multi-environment promotion (`dev -> test -> prod`) via `databricks bundle deploy` |

## 3. Declarative Streaming Patterns (SQL & Python)

### A. Streaming Table Ingestion from Cloud Queues (`cloud_files` / Auto Loader)
When ingesting millions of small JSON/Parquet objects from S3/ADLS/GCS, use **Auto Loader file-notification mode** (backed by AWS SQS/SNS, Azure Event Grid/Queue Storage, or GCP Pub/Sub) rather than expensive directory listing:

```sql
CREATE OR REFRESH STREAMING TABLE bronze_clickstream
COMMENT "Raw clickstream events ingested incrementally via Auto Loader file notifications."
AS SELECT
    *,
    _metadata.file_path AS source_file,
    current_timestamp() AS ingested_at
FROM STREAM read_files(
    '/Volumes/prod/landing/clickstream/',
    format => 'json',
    cloudFiles.useNotifications => 'true',
    cloudFiles.schemaEvolutionMode => 'addNewColumns'
);
```

### B. Kafka / Event Hubs Streaming + Data Quality Expectations
Define declarative quality rules directly on streaming tables rather than writing brittle custom filter + counter boilerplate:

```sql
CREATE OR REFRESH STREAMING TABLE silver_orders_valid (
    CONSTRAINT valid_order_id EXPECT (order_id IS NOT NULL) ON VIOLATION DROP ROW,
    CONSTRAINT positive_amount EXPECT (amount_usd > 0) ON VIOLATION FAIL UPDATE
)
AS SELECT
    CAST(order_id AS STRING) AS order_id,
    CAST(customer_id AS STRING) AS customer_id,
    CAST(amount_usd AS DECIMAL(18, 2)) AS amount_usd,
    CAST(event_ts AS TIMESTAMP) AS event_ts
FROM STREAM(bronze_orders)
WATERMARK event_ts DELAY OF INTERVAL 15 MINUTES;
```

### C. Quarantine Pattern (Zero Silent Data Loss)
Instead of dropping malformed records blindly, route failed rows to a dedicated quarantine table using inverted constraints:

```python
import dlt
from pyspark.sql import functions as F

RULES = {
    "valid_order_id": "order_id IS NOT NULL",
    "positive_amount": "amount_usd > 0",
}
QUARANTINE_FILTER = f"NOT ({' AND '.join(RULES.values())})"

@dlt.table(name="silver_orders_quarantine")
def silver_orders_quarantine():
    return (
        dlt.read_stream("bronze_orders")
        .filter(QUARANTINE_FILTER)
        .withColumn("_quarantined_at", F.current_timestamp())
    )
```

### D. `AUTO CDC` (`APPLY CHANGES INTO`) & Materialized Views
- **Streaming Table (`CREATE STREAMING TABLE`):** Stateful append-only or `AUTO CDC` (`SCD Type 1` or `SCD Type 2`) processing each new event/file **exactly once** via RocksDB checkpoints.
- **Materialized View (`CREATE MATERIALIZED VIEW`):** Declarative Gold aggregation/join table automatically choosing **incremental refresh** when upstream tables are append-only Delta with Row Tracking enabled, or falling back safely to recomputation when non-incremental operators are used.

## 4. Operational Checklist Before Production Cutover

1. **Enable Row Tracking** on upstream Delta tables feeding Materialized Views so incremental refresh does not fall back to full table scans.
2. **Always Set Watermarks** (`WATERMARK ts DELAY OF INTERVAL ...`) on stream-stream joins and streaming aggregations to bound RocksDB state store memory.
3. **Separate Continuous vs. Triggered Modes:** Use **Triggered** (scheduled micro-batch) for 15-minute to hourly SLAs to save 60–80% compute cost; reserve **Continuous** mode strictly for sub-minute operational pipelines.
4. **Promote via DABs:** Export or sync Lakeflow Designer pipelines into `resources/*.pipeline.yml` inside your Databricks Asset Bundle so `prod` runs under a Service Principal with automated PR validation.

## Cross-Links

- [Databricks Free Edition Quickstart](databricks_free_edition_e2e_quickstart.md)
- [Databricks Track Home](../README.md)
- [Snowpipe Streaming & Dynamic Tables vs. Lakeflow](../../sql/snowflake/snowpipe_dynamic_tables_vs_lakeflow.md)
