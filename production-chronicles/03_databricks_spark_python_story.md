# Chapter 03 — Azure Databricks: Spark, PySpark, Spark SQL & Python Production Lifecycle Story

> **Canonical Spine:** [`00_platform_spine_and_architecture.md`](00_platform_spine_and_architecture.md) · **Parent Index:** [`README.md`](README.md)  
> **Architecture Visuals:** [Databricks Medallion Architecture](../assets/whiteboards/databricks_medallion_architecture.webp) · [Spark AQE Architecture](../assets/whiteboards/spark_aqe_architecture_diagram.webp) · [Databricks DABs DevOps Pipeline](../assets/whiteboards/databricks_dabs_devops_pipeline.webp)  
> **FinScale Scope:** Medallion Lakehouse compute (`adb-finscale-pay-prod-uks`) processing **18M–25M daily settled transactions (~140 GB/day incremental, 38 TB active Silver/Gold history)** via **DBR 15.4 LTS+**, **Photon**, **Unity Catalog**, **Delta Lake 3.2+** (Liquid Clustering, Deletion Vectors, CDF), **PySpark**, **Spark SQL**, and **Databricks Asset Bundles (DABs)**.

---

## Interview Story Framing (60-Second & 3-Minute Walkthroughs)

### 60-Second Executive Pitch

> "At FinScale, I architected our Azure Databricks Medallion Lakehouse (`adb-finscale-pay-prod-uks`) on **Unity Catalog**, **Delta Lake 3.2+**, and **Photon** to process **18M–25M daily payment transactions (~140 GB/day)** across Bronze, Silver, and Gold tiers. Rather than scattered workspace notebooks, we packaged all PySpark and Spark SQL logic into a typed Python wheel (`finscale_lakehouse`) deployed via **Databricks Asset Bundles (`databricks.yml`)** with OIDC Workload Identity Federation. Every table uses 3-level Unity Catalog governance (`finscale_prod.silver.*`), **Auto Loader** (`cloudFiles`) with schema evolution rescue, **Liquid Clustering** (`CLUSTER BY`) and **Deletion Vectors** for fast `MERGE INTO` upserts, and **Write-Audit-Publish (WAP)** data-quality gates before exposing Gold Delta tables zero-copy to Microsoft Fabric via **OneLake Shortcuts**. On the FinOps and reliability front, migrating interactive workloads to ephemeral Job Compute + Photon cut DBU spend by **~48%**, and after rescuing a `SEV-1` `ExecutorLostFailure (Exit Code 137)` + Driver OOM caused by a 6 GB `broadcast()` hint and un-salted `NULL` merchant skew, we institutionalized AQE skew-join tuning, pre-join cardinality assertions, and cluster policy guardrails."

### 3-Minute Principal Architecture Walkthrough

1. **Provisioning & Zero-Trust Storage Governance:** Workspaces (`adb-finscale-pay-{dev,uat,prod}-uks`) run with **VNet Injection**, **Secure Cluster Connectivity (No Public IP)**, and **Front-End/Back-End Private Link**. We completely banned legacy DBFS mounts (`dbutils.fs.mount`) and cluster-level storage keys. Instead, **Unity Catalog** (`metastore-finscale-uksouth`) governs three isolated catalogs (`finscale_dev`, `finscale_uat`, `finscale_prod`) backed by separate ADLS Gen2 accounts (`stfinscalepay{env}01`) via **Azure Databricks Access Connectors** (`ac-finscale-uc-{env}`) and scoped **External Locations**. Cluster Policies lock runtime versions to **DBR 15.4 LTS+**, enforce **Photon** on Silver/Gold jobs, mandate On-Demand drivers with Spot workers for cost-effective fault tolerance, and enforce a `15-minute` auto-termination ceiling on interactive clusters.
2. **Medallion Engineering Across Python, PySpark & Spark SQL:** Upstream ADF (`mi-finscale-adf-prod`, see [`01_adf_production_story.md`](01_adf_production_story.md)) lands raw Parquet/JSON into `bronze` and triggers Databricks Workflows via `/api/2.1/jobs/run-now` with an `idempotency_token` and pinned `window_end_utc`. Bronze uses **Auto Loader** (`cloudFiles`) with `_rescued_data` capture; Silver executes idempotent **Spark SQL `MERGE INTO`** and PySpark **Higher-Order Functions** (`TRANSFORM`, `FILTER`) with `DECIMAL(18,4)` banking precision, **Liquid Clustering**, **Deletion Vectors**, and **Change Data Feed (CDF)**; Gold builds curated star-schema facts and daily settlement aggregates with `QUALIFY` deduplication and `V-Order`-friendly `128 MB–512 MB` compaction for downstream Fabric **OneLake Shortcuts** (`06_microsoft_fabric_production_story.md`).
3. **Engineering Rigor, Testing & DABs CI/CD:** All business transformations live in a modular `src/finscale_lakehouse/` Python package (never inline notebook spaghetti), tested locally with `pytest`, a shared `SparkSession` fixture, and `chispa` (`assert_df_equality`), statically verified with `ruff` and `mypy --strict`, and validated with `databricks bundle validate`. CI builds the immutable `.whl` **once**, promotes it across `dev` → `uat` → `prod` via **OIDC WIF** (`databricks bundle deploy -t prod`) running under a least-privilege Service Principal (`run_as`), and enforces Delta `EXPECT` / WAP quarantine checks prior to Gold publication.
4. **Performance, FinOps & `SEV-1` Incident Mastery:** We tune joins systematically using `df.explain("formatted")` and Spark UI (`BroadcastHashJoin` vs. `SortMergeJoin`), Adaptive Query Execution (`spark.sql.adaptive.enabled`), and `OPTIMIZE`/`VACUUM` (`RETAIN 168 HOURS` + `REORG TABLE ... APPLY (PURGE)` for GDPR erasure). When a backfill pushed a merchant dimension past `6 GB` behind an explicit `broadcast()` hint while `NULL`/`"UNKNOWN"` merchant keys concentrated `78%` of shuffle bytes onto a single executor (`Exit Code 137`), we stabilized the `05:30 UTC` regulatory close by removing the forced broadcast hint, filtering/salting sentinel keys, enabling AQE skew join splitting, and adding automated pre-join cardinality circuit breakers.

### Databricks Medallion & Compute Architecture

```mermaid
flowchart LR
    subgraph ING["Upstream Seam (ADF & Operational Landing)"]
        ADF["Azure Data Factory (mi-finscale-adf-prod)"]
        LAND["ADLS Gen2 Landing Zone (Parquet & JSON)"]
    end

    subgraph UC["Unity Catalog Governance (finscale_prod)"]
        SC["Storage Credential (ac-finscale-uc-prod)"]
        BRZ["finscale_prod.bronze (Auto Loader + _rescued_data)"]
        SLV["finscale_prod.silver (MERGE INTO + Liquid Clustering + DVs + CDF)"]
        QUAR["finscale_prod.silver.settlement_quarantine (WAP Audit Table)"]
        GLD["finscale_prod.gold (Fact & Dim Delta 3.2+ Tables)"]
    end

    subgraph COMP["Databricks Compute & DABs"]
        JOBS["Ephemeral Job Compute (DBR 15.4 LTS + Photon)"]
        DABS["DABs Bundle (databricks.yml + finscale_lakehouse.whl)"]
    end

    subgraph SERVE["Downstream Serving Seam"]
        OL["Microsoft Fabric OneLake Shortcut (abfss://gold@stfinscalepayprod01)"]
    end

    ADF -->|"Jobs API 2.1 run-now (idempotency_token)"| JOBS
    LAND -->|"Auto Loader cloudFiles"| BRZ
    DABS -->|"Deploys python_wheel_task & pipelines"| JOBS
    SC -.->|"Managed Identity RBAC"| BRZ
    SC -.->|"Managed Identity RBAC"| SLV
    SC -.->|"Managed Identity RBAC"| GLD
    BRZ -->|"PySpark + Spark SQL Transform"| JOBS
    JOBS -->|"Idempotent Upsert"| SLV
    JOBS -->|"Failed DQ Expectations"| QUAR
    SLV -->|"Gold Aggregation + OPTIMIZE"| GLD
    GLD -->|"Zero-Copy Delta Read"| OL
```

---

## Stage 1 — Provisioning & Configuration

### Unity Catalog 3-Level Namespace & Storage Credentials

FinScale enforces strict isolation across `DEV`, `UAT`, and `PROD` at both the Azure subscription level (`sub-finscale-nonprod` vs. `sub-finscale-prod`) and inside **Unity Catalog** (`catalog.schema.table`). Each environment provisions its own **Azure Databricks Access Connector** (`ac-finscale-uc-{env}`) with `Storage Blob Data Contributor` scoped solely to that environment's ADLS Gen2 account (`stfinscalepay{env}01`).

```sql
-- infra/unity_catalog/01_setup_catalog_and_locations.sql
-- Executed once per environment via privileged metastore admin pipeline

CREATE STORAGE CREDENTIAL IF NOT EXISTS sc_finscale_adls_prod
WITH AZURE_MANAGED_IDENTITY (
    ACCESS_CONNECTOR_ID = '/subscriptions/<sub-id>/resourceGroups/rg-finscale-pay-prod-uks/providers/Microsoft.Databricks/accessConnectors/ac-finscale-uc-prod'
)
COMMENT 'Zero-secret Managed Identity credential for finscale_prod ADLS Gen2';

CREATE EXTERNAL LOCATION IF NOT EXISTS ext_finscale_prod_root
URL 'abfss://lakehouse@stfinscalepayprod01.dfs.core.windows.net/'
WITH (STORAGE CREDENTIAL sc_finscale_adls_prod)
COMMENT 'Isolated PROD lakehouse root container';

CREATE CATALOG IF NOT EXISTS finscale_prod
MANAGED LOCATION 'abfss://lakehouse@stfinscalepayprod01.dfs.core.windows.net/uc_managed/'
COMMENT 'Production regulated payments and treasury ledger catalog';

CREATE SCHEMA IF NOT EXISTS finscale_prod.bronze
MANAGED LOCATION 'abfss://bronze@stfinscalepayprod01.dfs.core.windows.net/'
COMMENT 'Raw append-only Auto Loader tables with _rescued_data and ingestion metadata';

CREATE SCHEMA IF NOT EXISTS finscale_prod.silver
MANAGED LOCATION 'abfss://silver@stfinscalepayprod01.dfs.core.windows.net/'
COMMENT 'Deduplicated, conformed Delta 3.2+ entities with Liquid Clustering & CDF';

CREATE SCHEMA IF NOT EXISTS finscale_prod.gold
MANAGED LOCATION 'abfss://gold@stfinscalepayprod01.dfs.core.windows.net/'
COMMENT 'Curated star-schema facts and dimensions exposed zero-copy to Fabric OneLake';
```

### Cluster Policies & Compute Tiering (Serverless vs. Job Compute vs. All-Purpose)

Engineers cannot spin up unbounded clusters in `adb-finscale-pay-{env}-uks`. **Cluster Policies** enforce runtime standards, **Photon** acceleration, Spot/On-Demand topology, and automatic termination:

| Compute Type | FinScale Workload | Policy / Configuration Guardrails | Relative DBU Cost |
| :--- | :--- | :--- | :--- |
| **Serverless Jobs / SQL Warehouse** | Ad-hoc analyst SQL, lightweight Bronze ingestion, fast `< 5 min` orchestration steps | Unity Catalog required; `10 min` warehouse auto-stop; instant `2–5 s` startup (zero VM boot tax) | Medium per-DBU, **lowest total cost** for spiky/short jobs |
| **Ephemeral Job Compute (`Photon`)** | Scheduled Silver/Gold batch pipelines (`18M–25M` rows/day), heavy shuffles & `MERGE INTO` | `DBR 15.4 LTS+`, `Photon` enabled, **On-Demand Driver** (`Standard_E8ds_v5`), **Spot Workers** (`Standard_E8ds_v5`, fallback to On-Demand), `spark_conf` locks `AQE = true` | **~40–60% lower DBU rate** than All-Purpose Compute |
| **All-Purpose Interactive Compute** | `DEV` interactive debugging and `UAT` ad-hoc triage only (banned for scheduled `PROD` jobs) | Fixed max `2–4` workers (`DEV`), **`15 min` auto-termination**, `Single User` / `Shared` UC access mode | Highest DBU rate (strictly gated in `PROD`) |

```json
{
  "spark_version": {
    "type": "regex",
    "pattern": "^15\\.4\\.x-scala2\\.12$|^16\\.[0-9]+\\.x-scala2\\.12$",
    "defaultValue": "15.4.x-scala2.12"
  },
  "runtime_engine": {
    "type": "fixed",
    "value": "PHOTON",
    "hidden": false
  },
  "data_security_mode": {
    "type": "fixed",
    "value": "USER_ISOLATION"
  },
  "autotermination_minutes": {
    "type": "range",
    "minValue": 5,
    "maxValue": 15,
    "defaultValue": 15
  },
  "azure_attributes.availability": {
    "type": "fixed",
    "value": "SPOT_WITH_FALLBACK_AZURE"
  },
  "azure_attributes.first_on_demand": {
    "type": "fixed",
    "value": 1,
    "comment": "Driver node MUST stay On-Demand to prevent Spot preemption wiping SparkContext"
  },
  "spark_conf.spark.sql.adaptive.enabled": {
    "type": "fixed",
    "value": "true"
  },
  "custom_tags.cost_center": {
    "type": "regex",
    "pattern": "^finscale-(payments|treasury|risk)$"
  }
}
```

> [!IMPORTANT]
> Setting `azure_attributes.first_on_demand: 1` is non-negotiable: Spark allocates the **Driver** to the first node. If Spot eviction kills an executor, Spark retries lost tasks on surviving workers; if Spot eviction kills the Driver, the entire job crashes immediately and loses in-flight state.

### DABs (`databricks.yml`) & Python Wheel (`pyproject.toml`) Scaffold

FinScale structures the Databricks codebase as a standard installable Python package managed via `uv` / `hatchling` and orchestrated by **Databricks Asset Bundles (DABs)**:

```text
finscale-databricks/
├── databricks.yml                  # Bundle root: variables, targets (dev/uat/prod), run_as
├── resources/
│   ├── settlement_etl_job.yml      # Multi-task Workflow (Bronze -> Silver -> Gold + DQ)
│   └── payment_dlt_pipeline.yml    # Lakeflow Declarative Pipeline (DLT) for streaming CDC
├── pyproject.toml                  # Typed package metadata, dependencies, ruff/mypy/pytest config
├── src/
│   └── finscale_lakehouse/
│       ├── __init__.py
│       ├── cli.py                  # Entrypoints registered for python_wheel_task
│       ├── config.py               # Pydantic v2 runtime parameter & catalog validation
│       ├── transforms/
│       │   ├── bronze_autoloader.py
│       │   ├── silver_settlements.py
│       │   └── gold_merchant_summary.py
│       └── quality/
│           └── expectations.py     # Reusable DQ contracts & WAP quarantine logic
└── tests/
    ├── conftest.py                 # Session-scoped local SparkSession + Delta extensions
    ├── test_silver_settlements.py  # chispa assert_df_equality unit tests
    └── test_sql_contracts.py
```

```toml
# pyproject.toml
[build-system]
requires = ["hatchling>=1.25.0"]
build-backend = "hatchling.build"

[project]
name = "finscale-lakehouse"
version = "1.4.2"
requires-python = ">=3.11,<3.13"
dependencies = [
    "pydantic>=2.9.0,<3.0.0",
]

[project.optional-dependencies]
dev = [
    "pyspark==3.5.3",
    "delta-spark==3.2.1",
    "chispa>=0.10.1",
    "pytest>=8.3.0",
    "ruff>=0.7.0",
    "mypy>=1.13.0",
]

[project.scripts]
finscale-silver = "finscale_lakehouse.cli:run_silver_settlements"
finscale-gold = "finscale_lakehouse.cli:run_gold_merchant_summary"

[tool.hatch.build.targets.wheel]
packages = ["src/finscale_lakehouse"]

[tool.mypy]
python_version = "3.11"
strict = true
warn_unused_ignores = true

[tool.ruff.lint]
select = ["E", "F", "W", "B", "UP", "I", "S"]
```

---

## Stage 2 — Development & Core Engineering Patterns

### Bronze Ingestion with Auto Loader (`cloudFiles`) & Schema Rescue

Upstream ADF drops incremental Parquet and payment gateway JSON batches into `abfss://landing@stfinscalepayprod01.dfs.core.windows.net/`. Rather than running `spark.read.json()` (which triggers an expensive full directory listing `O(N files)` on every run), FinScale uses **Auto Loader** (`cloudFiles`) with file-notification / incremental RocksDB state tracking and `addNewColumns` + `_rescued_data` so unexpected gateway webhook attributes never crash the Bronze pipeline or drop financial fields.

```python
# src/finscale_lakehouse/transforms/bronze_autoloader.py
from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F


def ingest_payment_events_bronze(
    spark: SparkSession,
    landing_uri: str,
    checkpoint_uri: str,
    schema_location_uri: str,
    target_table: str,
    batch_id: str,
) -> None:
    """Stream-in-batch ingestion using Auto Loader availableNow trigger."""
    raw_df: DataFrame = (
        spark.readStream.format("cloudFiles")
        .option("cloudFiles.format", "json")
        .option("cloudFiles.schemaLocation", schema_location_uri)
        .option("cloudFiles.schemaEvolutionMode", "addNewColumns")
        .option("cloudFiles.rescuedDataColumn", "_rescued_data")
        .option("cloudFiles.inferColumnTypes", "true")
        .option(
            "cloudFiles.schemaHints",
            "gross_amount DECIMAL(18,4), fee_amount DECIMAL(18,4), settled_at_utc TIMESTAMP",
        )
        .load(landing_uri)
        .withColumn("_ingest_batch_id", F.lit(batch_id))
        .withColumn("_ingested_at_utc", F.current_timestamp())
        .withColumn("_source_file", F.col("_metadata.file_path"))
    )

    query = (
        raw_df.writeStream.format("delta")
        .outputMode("append")
        .option("checkpointLocation", checkpoint_uri)
        .option("mergeSchema", "true")
        .trigger(availableNow=True)
        .toTable(target_table)
    )
    query.awaitTermination()
```

### Silver Layer: Delta Lake 3.2+ (`Liquid Clustering`, `Deletion Vectors`, `CDF`) & Idempotent `MERGE INTO`

In Delta Lake 3.2+ (`DBR 15.4 LTS+`), FinScale replaced rigid Hive-style `PARTITIONED BY (settlement_date)` + manual `ZORDER BY` on high-cardinality `merchant_id` tables with **Liquid Clustering (`CLUSTER BY`)** and **Deletion Vectors (DVs)**:

* **Why Liquid Clustering:** Hive partitioning on `(settlement_date, region)` created thousands of tiny `< 4 MB` files on low-volume regions while skewing major UK/EU partitions. `CLUSTER BY (settlement_date, merchant_id)` uses incremental Z-cube / Hilbert clustering during `OPTIMIZE`, automatically adapts if query filter keys change (`ALTER TABLE ... CLUSTER BY`), and eliminates static directory-partition skew.
* **Why Deletion Vectors (`enableDeletionVectors = true`):** Standard Delta `MERGE INTO` uses Copy-on-Write (CoW), rewriting an entire `256 MB` Parquet file just to update 3 settlement rows. Deletion Vectors enable **Merge-on-Read (MoR)**: Delta writes a lightweight roaring bitmap (`.bin`) marking deleted row positions and appends only the changed rows, cutting `MERGE` I/O by **60–80%**.
* **Why Change Data Feed (`enableChangeDataFeed = true`):** Emits `_change_type` (`insert`, `update_preimage`, `update_postimage`, `delete`) so downstream Gold incremental aggregations and Synapse parity auditors read only changed Silver rows instead of rescanning `38 TB`.

```sql
-- DDL: Silver conformed payment settlement table (Delta 3.2+ features)
CREATE TABLE IF NOT EXISTS finscale_prod.silver.payment_settlements (
    transaction_id      STRING        NOT NULL,
    merchant_id         STRING        NOT NULL,
    settlement_date     DATE          NOT NULL,
    currency_code       STRING        NOT NULL,
    gross_amount        DECIMAL(18,4) NOT NULL,
    fee_amount          DECIMAL(18,4) NOT NULL,
    net_amount          DECIMAL(18,4) NOT NULL,
    fee_line_items      ARRAY<STRUCT<fee_type: STRING, rate_bps: INT, amount: DECIMAL(18,4)>>,
    settlement_status   STRING        NOT NULL,
    settled_at_utc      TIMESTAMP     NOT NULL,
    _ingest_batch_id    STRING        NOT NULL,
    _updated_at_utc     TIMESTAMP     NOT NULL
)
USING DELTA
CLUSTER BY (settlement_date, merchant_id)
TBLPROPERTIES (
    'delta.enableDeletionVectors' = 'true',
    'delta.enableChangeDataFeed' = 'true',
    'delta.autoOptimize.optimizeWrite' = 'true',
    'delta.autoOptimize.autoCompact' = 'true',
    'delta.minReaderVersion' = '3',
    'delta.minWriterVersion' = '7'
);
```

### PySpark + Spark SQL Engineering: `QUALIFY`, `EXPLODE`, Higher-Order Functions & `DECIMAL(18,4)`

FinScale bans `FLOAT` and `DOUBLE` for monetary amounts (binary IEEE-754 rounding drift fails double-entry ledger reconciliation against SQL Server). All currency math uses **`DECIMAL(18,4)`**. Below is our typed PySpark + Spark SQL Silver enrichment pattern combining native Catalyst functions, `QUALIFY` deduplication, and `MERGE INTO`:

```python
# src/finscale_lakehouse/transforms/silver_settlements.py
from decimal import Decimal
from pyspark.sql import DataFrame, SparkSession, Window
from pyspark.sql import functions as F
from pyspark.sql.types import DecimalType


def transform_bronze_to_silver(
    bronze_df: DataFrame,
    window_start_utc: str,
    window_end_utc: str,
) -> DataFrame:
    """Conform, deduplicate, and compute net settlement amounts with DECIMAL(18,4) precision."""
    # Filter to deterministic ADF window boundary for replay idempotency
    bounded = bronze_df.filter(
        (F.col("settled_at_utc") >= F.lit(window_start_utc).cast("timestamp"))
        & (F.col("settled_at_utc") < F.lit(window_end_utc).cast("timestamp"))
        & F.col("transaction_id").isNotNull()
    )

    # Native Higher-Order Function (HOF) in PySpark — runs in JVM/Photon with zero Python serialization
    # Keep only non-waived fee items and sum them into DECIMAL(18,4)
    with_fees = (
        bounded.withColumn(
            "active_fees",
            F.filter(
                F.coalesce(F.col("fee_line_items"), F.array()),
                lambda item: item["amount"] > F.lit(0),
            ),
        )
        .withColumn(
            "computed_fee_total",
            F.aggregate(
                F.col("active_fees"),
                F.lit(Decimal("0.0000")).cast(DecimalType(18, 4)),
                lambda acc, item: (acc + item["amount"]).cast(DecimalType(18, 4)),
            ),
        )
        .withColumn(
            "gross_amount_dec",
            F.col("gross_amount").cast(DecimalType(18, 4)),
        )
        .withColumn(
            "net_amount",
            (F.col("gross_amount_dec") - F.col("computed_fee_total")).cast(DecimalType(18, 4)),
        )
        .withColumn("settlement_date", F.to_date(F.col("settled_at_utc")))
        .withColumn("_updated_at_utc", F.current_timestamp())
    )

    # Latest event per transaction_id using Window (equivalent to Spark SQL QUALIFY)
    dedup_window = Window.partitionBy("transaction_id").orderBy(
        F.col("settled_at_utc").desc(), F.col("_ingested_at_utc").desc()
    )

    return (
        with_fees.withColumn("_rn", F.row_number().over(dedup_window))
        .filter(F.col("_rn") == 1)
        .drop("_rn")
        .select(
            "transaction_id",
            F.coalesce(F.col("merchant_id"), F.lit("UNKNOWN")).alias("merchant_id"),
            "settlement_date",
            "currency_code",
            F.col("gross_amount_dec").alias("gross_amount"),
            F.col("computed_fee_total").alias("fee_amount"),
            "net_amount",
            F.col("active_fees").alias("fee_line_items"),
            "settlement_status",
            "settled_at_utc",
            "_ingest_batch_id",
            "_updated_at_utc",
        )
    )


def merge_silver_settlements(
    spark: SparkSession,
    staged_df: DataFrame,
    target_table: str,
) -> None:
    """Idempotent Delta MERGE with partition/clustering pruning guard."""
    staged_df.createOrReplaceTempView("vw_staged_settlements")
    spark.sql(
        """
        MERGE INTO IDENTIFIER(:target_table) AS tgt
        USING vw_staged_settlements AS src
           ON tgt.transaction_id = src.transaction_id
          AND tgt.settlement_date = src.settlement_date
        WHEN MATCHED AND src.settled_at_utc >= tgt.settled_at_utc THEN
            UPDATE SET
                tgt.merchant_id       = src.merchant_id,
                tgt.currency_code     = src.currency_code,
                tgt.gross_amount      = src.gross_amount,
                tgt.fee_amount        = src.fee_amount,
                tgt.net_amount        = src.net_amount,
                tgt.fee_line_items    = src.fee_line_items,
                tgt.settlement_status = src.settlement_status,
                tgt.settled_at_utc    = src.settled_at_utc,
                tgt._ingest_batch_id  = src._ingest_batch_id,
                tgt._updated_at_utc   = src._updated_at_utc
        WHEN NOT MATCHED THEN
            INSERT *
        """,
        args={"target_table": target_table},
    )
```

And in **Spark SQL** (for analytics views and Gold fee-breakdown expansion), engineers use `QUALIFY`, `LATERAL VIEW OUTER EXPLODE`, and SQL Higher-Order Functions (`TRANSFORM` / `FILTER`) instead of subqueries or Python loops:

```sql
-- Spark SQL: Expand nested fee_line_items + deduplicate latest settlement state in one pass
WITH latest_settlements AS (
    SELECT
        transaction_id,
        merchant_id,
        settlement_date,
        currency_code,
        gross_amount,
        net_amount,
        TRANSFORM(
            FILTER(fee_line_items, f -> f.amount > CAST(0 AS DECIMAL(18,4))),
            f -> STRUCT(UPPER(f.fee_type) AS fee_type, f.rate_bps, f.amount)
        ) AS normalized_fees
    FROM finscale_prod.silver.payment_settlements
    WHERE settlement_date >= DATE_SUB(CURRENT_DATE(), 7)
    QUALIFY ROW_NUMBER() OVER (
        PARTITION BY transaction_id
        ORDER BY settled_at_utc DESC
    ) = 1
)
SELECT
    s.transaction_id,
    s.merchant_id,
    s.settlement_date,
    fee.fee_type,
    fee.rate_bps,
    fee.amount AS fee_line_amount_dec
FROM latest_settlements AS s
LATERAL VIEW OUTER EXPLODE(s.normalized_fees) AS fee;
```

### Lakeflow Declarative Pipelines (DLT) vs. Databricks Workflows (`Spark` + `Python` Tasks)

FinScale deliberately splits orchestration models by workload shape rather than forcing everything into one tool:

| Dimension | **Lakeflow Declarative Pipelines (DLT)** | **Databricks Workflows (`python_wheel_task` + `sql_task`)** |
| :--- | :--- | :--- |
| **Best Use Case at FinScale** | Continuous / triggered **Bronze → Silver** streaming CDC (`APPLY CHANGES INTO` / Auto Loader) with declarative lineage and built-in `EXPECT` metrics | Multi-step **Silver → Gold** batch DAGs triggered by ADF (`idempotency_token`), Write-Audit-Publish, custom Python APIs, and Fabric sync triggers |
| **Control & Expressiveness** | Managed DAG inference (`dlt.table`, `CREATE STREAMING TABLE`); less control over custom multi-stage loops or complex Python side effects | Full control over task retries, dynamic `for_each` parameters, conditional `if_else`, and custom `spark.sql()` / Python wheels |
| **FinOps Footprint** | Adds DLT orchestration surcharge per DBU; shines when automating incremental checkpointing & auto-maintenance | Zero DLT surcharge on standard **Job Compute + Photon**; lowest cost for predictable `15-min` or `T+1` batch runs |

### Bad vs. Good Engineering Patterns (PySpark & Delta Anti-Patterns)

Every PR touching `src/finscale_lakehouse/` is screened against these production **Bad** vs. **Good** patterns:

#### 1. Row-at-a-Time Python `@udf` + `.collect()` on Driver + `repartition(1)`

```python
# BAD: Breaks Catalyst optimization, triggers JVM<->Python pickle overhead, OOMs Driver, creates 1 giant file
from pyspark.sql.functions import udf
from pyspark.sql.types import StringType

@udf(returnType=StringType())
def bad_classify_fee_tier(gross: float, fee: float) -> str:
    # Slow row-by-row Python serialization; loses Photon vectorization & predicate pushdown
    ratio = (fee / gross) if gross else 0.0
    return "HIGH" if ratio > 0.03 else "STANDARD"

bad_df = bronze_df.withColumn("fee_tier", bad_classify_fee_tier("gross_amount", "fee_amount"))
# DANGER: Pulling millions of rows into Driver JVM/Python RAM crashes Driver with OOM
all_merchants = [row.merchant_id for row in bad_df.select("merchant_id").distinct().collect()]
# DANGER: Forces all data across the network onto ONE executor core and writes a single bottleneck file
bad_df.repartition(1).write.mode("overwrite").parquet("abfss://gold@stfinscalepayprod01.dfs.core.windows.net/bad_out/")
```

#### 2. Native Catalyst / Photon Expressions + Vectorized Pandas/Arrow UDF + `maxRecordsPerFile` / Liquid Clustering

```python
# GOOD: 100% Catalyst + Photon native SQL expressions; Arrow vectorized UDF only when Python libs are required
import pandas as pd
from pyspark.sql import functions as F
from pyspark.sql.functions import pandas_udf
from pyspark.sql.types import StringType

# Native Catalyst expression (Preferred: zero Python process, full Photon vectorization)
good_df = bronze_df.withColumn(
    "fee_tier",
    F.when(
        (F.col("gross_amount") > F.lit(0))
        & ((F.col("fee_amount") / F.col("gross_amount")) > F.lit(0.03)),
        F.lit("HIGH"),
    ).otherwise(F.lit("STANDARD")),
)

# When specialized Python math/ML is genuinely needed: use Arrow-backed pandas_udf (batch columnar vectorization)
@pandas_udf(StringType())
def good_vectorized_risk_bucket(amounts: pd.Series) -> pd.Series:
    return pd.cut(
        amounts.astype("float64"),
        bins=[-1.0, 100.0, 10000.0, float("inf")],
        labels=["MICRO", "STANDARD", "INSTITUTIONAL"],
    ).astype(str)

# Distributed bounded inspection instead of unbounded .collect(), plus bounded file sizing (no repartition(1))
sample_merchants = [row.merchant_id for row in good_df.select("merchant_id").distinct().limit(1000).collect()]

(
    good_df.write.format("delta")
    .mode("append")
    .option("maxRecordsPerFile", 1_000_000)
    .saveAsTable("finscale_prod.gold.merchant_fee_tiers")
)
```

---

## Stage 3 — Testing & Quality Verification

FinScale enforces a **four-layer verification pyramid** before any code reaches `UAT` or `PROD`—so bugs fail in `30 seconds` on a developer laptop or CI runner instead of burning DBU clusters at `03:00 UTC`.

### 1. Local PySpark Unit Testing (`pytest` + `SparkSession` + `chispa`)

```python
# tests/conftest.py
from collections.abc import Generator
import pytest
from delta import configure_spark_with_delta_pip
from pyspark.sql import SparkSession


@pytest.fixture(scope="session")
def spark() -> Generator[SparkSession, None, None]:
    builder = (
        SparkSession.builder.appName("finscale-unit-tests")
        .master("local[2]")
        .config("spark.sql.shuffle.partitions", "2")
        .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
        .config(
            "spark.sql.catalog.spark_catalog",
            "org.apache.spark.sql.delta.catalog.DeltaCatalog",
        )
        .config("spark.ui.enabled", "false")
    )
    session = configure_spark_with_delta_pip(builder).getOrCreate()
    yield session
    session.stop()
```

```python
# tests/test_silver_settlements.py
from datetime import datetime, timezone
from decimal import Decimal
from chispa.dataframe_comparer import assert_df_equality
from pyspark.sql import SparkSession
from pyspark.sql.types import (
    ArrayType,
    DecimalType,
    IntegerType,
    StringType,
    StructField,
    StructType,
    TimestampType,
)

from finscale_lakehouse.transforms.silver_settlements import transform_bronze_to_silver


def test_deduplicates_and_computes_exact_decimal_net_amount(spark: SparkSession) -> None:
    fee_schema = ArrayType(
        StructType(
            [
                StructField("fee_type", StringType(), False),
                StructField("rate_bps", IntegerType(), False),
                StructField("amount", DecimalType(18, 4), False),
            ]
        )
    )
    schema = StructType(
        [
            StructField("transaction_id", StringType(), False),
            StructField("merchant_id", StringType(), True),
            StructField("currency_code", StringType(), False),
            StructField("gross_amount", DecimalType(18, 4), False),
            StructField("fee_line_items", fee_schema, False),
            StructField("settlement_status", StringType(), False),
            StructField("settled_at_utc", TimestampType(), False),
            StructField("_ingest_batch_id", StringType(), False),
            StructField("_ingested_at_utc", TimestampType(), False),
        ]
    )

    t1 = datetime(2026, 12, 9, 4, 0, 0, tzinfo=timezone.utc)
    t2 = datetime(2026, 12, 9, 4, 5, 0, tzinfo=timezone.utc)
    rows = [
        # Older duplicate event for tx_100
        ("tx_100", "m_01", "GBP", Decimal("100.0000"), [("MDR", 150, Decimal("1.5000"))], "PENDING", t1, "b1", t1),
        # Newer authoritative event for tx_100 (includes waived 0.0000 fee line that must be filtered)
        ("tx_100", "m_01", "GBP", Decimal("100.0000"), [("MDR", 150, Decimal("1.5000")), ("FX", 0, Decimal("0.0000"))], "SETTLED", t2, "b2", t2),
    ]
    bronze_df = spark.createDataFrame(rows, schema=schema)

    actual = transform_bronze_to_silver(
        bronze_df,
        window_start_utc="2026-12-09T00:00:00Z",
        window_end_utc="2026-12-09T06:00:00Z",
    ).select("transaction_id", "merchant_id", "gross_amount", "fee_amount", "net_amount", "settlement_status")

    expected = spark.createDataFrame(
        [("tx_100", "m_01", Decimal("100.0000"), Decimal("1.5000"), Decimal("98.5000"), "SETTLED")],
        schema=actual.schema,
    )
    assert_df_equality(actual, expected, ignore_nullable=True)
```

### 2. Static Type, Lint & Bundle Validation Gates

Every Pull Request executes fast static checks before spinning up any cloud compute:

```bash
ruff check src/ tests/
mypy --strict src/
pytest -q tests/
uv build --wheel
WHEEL_FILE=$(ls dist/*.whl | head -n 1)
databricks bundle validate -t prod --var="wheel_path=${WHEEL_FILE}"
```

### 3. Data Quality Expectations & Write-Audit-Publish (WAP) Quarantine

For streaming Bronze/Silver tables (DLT) and batch Gold publishing, FinScale enforces strict contracts using **DLT Expectations** and **Write-Audit-Publish (WAP)**:

* **DLT Expectations (`EXPECT ... ON VIOLATION`):**
  * `CONSTRAINT valid_tx_id EXPECT (transaction_id IS NOT NULL) ON VIOLATION DROP ROW` — drops malformed poison-pill rows into event logs while keeping the stream alive.
  * `CONSTRAINT valid_currency EXPECT (currency_code IN ('GBP', 'EUR', 'USD')) ON VIOLATION FAIL UPDATE` — halts the pipeline immediately on severe upstream contract violations instead of silently corrupting regulatory totals.
* **Batch WAP Pattern (Silver → Gold):**
  1. **Write** transformed rows into a staging table or un-merged Delta branch/version (`finscale_prod.silver._stage_settlements`).
  2. **Audit** row counts, `SUM(net_amount)` conservation (`gross - fee == net`), and null-key thresholds; divert invalid records into `finscale_prod.silver.settlement_quarantine` with `_dq_failure_reason` and alert Ops if quarantine rate exceeds `0.1%`.
  3. **Publish** atomically to `finscale_prod.gold.*` via `MERGE INTO` / `REPLACE WHERE` only after all audit assertions pass.

```python
# src/finscale_lakehouse/quality/expectations.py
from pyspark.sql import DataFrame
from pyspark.sql import functions as F


def split_valid_and_quarantine(df: DataFrame) -> tuple[DataFrame, DataFrame]:
    """Write-Audit-Publish split: isolate arithmetic or contract violations before Gold publish."""
    dq_error = (
        F.when(F.col("gross_amount") < F.lit(0), F.lit("NEGATIVE_GROSS_AMOUNT"))
        .when(
            (F.col("gross_amount") - F.col("fee_amount")) != F.col("net_amount"),
            F.lit("LEDGER_CONSERVATION_MISMATCH"),
        )
        .when(F.col("currency_code").isNull(), F.lit("MISSING_CURRENCY"))
        .otherwise(F.lit(None))
    )

    annotated = df.withColumn("_dq_failure_reason", dq_error)
    valid_df = annotated.filter(F.col("_dq_failure_reason").isNull()).drop("_dq_failure_reason")
    quarantine_df = annotated.filter(F.col("_dq_failure_reason").isNotNull())
    return valid_df, quarantine_df
```

---

## Stage 4 — CI/CD & Production Deployment

### Databricks Asset Bundles (`databricks.yml`) with Build-Once Wheel Promotion

FinScale eliminates manual workspace imports and click-ops job edits. **`databricks.yml`** defines `dev`, `uat`, and `prod` targets, pins `run_as` to a dedicated Entra ID Service Principal in `UAT`/`PROD` (never a personal developer account), and deploys the exact `.whl` artifact built once in CI.

```yaml
# databricks.yml
bundle:
  name: finscale-payments-lakehouse

variables:
  catalog_name:
    description: "Target Unity Catalog name (finscale_dev | finscale_uat | finscale_prod)"
  wheel_path:
    description: "Immutable CI-built wheel artifact path passed via --var during validate/deploy"

include:
  - resources/*.yml

targets:
  dev:
    mode: development
    default: true
    workspace:
      host: https://adb-finscale-pay-dev-uks.azuredatabricks.net
    variables:
      catalog_name: finscale_dev

  uat:
    mode: production
    workspace:
      host: https://adb-finscale-pay-uat-uks.azuredatabricks.net
      root_path: /Workspace/Shared/.bundle/${bundle.name}/${bundle.target}
    run_as:
      service_principal_name: "sp-ado-wif-finscale-uat"
    variables:
      catalog_name: finscale_uat

  prod:
    mode: production
    workspace:
      host: https://adb-finscale-pay-prod-uks.azuredatabricks.net
      root_path: /Workspace/Shared/.bundle/${bundle.name}/${bundle.target}
    run_as:
      service_principal_name: "sp-ado-wif-finscale-prod"
    variables:
      catalog_name: finscale_prod
    permissions:
      - service_principal_name: "mi-finscale-adf-prod"
        level: CAN_MANAGE_RUN
      - group_name: "grp-finscale-data-engineers"
        level: CAN_VIEW
```

```yaml
# resources/settlement_etl_job.yml
resources:
  jobs:
    finscale_silver_gold_settlement:
      name: "[${bundle.target}] finscale-silver-gold-settlement"
      max_concurrent_runs: 1
      timeout_seconds: 3600
      job_clusters:
        - job_cluster_key: photon_etl_cluster
          new_cluster:
            spark_version: 15.4.x-scala2.12
            runtime_engine: PHOTON
            data_security_mode: USER_ISOLATION
            node_type_id: Standard_E8ds_v5
            autoscale:
              min_workers: 4
              max_workers: 16
            azure_attributes:
              first_on_demand: 1
              availability: SPOT_WITH_FALLBACK_AZURE
            spark_conf:
              spark.sql.adaptive.enabled: "true"
              spark.sql.adaptive.skewJoin.enabled: "true"
      tasks:
        - task_key: silver_settlements_merge
          job_cluster_key: photon_etl_cluster
          python_wheel_task:
            package_name: finscale_lakehouse
            entry_point: finscale-silver
            parameters:
              - "--catalog"
              - "${var.catalog_name}"
          libraries:
            - whl: ${var.wheel_path}
        - task_key: gold_merchant_summary
          depends_on:
            - task_key: silver_settlements_merge
          job_cluster_key: photon_etl_cluster
          python_wheel_task:
            package_name: finscale_lakehouse
            entry_point: finscale-gold
            parameters:
              - "--catalog"
              - "${var.catalog_name}"
          libraries:
            - whl: ${var.wheel_path}
```

### Azure DevOps YAML Pipeline (OIDC WIF & Build-Once Promotion)

Azure DevOps builds the `.whl` **once** during the CI stage, stages it alongside `databricks.yml` and `resources/` into a Pipeline Artifact (`finscale-dabs-bundle`), validates the DABs bundle against that exact wheel path, and authenticates to `UAT` and `PROD` workspaces exclusively via **OIDC Workload Identity Federation** (exchanging a short-lived Azure DevOps JWT for an Entra ID Databricks resource token `2ff814a6-3304-4ab8-85cb-cd0e6f879c1d`—zero PAT tokens or client secrets). Because `databricks.yml` omits any `artifacts:` build hook and `deployment:` jobs skip `checkout: self` by default, `Deploy_PROD` only installs the Databricks CLI and promotes the immutable `finscale-dabs-bundle` downloaded from CI—zero wheel rebuilds or repo drift occur in CD:

```yaml
# .azuredevops/pipelines/databricks-dabs-cd.yml
trigger:
  branches:
    include: [main]
  paths:
    include: [src/**, resources/**, databricks.yml, pyproject.toml]

stages:
  - stage: CI_Build_And_Test
    jobs:
      - job: BuildWheelAndValidate
        pool:
          vmImage: ubuntu-latest
        steps:
          - script: |
              set -euo pipefail
              pip install uv
              curl -fsSL https://raw.githubusercontent.com/databricks/setup-cli/main/install.sh | sh
              uv sync --extra dev
              uv run ruff check src/ tests/
              uv run mypy --strict src/
              uv run pytest -q tests/
              uv build --wheel --out-dir "$(Build.ArtifactStagingDirectory)/wheel"
              WHEEL_FILE=$(ls "$(Build.ArtifactStagingDirectory)"/wheel/*.whl | head -n 1)
              mkdir -p "$(Build.ArtifactStagingDirectory)/dabs"
              cp databricks.yml "$(Build.ArtifactStagingDirectory)/dabs/"
              cp -r resources "$(Build.ArtifactStagingDirectory)/dabs/resources"
              (cd "$(Build.ArtifactStagingDirectory)/dabs" && databricks bundle validate -t prod --var="wheel_path=${WHEEL_FILE}")
            displayName: "Lint, Typecheck, Pytest, Build Wheel & Validate DABs"
          - publish: $(Build.ArtifactStagingDirectory)
            artifact: finscale-dabs-bundle

  - stage: Deploy_PROD
    dependsOn: CI_Build_And_Test
    condition: and(succeeded(), eq(variables['Build.SourceBranch'], 'refs/heads/main'))
    jobs:
      - deployment: DeployDatabricksProd
        environment: finscale-prod-cab-approved
        pool:
          vmImage: ubuntu-latest
        strategy:
          runOnce:
            deploy:
              steps:
                - download: current
                  artifact: finscale-dabs-bundle
                - script: |
                    set -euo pipefail
                    curl -fsSL https://raw.githubusercontent.com/databricks/setup-cli/main/install.sh | sh
                  displayName: "Install Databricks CLI (v0.200+ Bundle Support)"
                - task: AzureCLI@2
                  displayName: "Deploy DABs to PROD via OIDC WIF"
                  inputs:
                    azureSubscription: sc-ado-wif-finscale-prod
                    scriptType: bash
                    scriptLocation: inlineScript
                    inlineScript: |
                      set -euo pipefail
                      BUNDLE="$(Pipeline.Workspace)/finscale-dabs-bundle"
                      WHEEL_FILE=$(ls "${BUNDLE}"/wheel/*.whl | head -n 1)
                      export DATABRICKS_TOKEN=$(az account get-access-token \
                        --resource 2ff814a6-3304-4ab8-85cb-cd0e6f879c1d \
                        --query accessToken -o tsv)
                      (cd "${BUNDLE}/dabs" && databricks bundle deploy -t prod --var="wheel_path=${WHEEL_FILE}")
```

### Schema Evolution Guardrails & Safe Rollback

* **Controlled Schema Evolution:** Bronze uses `addNewColumns` + `_rescued_data` so upstream JSON additions never fail ingestion. Silver/Gold prohibit blind `mergeSchema=true` on breaking changes; additive nullable columns are introduced explicitly via versioned `ALTER TABLE ... ADD COLUMNS` migration tasks, while column renames/type changes follow Expand-and-Contract so downstream Fabric OneLake shortcuts never break mid-day.
* **Fast Rollback (`Code` + `Data`):**
  1. **Code Rollback:** Redeploy the previous immutable Git tag / CI build artifact (`databricks bundle deploy -t prod --var="wheel_path=finscale_lakehouse-1.4.1-py3-none-any.whl"`).
  2. **Data Rollback (Delta Time Travel):** Because Delta retains immutable Parquet snapshots for `168 hours`, a bad Silver/Gold deployment is reversed deterministically in seconds:
     ```sql
     DESCRIBE HISTORY finscale_prod.silver.payment_settlements LIMIT 10;
     RESTORE TABLE finscale_prod.silver.payment_settlements TO VERSION AS OF 418;
     ```

---

## Stage 5 — Security & Governance Hardening

### Unity Catalog RBAC, Row Filters & Column Masking

PCI/GDPR attributes (`cardholder_pan_hash`, `iban`, `settlement_region`) are protected inside **Unity Catalog** itself so governance follows the data regardless of whether a user queries via Databricks SQL, PySpark notebooks, or downstream BI tools:

```sql
-- 1. Least-privilege catalog & schema RBAC (Zero broad workspace admin grants)
GRANT USE CATALOG ON CATALOG finscale_prod TO `grp-finscale-risk-analysts`;
GRANT USE SCHEMA  ON SCHEMA finscale_prod.gold TO `grp-finscale-risk-analysts`;
GRANT SELECT      ON TABLE finscale_prod.gold.daily_merchant_settlement TO `grp-finscale-risk-analysts`;

-- 2. Dynamic Column Masking for IBAN / PII columns
CREATE OR REPLACE FUNCTION finscale_prod.silver.mask_iban(iban_val STRING)
RETURNS STRING
RETURN CASE
    WHEN IS_ACCOUNT_GROUP_MEMBER('grp-finscale-treasury-pii') THEN iban_val
    ELSE CONCAT('****', RIGHT(iban_val, 4))
END;

ALTER TABLE finscale_prod.silver.merchant_bank_accounts
ALTER COLUMN iban SET MASK finscale_prod.silver.mask_iban;

-- 3. Row-Level Security (RLS) restricting regional analysts to their assigned corridor
CREATE OR REPLACE FUNCTION finscale_prod.gold.filter_settlement_region(region STRING)
RETURNS BOOLEAN
RETURN IS_ACCOUNT_GROUP_MEMBER('grp-finscale-global-audit')
    OR (region = 'UK' AND IS_ACCOUNT_GROUP_MEMBER('grp-finscale-uk-ops'))
    OR (region = 'EU' AND IS_ACCOUNT_GROUP_MEMBER('grp-finscale-eu-ops'));

ALTER TABLE finscale_prod.gold.daily_merchant_settlement
SET ROW FILTER finscale_prod.gold.filter_settlement_region ON (settlement_region);
```

### Network Isolation, CMK & Secret Scopes

* **Private Link & VNet Injection:** `adb-finscale-pay-prod-uks` deploys into a dedicated customer-managed VNet (`host` + `container` subnets) with **No Public IP (`enableNoPublicIp = true`)** and dual **Private Endpoints**—Front-End Private Link (corporate VPN/ExpressRoute → workspace UI/API) and Back-End Private Link (data-plane compute → Databricks control plane relay).
* **Customer-Managed Keys (CMK):** Azure Key Vault (`kv-finscale-pay-prod-uks`) provides HSM-backed RSA keys encrypting both **Managed Services** (notebooks, secrets, job metadata) and **Workspace/DBFS + ADLS Gen2 storage**.
* **Secret Scopes:** Any legacy third-party gateway API token is stored in Key Vault and surfaced via an Azure Key Vault-backed Secret Scope (`dbutils.secrets.get(scope="kv-finscale-prod", key="gateway-webhook-hmac")`), automatically redacting `[REDACTED]` in stdout/driver logs.

### Hardening Python & Spark Pipelines Against Supply-Chain & Injection Threats

1. **Ban `pickle` / `dill` Deserialization of Untrusted Artifacts:** FinScale prohibits loading `.pkl` model files or arbitrary `pickle.loads()` payloads from external landing zones (which enables Remote Code Execution via `__reduce__`). ML scoring models use **ONNX** or **MLflow Unity Catalog Models** with signed artifacts.
2. **Prevent Dependency Confusion:** `pip` and `uv` installs on cluster init / CI runners point exclusively to FinScale's private Azure Artifacts feed (`--index-url`) with `--require-hashes` / `uv.lock` verification—never falling back to public PyPI when a package name matches internal `finscale_*` namespaces.
3. **Eliminate Spark SQL Injection:** Dynamic SQL string interpolation (`f"WHERE merchant_id = '{user_input}'"`) is banned by `ruff` rule `S608` and PR review. All dynamic queries use **Spark SQL Parameterized Queries** (`spark.sql(..., args={...})`) or DataFrame Column APIs:

```python
# GOOD: Parameterized Spark SQL prevents SQL injection completely (DBR 14.3+ / Spark 3.5+)
merchant_df = spark.sql(
    """
    SELECT transaction_id, settlement_date, net_amount
    FROM finscale_prod.silver.payment_settlements
    WHERE merchant_id = :merchant_id
      AND settlement_date >= :min_date
    """,
    args={"merchant_id": merchant_id_param, "min_date": min_date_param},
)
```

---

## Stage 6 — Performance, Scale & FinOps Tuning

### Catalyst Optimizer, `df.explain("formatted")` & AQE Architecture

Before tuning cluster sizes, FinScale engineers inspect the **Physical Plan** via `df.explain("formatted")` (and the Spark UI `SQL / DataFrame` tab) to verify three invariants: **Partition/Z-Cube Pruning** (`PartitionFilters` / `PushedFilters`), **Photon Native Execution** (`PhotonGroupingAgg`, `PhotonShuffledHashJoin` instead of falling back to JVM `ColumnarToRow`), and **Zero Unintended Broadcasts or Cartesian Products**.

```mermaid
flowchart TD
    Q["PySpark / Spark SQL Query"] --> CAT["Catalyst Logical to Physical Plan"]
    CAT -->|"Static Stats Estimate"| INIT["Initial Plan (e.g. SortMergeJoin, 200 Shuffle Partitions)"]
    INIT --> STAGE1["Execute Upstream Map Stage & Collect Runtime Byte Stats"]
    STAGE1 --> AQE{"AQE Runtime Re-Optimization"}
    AQE -->|"Post-shuffle bytes under 10 MB / 100 MB"| BHJ["Convert SortMergeJoin to BroadcastHashJoin"]
    AQE -->|"Skewed partition over 5x median & 256 MB"| SKEW["Split Skewed Partition into Sub-Tasks (Skew Join)"]
    AQE -->|"Many tiny partitions after filter"| COAL["Coalesce Shuffle Partitions (e.g. 200 down to 14)"]
    BHJ --> PHOTON["Photon C++ Vectorized Execution Engine"]
    SKEW --> PHOTON
    COAL --> PHOTON
```

### Join Decision Hierarchy (`BroadcastHashJoin` vs. `ShuffleHashJoin` vs. `SortMergeJoin`)

| Join Strategy | Trigger Condition | Memory & Network Cost | FinScale Usage Rule |
| :--- | :--- | :--- | :--- |
| **`BroadcastHashJoin` (`BHJ`)** | Small side `<= spark.sql.autoBroadcastJoinThreshold` (`10 MB` default; `64 MB` tuned) | **Zero shuffle** on large table; Driver collects & broadcasts hash map to all executors | Ideal for `dim_merchant` (`< 64 MB`) or `dim_currency`. **Never** force `broadcast()` without a runtime size assertion. |
| **`ShuffleHashJoin` (`SHJ`)** | One side fits in executor partition memory (`< 3x` smaller than probe side) and `prefersSortMergeJoin=false` (Photon prefers `SHJ`) | Shuffles both tables by join key; builds in-memory hash table per partition (no expensive sort) | Fast under **Photon** for medium-to-large joins when memory is healthy; watch for OOM if partition skew exists. |
| **`SortMergeJoin` (`SMJ`)** | Default for two large tables (`TB`-scale fact-to-fact joins) | Shuffles + sorts both sides by join key; can spill gracefully to local NVMe disk | Safest scalable choice for `payment_settlements` joined to `chargeback_events`; pair with **AQE Skew Join**. |

### Maintenance Cadence: `OPTIMIZE`, `VACUUM` & GDPR `REORG`

* **Small-File Prevention & Compaction:** Even with `autoOptimize.optimizeWrite = true`, streaming micro-batches accumulate suboptimal files. A nightly maintenance job executes:
  ```sql
  OPTIMIZE finscale_prod.silver.payment_settlements;
  ```
  targeting **`128 MB–512 MB`** files (optimal for both Photon scans and Fabric Direct Lake framing).
* **Snapshot Retention (`VACUUM`):** Default `RETAIN 168 HOURS` (`7 days`) protects active long-running queries and preserves a 7-day `RESTORE TABLE` window:
  ```sql
  VACUUM finscale_prod.silver.payment_settlements RETAIN 168 HOURS;
  ```
  FinScale **never** disables `spark.databricks.delta.retentionDurationCheck.enabled` in `PROD` (`VACUUM RETAIN 0 HOURS` corrupts concurrent readers).
* **GDPR Right-to-Erasure + Deletion Vectors (`REORG`):** Deleting a single customer row with Deletion Vectors enabled only marks a bitmap tombstone—the raw Parquet bytes still sit on ADLS Gen2 until rewritten! Compliance runs:
  ```sql
  DELETE FROM finscale_prod.silver.payment_settlements WHERE cardholder_pan_hash = :pan_hash;
  REORG TABLE finscale_prod.silver.payment_settlements APPLY (PURGE);
  VACUUM finscale_prod.silver.payment_settlements RETAIN 168 HOURS;
  ```

### FinOps Cost Governance (Saving ~40–60% on Monthly DBU Spend)

1. **Job Compute vs. All-Purpose Compute:** Moving scheduled ETL off shared All-Purpose clusters onto **Ephemeral Job Compute** immediately drops the Databricks DBU list rate from **~\$0.55/DBU** to **~\$0.15–\$0.22/DBU** (including Photon), saving **~48%** on core compute while eliminating cluster contention.
2. **Spot Workers + Photon Speedups:** Photon's C++ SIMD engine reduces wall-clock runtime on heavy aggregations and `MERGE INTO` by `2x–3.5x`, so even at Photon's higher per-DBU multiplier, **total DBU-hours drop by 35–45%**.
3. **Aggressive Auto-Termination & Budgets:** `15-minute` interactive auto-stop, `10-minute` SQL Warehouse auto-stop, and Azure Cost Management budget alerts at `75%` and `100%` of the **\$18,000/month** `PROD` Lakehouse envelope.

---

## Stage 7 — Production SEV-1 War Story (Incident & Recovery)

### Incident Timeline: `02:18 UTC` Silver-to-Gold Settlement Enrichment `Exit Code 137` Storm

* **Context:** Following a weekend historical merchant onboarding backfill, the nightly `finscale-silver-gold-settlement` Workflow (`02:00 UTC` run feeding the `05:30 UTC` T+1 regulatory close) crashed after 38 minutes of retries.
* **Alert (`02:38 UTC`):** PagerDuty fired **`SEV-1: Databricks Job finscale-silver-gold-settlement FAILED (JobRun 984122)`** with Task `gold_merchant_summary` aborting after 4 task retries (`ExecutorLostFailure: Container killed by YARN/cgroup for exceeding memory limits — Exit Code 137 / SIGKILL`) followed by a **Driver `OutOfMemoryError: GC overhead limit exceeded`**.

```mermaid
sequenceDiagram
    autonumber
    participant Job as Nightly Gold Workflow (02:00 UTC)
    participant Drv as Spark Driver (Standard_E8ds_v5, 64 GB)
    participant Exec as Executor 04 (Spot E8ds_v5)
    participant UI as Spark UI & Driver Logs
    participant OnCall as Staff Data Engineer

    Job->>Drv: Execute gold_merchant_summary with explicit broadcast(dim_merchant)
    Note over Drv: Weekend backfill bloated dim_merchant from 45 MB to 6.2 GB
    Drv->>Drv: Collect 6.2 GB dim_merchant into Driver JVM heap triggering GC OOM pauses
    Job->>Exec: Shuffle 180M settlement rows joined on merchant_id
    Note over Exec: 78 percent of rows carry NULL or UNKNOWN merchant_id hashing to Task 114
    Exec->>Exec: Task 114 spills 42 GB memory-to-disk and breaches cgroup RSS limit
    Exec-->Drv: Abort with ExecutorLostFailure (Exit Code 137 SIGKILL)
    OnCall->>UI: Inspect Spark UI Stages, Executors, and SQL Plan tabs
    UI-->OnCall: Expose 6.2 GB explicit broadcast and 179/200 tasks finishing in 4s vs Task 114 OOM
    OnCall->>Job: Remove broadcast hint, split NULL/UNKNOWN keys, enable AQE skewJoin, scale E16ds_v5
    Job-->OnCall: Batch finishes in 11m 20s and meets 05:30 UTC regulatory close
```

### Triage Sequence (Exact Checks Executed in Spark UI & Logs)

1. **Driver Log & `SQL / DataFrame` Tab Inspection (`02:41 UTC`):** Opening the failed job's Driver `stderr` / `log4j` immediately revealed `WARN BroadcastExchangeExec: Collecting 6.2 GB to driver` alongside `java.lang.OutOfMemoryError` during a `broadcast(dim_merchant)` node. An engineer had hardcoded `F.broadcast(dim_merchant)` six months earlier when the merchant dimension was `45 MB`—ignoring that weekend's historical backfill had added `18M` inactive/sub-merchant records, pushing it to **`6.2 GB`**.
2. **Spark UI `Stages` & `Executors` Tab (`02:44 UTC`):** Even after temporarily bumping Driver memory in a test rerun, Stage 4 (`SortMergeJoin` / `ShuffleExchange`) showed **199 of 200 tasks finishing in `4 seconds` (`~180 MB` each)**, while **Task 114 sat stuck at `199/200`** with **`14.8 GB` Shuffle Read**, **`42 GB` Disk Spill**, and repeated **`ExecutorLostFailure (Exit Code 137)`**.
3. **Key Skew Proof (`02:47 UTC`):** A 10-second Serverless SQL query on the Silver slice confirmed the root cause:
   ```sql
   SELECT COALESCE(merchant_id, 'NULL_VAL') AS m_id, COUNT(*) AS row_cnt
   FROM finscale_prod.silver.payment_settlements
   WHERE settlement_date >= DATE_SUB(CURRENT_DATE(), 3)
   GROUP BY 1
   ORDER BY 2 DESC
   LIMIT 5;
   ```
   A new gateway webhook integration had emitted **`78%` of intraday authorization/reversal rows with `merchant_id = 'UNKNOWN'`** (mapped from `NULL` in Stage 2). Hashing `'UNKNOWN'` sent `140M+` rows into a **single partition** on Executor 04, exhausting off-heap + Python/JVM cgroup RSS memory until the Linux kernel OOM-killer sent **`SIGKILL` (`Exit Code 137`)**.

### Immediate Mitigation (`02:50 UTC` – `03:19 UTC`)

1. **Removed Forced `broadcast()` & Restored Safe Threshold:** Removed `F.broadcast(dim_merchant)` from `gold_merchant_summary.py`, filtered `dim_merchant` to `is_active = true` (`~38 MB`), and let Catalyst/AQE decide dynamically with `spark.sql.autoBroadcastJoinThreshold = 64m`.
2. **Isolated & Salted the Skewed `'UNKNOWN'` Key + Enabled AQE Skew Split:** Split `'UNKNOWN'` / `NULL` settlement rows out of the `merchant_id` join (enriching valid merchants via `BHJ`/`SMJ` and assigning a static default merchant profile to `'UNKNOWN'` rows via `UNION ALL`—zero shuffle hotspot), while enabling `spark.sql.adaptive.skewJoin.enabled = true`.
3. **Hotfix Rollout & Recovery (`03:08 UTC` – `03:19 UTC`):** Merged the emergency PR through expedited CI (`pytest` + `databricks bundle validate`), deployed via DABs, and re-triggered `finscale-silver-gold-settlement` with memory-optimized `Standard_E16ds_v5` workers. The run completed in **`11 minutes 20 seconds`**, clearing the **`05:30 UTC`** regulatory close with **over 2 hours to spare**.

### Permanent Fix & Institutionalized Guardrails

* **Pre-Join Cardinality & Skew Circuit Breaker:** Added a lightweight pre-join check in `finscale_lakehouse` that asserts `dim_merchant` active size `< 256 MB` before any broadcast path and routes `merchant_id = 'UNKNOWN'` rows through an unjoined default enrichment branch (plus an Ops alert if `'UNKNOWN'` exceeds `2%` of daily volume).
* **Cluster Policy & Static Lint Guard:** Added a `ruff`/CI check flagging bare `F.broadcast(...)` calls without an explicit cardinality cap, locked `spark.sql.adaptive.skewJoin.enabled = true` and `spark.sql.adaptive.skewJoin.skewedPartitionThresholdInBytes = 256m` in the workspace Cluster Policy, and configured a Databricks DBU/retry budget alert on any task hitting `Exit Code 137`.

---

## Stage 8 — Best Practices Checklist & Tough Interview Follow-Up Traps

### Production Readiness Checklist

* [ ] **Provisioning & Governance:** Unity Catalog 3-level namespace (`finscale_{env}.{bronze,silver,gold}`), Access Connector Managed Identities (`ac-finscale-uc-{env}`), zero DBFS mounts; Cluster Policies locking `DBR 15.4 LTS+`, `Photon`, `USER_ISOLATION`, `first_on_demand: 1`, Spot workers, and `15 min` auto-stop.
* [ ] **Spark / PySpark / Delta Code:** Native Catalyst expressions & SQL HOFs (`TRANSFORM`/`FILTER`/`QUALIFY`) over Python `@udf`; `DECIMAL(18,4)` currency precision; Auto Loader (`cloudFiles`) + `_rescued_data`; Delta 3.2+ **Liquid Clustering (`CLUSTER BY`)**, **Deletion Vectors**, and **CDF**; zero unbounded `.collect()` or `repartition(1)`.
* [ ] **Testing & DABs CI/CD:** `pytest` + local `SparkSession` + `chispa`; `ruff` + `mypy --strict`; `databricks bundle validate`; WAP quarantine table + DLT `EXPECT` contracts; build-once `.whl` promoted via OIDC WIF (`run_as` Service Principal) and `RESTORE TABLE` rollback readiness.
* [ ] **Security & FinOps:** UC Column Masking + Row Filters; Private Link + CMK + AKV Secret Scopes; parameterized `spark.sql(..., args=...)`; zero untrusted `pickle`; Job Compute over All-Purpose (`~48%` DBU savings); scheduled `OPTIMIZE` + `VACUUM RETAIN 168 HOURS` + `REORG ... APPLY (PURGE)` for GDPR.

### Tough Interview Follow-Up Traps

1. **How do Catalyst, Photon, and AQE actually fit together—and why doesn't enabling Photon fix a Python `@udf`?**
   * *Trap:* Treating Catalyst, Photon, and AQE as three competing optimizers or thinking Photon automatically accelerates any PySpark code.
   * *Answer:* **Catalyst** is the compile-time logical/physical query planner (rule-based predicate pushdown, column pruning, join reordering). **AQE (Adaptive Query Execution)** is a *runtime* re-optimizer that pauses between shuffle stages to coalesce tiny partitions, split skewed partitions, or flip `SortMergeJoin` → `BroadcastHashJoin` using real shuffle byte metrics. **Photon** is the vectorized **C++ SIMD execution engine** that replaces JVM codegen for native SQL/DataFrame operators. A row-at-a-time Python `@udf` forces Photon to serialize Arrow/JVM rows out to an external Python worker process per row—completely bypassing Photon vectorization (`ColumnarToRow` fallback in `explain()`).

2. **Why do Spark executors crash with `ExecutorLostFailure (Exit Code 137)` even when the worker node still has 200 GB of free local NVMe disk?**
   * *Trap:* Assuming Spark spills cleanly to disk forever until disk fills up, so `Exit Code 137` must mean the VM ran out of disk space.
   * *Answer:* **`Exit Code 137` (`128 + 9`, `SIGKILL`) is the Linux kernel / container cgroup OOM-killer**, not a disk-full error! While Spark's execution memory pool can spill *some* shuffle/sort buffers to disk, **off-heap memory** (Netty shuffle buffers, Photon native C++ buffers, broadcast hash tables, or Python worker RSS in UDFs) and non-spillable JVM objects cannot spill cleanly. When `JVM Heap + Off-Heap + Python RSS` exceeds the container's physical RAM cgroup limit, the OS immediately kills the executor with `SIGKILL` (`137`) even with plenty of free disk.

3. **When does Liquid Clustering (`CLUSTER BY`) beat Hive Partitioning + `Z-ORDER`, and is there any case where you still partition by date?**
   * *Trap:* Saying "always replace partitioning with Liquid Clustering everywhere" or "always partition by `(year, month, day)`."
   * *Answer:* Hive partitioning creates physical directories (`date=.../region=...`), causing catastrophic **small-file sprawl** when cardinality is high or data is skewed, and locking you into one rigid layout forever. **Liquid Clustering (`CLUSTER BY`)** decouples data layout from physical folder paths, clusters incrementally during `OPTIMIZE`, handles high-cardinality keys (`merchant_id`), and lets you change clustering keys (`ALTER TABLE ... CLUSTER BY`) without rewriting history. However, for multi-hundred-TB tables requiring **physical lifecycle retention (`DROP PARTITION` / storage-tiering)** or compatibility with legacy external Hive readers that don't support Delta protocol v3/v7, coarse time partitioning (e.g., monthly) or materialized views may still be warranted.

4. **What is the hidden GDPR / downstream-reader trap with Delta Deletion Vectors (`enableDeletionVectors = true`)?**
   * *Trap:* Assuming `DELETE FROM` + `VACUUM` immediately erases PII rows from ADLS Gen2 Parquet files and works with every downstream reader.
   * *Answer:* With Deletion Vectors enabled, `DELETE` or `MERGE` only writes a small roaring-bitmap tombstone (`.bin`)—the actual PII values remain physically inside the original `.parquet` file on ADLS Gen2! To truly scrub PII for GDPR, you must run **`REORG TABLE ... APPLY (PURGE)`** to physically rewrite affected Parquet files without deleted rows, *followed by* **`VACUUM`**. Additionally, Deletion Vectors bump `minReaderVersion = 3` (`deletionVectors` table feature), so older Spark/Synapse/Fabric readers that lack DV support will fail to read the table unless upgraded or materialized without DVs.

5. **Why does `df.collect()` or `df.toPandas()` crash the Spark Driver even on a tiny 500 MB table, and how do you inspect large results safely?**
   * *Trap:* Checking `df.count()` or Parquet file size on disk (`500 MB`) and assuming `toPandas()` only needs `500 MB` of Driver RAM.
   * *Answer:* Parquet on disk is **columnar, dictionary-encoded, and Snappy/Zstd compressed** (`5x–10x` smaller than in-memory objects). Collecting `500 MB` of compressed Parquet into Java/Python objects in Driver RAM easily explodes to **`4–8 GB` of deserialized heap/Pandas frames**, triggering Driver OOM (`GC overhead limit exceeded`) and killing the SparkContext. Always aggregate/filter in Spark first, use `.limit(N)` for samples, or stream via Spark Connect / Arrow instead of pulling full tables to the Driver.

6. **How does Spark Connect change the traditional Driver/Client architecture, and why does it matter for Python microservices and IDE workflows?**
   * *Trap:* Thinking Spark Connect is just a faster REST wrapper around `livy` or `databricks-sql-connector`.
   * *Answer:* Classic PySpark tightly coupled the user's Python client process directly inside the **Driver JVM** via `Py4J`—meaning an unstable local library or memory spike in client Python could crash the cluster Driver, and upgrading client Python required matching the cluster's exact Spark JVM version. **Spark Connect** decouples client from Driver using a lightweight **gRPC + unresolved Logical Plan (Protobuf)** protocol: your IDE, FastAPI service, or `pytest` harness builds lazy DataFrame plans locally and ships compact Protobuf plans over gRPC to the remote Databricks Driver for Catalyst optimization and execution—enabling thin clients, multi-language SDKs, and clean dependency isolation.

7. **What is the difference between `repartition(N)` and `coalesce(N)`—and why can `coalesce(1)` silently slow down the *entire upstream stage*?**
   * *Trap:* Claiming "`coalesce()` is always faster than `repartition()` because it avoids a shuffle, so always use `coalesce(1)` before writing."
   * *Answer:* `repartition(N)` performs a full hash/round-robin **network shuffle**, distributing data evenly across `N` partitions. `coalesce(N)` avoids a shuffle by merging partitions locally on executors—**which destroys upstream parallelism**! Because Spark pipelines narrow transformations backwards from the sink, `df.filter(...).map(...).coalesce(1)` forces the entire upstream pipeline stage to execute on **1 single task/core** instead of 64 cores, creating a severe bottleneck and often OOMing that executor. Use `coalesce()` only to slightly reduce partition count *after* heavy computation, or use `maxRecordsPerFile` / `OPTIMIZE` to fix output file sizes without collapsing parallelism.

8. **When is a Pandas/Arrow UDF (`@pandas_udf`) acceptable vs. a standard Python `@udf` vs. Spark SQL Higher-Order Functions (`TRANSFORM`/`FILTER`)?**
   * *Trap:* Treating `@pandas_udf` as equivalent to native Spark SQL, or wrapping simple `ARRAY`/`MAP` transforms in Python UDFs.
   * *Answer:* **Rank 1 (Fastest): Built-in Spark SQL / PySpark Catalyst expressions & HOFs (`TRANSFORM`, `FILTER`, `AGGREGATE`)**—they compile directly to JVM/Photon C++ SIMD code with zero serialization and full Catalyst predicate/null pushdown. **Rank 2: Arrow-backed `@pandas_udf`**—acceptable only when you genuinely need vectorized Python libraries (`scipy`, `scikit-learn`, `numpy` statistical scoring) because Apache Arrow transfers columnar batches in memory (`~10x–50x` faster than row-by-row pickle `@udf`), though Catalyst still treats it as a black box. **Rank 3 (Banned): Row-at-a-time Python `@udf`**—serializes every single row across the JVM-Python socket boundary and kills throughput at scale.

---

> **Next Chapter:** [`04_devops_yaml_cicd_story.md`](04_devops_yaml_cicd_story.md) *(Azure DevOps YAML OIDC WIF & DevSecOps scanner pipeline)* · **Previous Chapter:** [`02_ssms_tsql_production_story.md`](02_ssms_tsql_production_story.md) · **Spine:** [`00_platform_spine_and_architecture.md`](00_platform_spine_and_architecture.md)
