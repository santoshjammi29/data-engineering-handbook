# Chapter 06 — Microsoft Fabric (OneLake, Shortcuts, Direct Lake & CU Governance) Production Lifecycle Story

> **Canonical Spine:** [`00_platform_spine_and_architecture.md`](00_platform_spine_and_architecture.md) · **Parent Index:** [`README.md`](README.md)  
> **Architecture Visuals:** [Microsoft Fabric OneLake Architecture](../assets/whiteboards/fabric_onelake_architecture.webp) · [Fabric OneLake & Direct Lake Architecture](../assets/whiteboards/fabric_onelake_direct_lake_architecture.webp) · [Power BI Direct Lake & VertiPaq](../assets/whiteboards/powerbi_direct_lake_vertipaq.webp)  
> **FinScale Scope:** Unified SaaS Analytics & Serving Plane (`finscale-fabric-dev` / `uat` / `prod`) bridging **38 TB** of Azure Databricks Unity Catalog Gold Delta tables on `stfinscalepay{env}01` into **OneLake** via zero-copy **Shortcuts** (`abfss://`), serving **5,000+ Finance, Treasury, and Risk users** on an isolated **`F64` PROD BI capacity** (`cap-finscale-bi-prod`) via `FinScale_Treasury_Risk` (**Direct Lake**), deployed zero-secret via **`fabric-cicd`** (`AzureCliCredential`) in Azure DevOps OIDC YAML.

---

## Interview Story Framing (60-Second & 3-Minute Walkthroughs)

### 60-Second Executive Pitch

> "At FinScale, we adopted **Microsoft Fabric** strictly as our governed unified storage and BI serving plane—bridging **38 TB** of Azure Databricks Unity Catalog Gold Delta tables into **OneLake** without duplicating a single byte of Parquet. Rather than copying 10+ TB across platforms with Dataflows, we mounted ADLS Gen2 Gold containers via **OneLake Shortcuts** authenticated through **Trusted Workspace Access (Workspace Identity)** behind Azure Private Link. We isolated heavy Spark workloads onto pauseable `F8`/`F16` and dedicated Spark capacities while dedicating an **`F64`** capacity exclusively to `PROD` BI and **Direct Lake** (`FinScale_Treasury_Risk`), keeping P95 executive queries under **1.5 seconds**. All Lakehouses, Warehouses, Shortcuts, Notebooks, and Semantic Models promote from `DEV` to `UAT` to `PROD` using the **`fabric-cicd`** Python SDK (`FabricWorkspace` + `publish_all_items`) over Azure DevOps OIDC. After a `SEV-1` incident where an unthrottled Spark `OPTIMIZE` job spiked background Capacity Unit debt to **320%** and `12,000` tiny Parquet files plus a SQL view forced silent **DirectQuery fallback**, we enforced capacity isolation, `V-Order` compaction, materialized Delta Gold tables, and `DirectLakeBehavior = DirectLakeOnly`."

### 3-Minute Principal Architecture Walkthrough

1. **Capacity Topology, Domains & Zero-Copy OneLake Provisioning:** At the tenant level, we partition FinScale into **`Finance`** and **`Risk`** Fabric Domains with delegated governance, separate `DEV` (`F8` auto-paused nights/weekends), `UAT` (`F16` parity gate), and `PROD` (**`F64` reserved** for BI/Direct Lake, isolated from Spark/ETL capacity). Workspaces (`finscale-fabric-dev`, `finscale-fabric-uat`, `finscale-fabric-prod`) use **OneLake Shortcuts** pointing directly to Databricks Unity Catalog Gold Delta tables on firewall-locked `stfinscalepay{env}01` via **Trusted Workspace Access** (`Workspace Identity`) and Workspace Private Link.
2. **Engine Selection & V-Order Discipline:** We never duplicate Gold data into Fabric with Dataflow Gen2. Heavy PySpark medallion ETL stays in Azure Databricks ([`03_databricks_spark_python_story.md`](03_databricks_spark_python_story.md)), while **Fabric Lakehouse** serves Delta Shortcuts + lightweight Spark/SQL Analytics Endpoint exploration, **Fabric Warehouse** handles multi-table T-SQL `COPY INTO` / ACID `MERGE` finance adjustments, **Eventhouse (KQL)** captures real-time webhook telemetry, and **V-Order** + Liquid Clustering ensure Parquet row groups (`1M+` rows) stream directly into VertiPaq RAM.
3. **Shift-Left Testing & Zero-Secret `fabric-cicd` Promotion:** Every `DEV` workspace syncs with Azure Repos Git. Pull Requests run local `pytest` unit tests (mocking `notebookutils`), `SqlPackage` + `pyodbc` Warehouse T-SQL assertions, and automated **Direct Lake guardrail checks** (verifying zero T-SQL views bound to semantic models, Parquet file counts, and row-group sizing). Merges to `main` trigger Azure DevOps OIDC YAML ([`04_devops_yaml_cicd_story.md`](04_devops_yaml_cicd_story.md)) running **`fabric-cicd`** with `parameter.yml` token replacement, explicitly calling the **SQL Analytics Endpoint `refreshMetadata` API** to avoid sync-lag false failures before `UAT` parity checks and `PROD` CAB approval.
4. **Zero-Trust Security, CU FinOps & `SEV-1` Hardening:** We distinguish **Workspace Roles** (`Viewer` only in `PROD`), **OneLake Data Access Roles** (folder/table RBAC), and **Warehouse/SQL Endpoint RLS + CLS + DDM**—carefully using **Fixed Identity** on Direct Lake semantic models with Semantic Model RLS so per-user **Entra ID SSO** never triggers silent DirectQuery fallback. Understanding **CU Smoothing** (`5-min` interactive vs `24-hr` background carryforward) and **Bursting/Throttling** thresholds prevents runaway Spark jobs from starving 5,000+ Power BI users.

### End-to-End FinScale Microsoft Fabric Topology

```mermaid
flowchart LR
    subgraph ADLS["Azure Databricks & ADLS Gen2 (Private Link)"]
        GLD["Databricks Gold Delta (stfinscalepayprod01 + V-Order)"]
        UC["Unity Catalog (finscale_prod.gold)"]
    end

    subgraph FAB_GOV["Fabric Tenant, Domains & Capacity Isolation"]
        DOM["Domains: Finance & Risk"]
        CAP_SPK["Spark / Dev Capacities (F8 DEV / F16 UAT / Isolated ETL)"]
        CAP_BI["PROD BI Capacity (F64 Reserved - Direct Lake Only)"]
    end

    subgraph FAB_WS["finscale-fabric-prod Workspace"]
        LH["Fabric Lakehouse (OneLake Shortcuts abfss)"]
        WH["Fabric Warehouse (Multi-Table ACID T-SQL)"]
        SQLEP["SQL Analytics Endpoint (Read-Only T-SQL)"]
        SM["Direct Lake Model (FinScale_Treasury_Risk)"]
    end

    subgraph CD["Azure DevOps CI/CD (OIDC)"]
        GIT["Azure Repos Git (.tmdl / .py / .sql / parameter.yml)"]
        FCICD["fabric-cicd SDK (AzureCliCredential + refreshMetadata)"]
    end

    UC -.->|"Governs Schema & Lineage"| GLD
    GLD -->|"Zero-Copy Shortcut (Trusted Workspace Access)"| LH
    LH -->|"Metadata Auto-Sync"| SQLEP
    WH -->|"Cross-DB T-SQL Views & Adjustments"| SM
    LH -->|"Direct Lake Column Framing (V-Order)"| SM
    CAP_SPK -.->|"Runs Dev & Heavy Spark"| LH
    CAP_BI -.->|"Dedicated CU Pool (No Spark Contention)"| SM
    DOM -.->|"Sensitivity Labels & Policies"| FAB_WS
    GIT -->|"PR Tests + Build-Once Artifact"| FCICD
    FCICD -->|"Parametrized Deploy DEV to UAT to PROD"| FAB_WS
```

---

## Stage 1 — Provisioning & Configuration

### Capacity Sizing, Surge Isolation & Fabric Domains

The single biggest architectural mistake teams make in Microsoft Fabric is placing **Spark ETL**, **Dataflow Gen2**, and **`PROD` Power BI Direct Lake** on the **same capacity** without isolation. At FinScale, capacities are split by **environment** and **workload criticality**:

| Capacity Name | SKU | Environment / Workload | Auto-Pause / Reservation | Governance & Surge Boundary |
| :--- | :--- | :--- | :--- | :--- |
| `cap-finscale-dev-uks` | **`F8`** | `DEV` sandboxes, Spark prototyping, Git feature workspaces | Auto-paused `19:00–08:00 UTC` & weekends via Azure Automation / Logic App | Hard CU budget cap; developers cannot attach `PROD` datasets |
| `cap-finscale-uat-uks` | **`F16`** | `UAT` integration, `fabric-cicd` deploy smoke tests, CU burn profiling | On-demand / scheduled during CI/CD & daytime testing | Runs Capacity Metrics App load tests before `PROD` sign-off |
| `cap-finscale-spark-prod` | **`F32`** *(or Databricks Job Clusters)* | Heavy Fabric Spark notebooks, `OPTIMIZE VORDER` maintenance, Dataflows | `1-yr` RI or Azure Databricks Photon preferred for large jobs | Physically isolates background Spark `24-hr` smoothing debt away from BI |
| `cap-finscale-bi-prod` | **`F64`** | **`PROD` Power BI Direct Lake**, `FinScale_Treasury_Risk`, Warehouse serving | `1-yr` Reserved Instance (`F64` unlocks free Viewer consumption for 5,000+ users) | Zero ad-hoc Spark notebooks permitted; CU alerts at **`75%`** & **`85%`** |

* **Fabric Domains (`Finance`, `Risk`):** FinScale configures two Fabric Domains at the tenant portal, delegating Domain Admin rights to Staff Data Platform Engineers (`sg-finscale-platform-admins`). Domains enforce default Purview Sensitivity Labels, isolate endorsement permissions (`Certified` vs `Promoted`), and allow departmental FinOps chargeback via the **Microsoft Fabric Capacity Metrics App**.
* **Workspace Topology (`finscale-fabric-{env}`):** Workspaces (`finscale-fabric-dev`, `finscale-fabric-uat`, `finscale-fabric-prod`) are strictly separated from Capacity Admins so engineers cannot reassign workspaces onto `cap-finscale-bi-prod` to bypass `DEV` throttling.

### Zero-Copy OneLake Shortcuts & Trusted Workspace Access

FinScale's Gold Delta tables live in Azure Databricks Unity Catalog (`finscale_prod.gold`) backed by firewall-locked ADLS Gen2 (`stfinscalepayprod01` with `publicNetworkAccess: Disabled`). Instead of opening storage firewalls to all Azure IPs or using static SAS keys:

1. **Workspace Identity (`Trusted Workspace Access`):** We provision a system-assigned **Workspace Identity** inside `finscale-fabric-{env}` (`Tenant Settings` -> `Workspace Identity`), granting it `Storage Blob Data Reader` (and `Contributor` only where Fabric writes managed tables) on the `gold` container of `stfinscalepay{env}01`.
2. **Storage Resource Instance Rule:** On `stfinscalepayprod01`, Bicep registers a `resourceAccessRules` entry allowing **Trusted Workspace Access** specifically from `finscale-fabric-prod`'s resource ID—so Fabric accesses firewall-protected ADLS Gen2 over the Microsoft backbone without exposing public endpoints.
3. **OneLake Shortcuts (`abfss://`):** Inside `lh_finscale_gold` (`Tables/`), shortcuts mount `abfss://gold@stfinscalepayprod01.dfs.core.windows.net/delta/fact_merchant_settlement` directly. OneLake stores only a lightweight metadata pointer; `0` bytes are copied.

### Spark Runtime, Starter Pools vs. Custom Environments

* **Starter Pools (`5–10 sec` startup):** Enabled on `DEV` and `UAT` for interactive notebook iteration (`1.3` Runtime = Spark `3.5`, Delta `3.2`), eliminating the 3-minute cluster cold-start penalty.
* **Fabric Environments (`env_finscale_spark_prod`):** Production Fabric Spark items bind to a versioned **Environment** artifact pinning `.whl` internal utilities (`finscale_dq-1.4.2-py3-none-any.whl`), exact `conda`/`pip` libraries, and immutable Spark properties:
  * `spark.sql.parquet.vorder.enabled = true`
  * `spark.microsoft.delta.optimizeWrite.enabled = true`
  * `spark.microsoft.delta.optimizeWrite.binSize = 268435456` (`256 MB` target bin)
* **Git Integration:** `finscale-fabric-dev` connects directly to Azure Repos (`main` / feature branches). Developers use Fabric's **"Branch out to new workspace"** pattern (`ws-dev-jdoe-feature-123`) so concurrent Lakehouse, Notebook, and Semantic Model edits never collide in a shared `DEV` workspace.

---

## Stage 2 — Development & Core Engineering Patterns

### Choosing the Right Fabric Engine (FinScale Decision Matrix)

Fabric offers multiple compute engines sharing OneLake. Choosing the wrong engine for a workload creates massive CU waste or breaks Direct Lake:

| Workload Requirement | Chosen Fabric Engine | Storage & Protocol | Why FinScale Uses (or Prohibits) It |
| :--- | :--- | :--- | :--- |
| **38 TB Medallion Bronze → Silver → Gold ETL** | **Azure Databricks** *(external)* + **Fabric Lakehouse Shortcuts** | Delta Lake `3.2+` on ADLS Gen2 (`abfss://`) | Heavy Spark pipelines remain in Databricks DABs (`Photon` + Unity Catalog); Fabric reads Gold zero-copy via OneLake Shortcuts |
| **Lightweight Fabric Spark Enrichment & Maintenance** | **Fabric Lakehouse** (`Notebook` + `SQL Analytics Endpoint`) | Managed Delta + `V-Order` + read-only T-SQL Endpoint | Ideal for Python/PySpark post-processing, `OPTIMIZE VORDER`, and ad-hoc SQL exploration; SQL Endpoint is **read-only** |
| **Multi-Table ACID T-SQL Finance Adjustments & Marts** | **Fabric Warehouse** | Full ACID multi-table T-SQL over OneLake Delta Parquet | Supports `CREATE TABLE`, `COPY INTO`, `MERGE`, cross-database 3-part queries (`wh_finance.dbo.x JOIN lh_gold.dbo.y`), and T-SQL stored procedures |
| **Enterprise Orchestration & Metadata Ingestion** | **Fabric Data Pipelines** *(or ADF)* | Control-flow activities, `Copy`, `Notebook`, `Stored Procedure` | Used for lightweight Fabric-native refresh/orchestration; heavy hybrid on-prem `SHIR` ingestion stays in ADF ([`01_adf_production_story.md`](01_adf_production_story.md)) |
| **Low-Code Self-Service CSV/Excel Wrangling** | **Dataflow Gen2** *(strictly scoped)* | Power Query M mashup engine -> Lakehouse/Warehouse | **Prohibited for > 1M rows or Databricks Gold copies** (burns huge Background CU for row-by-row M transformations) |
| **Real-Time Gateway Webhook & API Telemetry** | **Eventhouse (KQL Database)** | Streaming time-series & JSON logs + OneLake Availability | Sub-second KQL queries over 50k events/sec payment gateway logs without bloating Delta small files |

### `V-Order`, Liquid Clustering & Compaction Discipline

When Databricks writes Gold Delta tables that Fabric Direct Lake reads, standard Parquet compression leaves VertiPaq transcoding work on the table. FinScale enforces **two complementary physical layouts**:

1. **Liquid Clustering (`CLUSTER BY (settlement_date, merchant_id)`)** in Databricks/Spark for file skipping and multi-dimensional pruning without rigid `PARTITION BY` skew.
2. **`V-Order` Parquet Encoding** (`OPTIMIZE ... VORDER` or `spark.sql.parquet.vorder.enabled = true`): Applies specialized **row-group sorting, run-length encoding (RLE) alignment, and dictionary optimization** at write time. V-Order typically improves VertiPaq compression by **10%–50%** and accelerates Direct Lake cold column page-ins by **`2x–5x`** while remaining **100% open-source Parquet compliant** for Databricks and DuckDB readers.

### **Bad** vs. **Good**: Copying 10 TB via Dataflow Gen2 vs. Zero-Copy OneLake Shortcuts + Materialized Direct Lake

A common anti-pattern when teams onboard to Fabric is rebuilding an ingestion copy layer inside Fabric just to populate a Lakehouse before Power BI reads it.

```python
# BAD PATTERN: Duplicating 10 TB from Databricks ADLS into Fabric via Dataflow Gen2 / Copy Pipeline,
# and pointing Power BI Direct Lake at a SQL Analytics Endpoint T-SQL View.
# Consequences:
# 1. Doubles ADLS + OneLake storage (10 TB x 2) and burns 480+ CU-hours daily copying bytes.
# 2. Binding Direct Lake to a T-SQL View (vw_treasury_gold) silently forces DirectQuery fallback!
# 3. Micro-batch writes without OPTIMIZE VORDER leave 12,000+ small files, hitting Direct Lake file limits.

bad_pipeline_anti_pattern = {
    "source": "abfss://gold@stfinscalepayprod01.dfs.core.windows.net/fact_settlement",
    "ingestion": "DataflowGen2_Copy_10TB_Daily_Overwrite",  # BAD: massive CU burn + data duplication
    "semantic_binding": "SQL_Analytics_Endpoint_View(dbo.vw_treasury_gold)",  # BAD: forces DirectQuery
}
```

```python
# GOOD PATTERN: Zero-copy OneLake Shortcut + V-Order Compaction + Direct Lake over Physical Delta Table.
# 1. Mount Databricks Gold Delta container via OneLake Shortcut (0 bytes copied, Trusted Workspace Access).
# 2. Compact to 128 MB-512 MB V-Ordered Parquet files (1M+ rows per row group) on Spark/Databricks.
# 3. Bind Direct Lake directly to the physical Lakehouse Delta table (never a T-SQL view).

from pyspark.sql import SparkSession

def prepare_direct_lake_gold_table(spark: SparkSession, table_fqn: str) -> None:
    """Ensure Gold Delta table is V-Order compacted and ready for zero-copy Direct Lake framing."""
    # Enable Microsoft Fabric V-Order & auto-compaction bin sizing on Spark session
    spark.conf.set("spark.sql.parquet.vorder.enabled", "true")
    spark.conf.set("spark.microsoft.delta.optimizeWrite.enabled", "true")
    spark.conf.set("spark.microsoft.delta.optimizeWrite.binSize", "268435456")

    # Compact fragmented micro-batch files into 256 MB V-Ordered Parquet files
    spark.sql(f"OPTIMIZE {table_fqn} VORDER")

    # Enforce ZSTD + Deletion Vector compatibility; retain 7 days history for safe time travel
    spark.sql(f"VACUUM {table_fqn} RETAIN 168 HOURS")
```

For ad-hoc multi-table SQL joins (e.g., combining `lh_finscale_gold` shortcuts with manual Treasury FX adjustments in `wh_finscale_finance`), engineers write **Fabric Warehouse T-SQL** (`CREATE TABLE dbo.fact_treasury_adjusted AS SELECT ...` or `MERGE`) rather than exposing views to Direct Lake:

```sql
-- Fabric Warehouse (wh_finscale_finance): Materialize cross-database Gold adjustments into a physical table
-- Cross-database 3-part query joins OneLake Shortcut Lakehouse (lh_finscale_gold) with Warehouse adjustments
MERGE INTO dbo.fact_treasury_adjusted AS tgt
USING (
    SELECT
        s.settlement_id,
        s.settlement_date_key,
        s.merchant_key,
        s.gross_amount_minor,
        COALESCE(a.fx_spread_bps_adj, 0) AS fx_spread_bps_adj,
        CAST(s.net_amount_minor + COALESCE(a.fee_rebate_minor, 0) AS BIGINT) AS adjusted_net_minor
    FROM lh_finscale_gold.dbo.fact_merchant_settlement AS s
    LEFT JOIN dbo.manual_treasury_adjustments AS a
        ON s.settlement_id = a.settlement_id
       AND a.approval_status = 'APPROVED'
    WHERE s.settlement_date_key >= CONVERT(INT, FORMAT(DATEADD(DAY, -7, SYSUTCDATETIME()), 'yyyyMMdd'))
) AS src
ON tgt.settlement_id = src.settlement_id
WHEN MATCHED AND tgt.adjusted_net_minor <> src.adjusted_net_minor THEN
    UPDATE SET
        tgt.fx_spread_bps_adj = src.fx_spread_bps_adj,
        tgt.adjusted_net_minor = src.adjusted_net_minor
WHEN NOT MATCHED THEN
    INSERT (settlement_id, settlement_date_key, merchant_key, gross_amount_minor, fx_spread_bps_adj, adjusted_net_minor)
    VALUES (src.settlement_id, src.settlement_date_key, src.merchant_key, src.gross_amount_minor, src.fx_spread_bps_adj, src.adjusted_net_minor);
```

---

## Stage 3 — Testing & Quality Verification

FinScale treats Fabric workspaces like software build targets—no notebook, Warehouse stored procedure, or Direct Lake semantic model reaches `PROD` without passing automated shift-left gates:

1. **Fabric Notebook Unit Testing (`pytest` + Local Spark + Mocked `notebookutils`):**  
   Pure transformation functions live in versioned Python modules (`src/finscale_fabric/transforms.py`) imported by Fabric Notebooks rather than buried inline in notebook cells. In CI, `pytest` runs with a local `SparkSession` and a lightweight `notebookutils` stub (`mssparkutils.fs`, `mssparkutils.credentials`) so business logic runs in 12 seconds without provisioning a Fabric Spark pool.
2. **Fabric Warehouse T-SQL Validation (`SqlPackage` + `pyodbc`):**  
   Warehouse SQL scripts compile in CI using `SqlPackage /Action:Build` (catching broken 3-part references, missing columns, or syntax errors before merge). On `UAT` deployment, `pytest` connects to the `UAT` Warehouse TDS endpoint (`*.datawarehouse.fabric.microsoft.com`) via `pyodbc` + Entra ID OIDC token (`SQL_COPT_SS_ACCESS_TOKEN`) to assert ledger double-entry balances (`SUM(debit) - SUM(credit) == 0`).
3. **Automated Direct Lake Guardrail Verification (`Delta Log` + `Parquet Footer` Gate):**  
   Before promoting any Gold table or semantic model to `PROD`, a Python validation script replays `_delta_log/*.json` `add`/`remove` actions to isolate active Parquet files, inspects their Parquet footers, and verifies `FinScale_Treasury_Risk` stays safely within **`F64` Direct Lake SKU limits** (**`5,000` Parquet files**, **`5,000` row groups per table**, **`1,500M` (`1.5B`) rows per table**, **`25 GB` max model memory**, and **zero SQL views** in `EntityPartition` bindings)—while optionally checking the tighter **`UAT` `F16` safety budget (`1,000` files / `1,000` row groups)** during pre-prod parity:

```python
# tests/test_direct_lake_guardrails.py — CI/UAT gate preventing silent DirectQuery fallback
import json
from pathlib import Path
import pyarrow.parquet as pq

F64_MAX_PARQUET_FILES = 5_000
F64_MAX_ROW_GROUPS = 5_000
F64_MAX_ROWS_PER_TABLE = 1_500_000_000  # 1.5B rows per table on F64-F256
UAT_F16_PARITY_MAX_FILES = 1_000        # Stricter F2-F32 file ceiling enforced as UAT safety budget
UAT_F16_PARITY_MAX_ROW_GROUPS = 1_000   # Stricter F2-F32 row-group ceiling enforced as UAT safety budget
MIN_AVG_ROWS_PER_GROUP = 500_000        # Optimal V-Order / VertiPaq sweet spot is 1M+; fail below 500k


def inspect_delta_table_health(delta_table_dir: Path) -> dict[str, int | float]:
    """Replay _delta_log JSON commits to identify active Parquet files and inspect footers."""
    log_dir = delta_table_dir / "_delta_log"
    active_files: set[str] = set()

    for commit_file in sorted(log_dir.glob("*.json")):
        for line in commit_file.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            action = json.loads(line)
            if "add" in action:
                active_files.add(action["add"]["path"])
            elif "remove" in action:
                active_files.discard(action["remove"]["path"])

    total_row_groups = 0
    total_rows = 0
    for rel_path in sorted(active_files):
        meta = pq.read_metadata(delta_table_dir / rel_path)
        total_row_groups += meta.num_row_groups
        total_rows += meta.num_rows

    avg_rows = total_rows / total_row_groups if total_row_groups else 0.0
    return {
        "file_count": len(active_files),
        "row_group_count": total_row_groups,
        "total_rows": total_rows,
        "avg_rows_per_group": avg_rows,
    }


def test_delta_table_direct_lake_guardrails(delta_table_dir: Path, enforce_uat_f16: bool = True) -> None:
    """Fail if active Delta Parquet files or row groups breach Direct Lake SKU ceilings."""
    health = inspect_delta_table_health(delta_table_dir)
    max_files = UAT_F16_PARITY_MAX_FILES if enforce_uat_f16 else F64_MAX_PARQUET_FILES
    max_row_groups = UAT_F16_PARITY_MAX_ROW_GROUPS if enforce_uat_f16 else F64_MAX_ROW_GROUPS
    assert health["file_count"] <= max_files, (
        f"Active Parquet files ({health['file_count']}) exceed Direct Lake ceiling ({max_files}). Run OPTIMIZE VORDER."
    )
    assert health["row_group_count"] <= max_row_groups, (
        f"Row groups ({health['row_group_count']}) exceed Direct Lake ceiling ({max_row_groups})."
    )
    assert health["total_rows"] <= F64_MAX_ROWS_PER_TABLE, (
        f"Row count ({health['total_rows']}) exceeds F64 limit ({F64_MAX_ROWS_PER_TABLE})."
    )
    assert health["avg_rows_per_group"] >= MIN_AVG_ROWS_PER_GROUP, (
        f"Avg rows/row-group ({health['avg_rows_per_group']:.0f}) below {MIN_AVG_ROWS_PER_GROUP}; compact small files."
    )


def test_tmdl_direct_lake_no_sql_views_and_strict_mode(repo_root: Path) -> None:
    """Fail PR if Direct Lake tables bind to SQL Views or allow silent DirectQuery fallback."""
    model_tmdl = (repo_root / "semantic-models/FinScale_Treasury_Risk.SemanticModel/definition/model.tmdl").read_text()
    assert "directLakeBehavior: directLakeOnly" in model_tmdl or "DirectLakeOnly" in model_tmdl, (
        "PROD Direct Lake models must set DirectLakeBehavior = DirectLakeOnly to fail fast instead of falling back."
    )

    tables_dir = repo_root / "semantic-models/FinScale_Treasury_Risk.SemanticModel/definition/tables"
    for tmdl_file in tables_dir.glob("*.tmdl"):
        content = tmdl_file.read_text()
        if "mode: directLake" in content:
            assert "vw_" not in content, f"{tmdl_file.name}: Direct Lake partition must not reference a T-SQL view!"
```

4. **`UAT` Capacity Metrics App Stress Test:** Prior to major releases, QA replays 200 concurrent Power BI XMLA queries (`DAX Studio` / `pyadomd`) against `cap-finscale-uat-uks` (`F16`) and checks the **Capacity Metrics App** `CU %` chart to ensure interactive P95 latency stays `<= 2.5 s` and total CU utilization remains below `60%` of `F16` headroom.

---

## Stage 4 — CI/CD & Production Deployment

### `fabric-cicd` vs. Fabric Deployment Pipelines

While Fabric offers built-in UI **Deployment Pipelines**, FinScale standardized on **Workspace Git Integration + `fabric-cicd` Python SDK** orchestrated by **Azure DevOps YAML** ([`04_devops_yaml_cicd_story.md`](04_devops_yaml_cicd_story.md)) because:
1. Built-in Deployment Pipelines do not naturally support **Git PR-first multi-stack orchestration** (coordinating Bicep + Databricks DABs + `.dacpac` + Fabric + `.pbip` in one atomic pipeline).
2. **`fabric-cicd`** supports **`parameter.yml`** regex/key replacements for Shortcut targets (`stfinscalepaydev01` -> `stfinscalepayuat01` -> `stfinscalepayprod01`), Lakehouse/Warehouse GUIDs, and SQL Endpoint hosts cleanly from a single immutable CI artifact.

### Handling SQL Analytics Endpoint Metadata Sync Lag

A notorious Fabric CI/CD pitfall occurs right after `fabric-cicd` deploys or updates a Lakehouse shortcut or Delta table: the Lakehouse's **SQL Analytics Endpoint** syncs metadata asynchronously (sometimes taking `30–180 seconds`). Running `UAT` T-SQL smoke checks or refreshing a Direct Lake model immediately after deploy can fail with `Invalid object name 'dbo.fact_merchant_settlement'`.

To solve this deterministically, our deployment script explicitly invokes the Fabric REST API **`refreshMetadata`** endpoint on the SQL Analytics Endpoint and polls the Long Running Operation (`LRO`) until `Succeeded` before running downstream smoke tests.

```yaml
# azure-pipelines-fabric-cd.yml (Snippet from FinScale multi-stage OIDC pipeline)
parameters:
  - name: targetEnv
    type: string
    values: ['uat', 'prod']

jobs:
  - deployment: Deploy_Fabric_${{ parameters.targetEnv }}
    environment: finscale-${{ parameters.targetEnv }}  # PROD requires manual CAB / Staff approval
    strategy:
      runOnce:
        deploy:
          steps:
            - download: current
              artifact: finscale-release-bundle

            - task: AzureCLI@2
              displayName: 'Deploy Fabric Artifacts via fabric-cicd & Sync SQL Endpoint (OIDC)'
              inputs:
                azureSubscription: 'sc-ado-wif-finscale-${{ parameters.targetEnv }}'
                scriptType: bash
                scriptLocation: inlineScript
                inlineScript: |
                  set -euo pipefail
                  pip install --no-cache-dir fabric-cicd==0.1.24 azure-identity==1.19.0 requests==2.32.3
                  python3 "$(Pipeline.Workspace)/finscale-release-bundle/scripts/deploy_fabric.py" \
                    --env "${{ parameters.targetEnv }}" \
                    --workspace-id "$(FABRIC_WORKSPACE_ID)" \
                    --sql-endpoint-id "$(FABRIC_SQL_ENDPOINT_ID)" \
                    --repo-dir "$(Pipeline.Workspace)/finscale-release-bundle/fabric"
```

```python
# scripts/deploy_fabric.py — Zero-secret fabric-cicd deployment + deterministic SQL Endpoint sync
import argparse
import time
from pathlib import Path
import requests
from azure.identity import AzureCliCredential
from fabric_cicd import FabricWorkspace, publish_all_items


def sync_sql_analytics_endpoint(credential: AzureCliCredential, workspace_id: str, sql_endpoint_id: str) -> None:
    """Trigger Fabric SQL Analytics Endpoint metadata sync and poll LRO to completion."""
    token = credential.get_token("https://api.fabric.microsoft.com/.default").token
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    url = (
        f"https://api.fabric.microsoft.com/v1/workspaces/{workspace_id}"
        f"/sqlEndpoints/{sql_endpoint_id}/refreshMetadata"
    )
    resp = requests.post(url, headers=headers, json={"timeout": {"timeUnit": "Minutes", "value": 10}}, timeout=30)
    resp.raise_for_status()

    if resp.status_code == 202 and "Location" in resp.headers:
        op_url = resp.headers["Location"]
        for _ in range(30):
            poll = requests.get(op_url, headers=headers, timeout=30)
            poll.raise_for_status()
            state = poll.json().get("status")
            if state == "Succeeded":
                return
            if state in {"Failed", "Cancelled"}:
                raise RuntimeError(f"SQL Endpoint metadata sync failed: {poll.text}")
            time.sleep(5)
        raise TimeoutError("SQL Analytics Endpoint metadata sync timed out after 150s.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--env", required=True, choices=["dev", "uat", "prod"])
    parser.add_argument("--workspace-id", required=True)
    parser.add_argument("--sql-endpoint-id", required=True)
    parser.add_argument("--repo-dir", required=True, type=Path)
    args = parser.parse_args()

    # Short-lived Entra ID OIDC token provided by AzureCLI@2 (zero static client secrets)
    credential = AzureCliCredential()

    workspace = FabricWorkspace(
        workspace_id=args.workspace_id,
        environment=args.env,
        repository_directory=str(args.repo_dir),
        item_type_in_scope=["Lakehouse", "Warehouse", "Environment", "Notebook", "DataPipeline", "SemanticModel"],
        token_credential=credential,
    )
    publish_all_items(workspace)

    # Wait for SQL Analytics Endpoint to index new/updated OneLake Shortcut Delta tables
    sync_sql_analytics_endpoint(credential, args.workspace_id, args.sql_endpoint_id)


if __name__ == "__main__":
    main()
```

* **Deterministic Rollback:** Because `fabric-cicd` is declarative against the immutable build artifact (`finscale-release-bundle`), rolling back a faulty release simply re-triggers `Deploy_Fabric_prod` using the **`N-1` Git release tag / CI build ID** (completing in `< 3 minutes`), paired with `RESTORE TABLE ... TO VERSION AS OF` in Databricks if a Delta table itself was corrupted.

---

## Stage 5 — Security & Governance Hardening

### Layered Access Model: Workspace Roles vs. OneLake Data Access Roles vs. SQL Endpoint RLS/CLS/DDM

Understanding how security layers interact—and where they conflict with **Direct Lake**—is critical for passing Principal Security reviews:

| Security Layer | Scope & Enforcement Mechanism | Who Receives It at FinScale | Direct Lake Compatibility & Caveat |
| :--- | :--- | :--- | :--- |
| **Workspace Roles** (`Admin`, `Member`, `Contributor`, `Viewer`) | Workspace-wide item control (`Viewer` has read-only BI access) | **CI/CD Service Principal** holds `Member`/`Admin`; **all 5,000+ analysts hold `Viewer` or Power BI App access only** | **`Contributor`+ bypasses all RLS/OLS and SQL Endpoint permissions!** Never grant `Contributor` in `PROD` |
| **OneLake Data Access Roles** *(RBAC Preview/GA)* | Folder/table-level permissions (`Read` on `Tables/fact_settlement`) inside OneLake | Data Engineers & restricted Spark readers on `finscale-fabric-prod` | **Warning:** Enforcing user-level OneLake Data Access Roles with Direct Lake SSO triggers **DirectQuery fallback** unless served via Fixed Identity + Semantic Model RLS |
| **SQL Analytics Endpoint / Warehouse `RLS` + `CLS` + `DDM`** | T-SQL `CREATE SECURITY POLICY`, `DENY SELECT ON col`, `MASKED WITH (FUNCTION = 'partial(...)')` | Ad-hoc SQL analysts querying TDS endpoint directly | Honors `RLS`/`CLS`/`DDM` on TDS queries; **if Direct Lake uses Entra ID SSO against SQL Endpoint RLS, Direct Lake falls back to DirectQuery** |
| **Power BI Semantic Model `RLS` + `OLS`** | TMDL `role` definitions (`USERPRINCIPALNAME()` on `DimSecurityBridge`) | All 5,000+ Power BI / Excel consumers via `FinScale_Treasury_Risk` | **Preserves pure Direct Lake** (`0` DirectQuery fallback) when semantic model authenticates to OneLake via **Fixed Identity** (`Service Principal` / `Workspace Identity`) |

### Fixed Identity vs. Entra ID SSO in Direct Lake (The Critical Security/Performance Seam)

* **FinScale Standard Pattern (`Fixed Identity` + Semantic Model RLS):** The `FinScale_Treasury_Risk` semantic model binds to OneLake using the **`sp-ado-wif-finscale-prod` Service Principal / Workspace Identity** (`Fixed Identity`), while user-level filtering (`MerchantRegion`, `IBAN` OLS) is enforced inside the Power BI Semantic Model (`RegionalFinanceViewer.tmdl`). Result: **all 5,000 users stay on sub-second pure Direct Lake** while remaining strictly isolated by `USERPRINCIPALNAME()`.
* **When SSO Is Required:** Only regulatory audit datasets that legally require per-user Entra ID identity propagation down to Unity Catalog / SQL Analytics Endpoint use **Entra ID SSO**—explicitly budgeted as DirectQuery/Direct Lake fallback workloads on isolated capacity.

### Network Perimeter, Purview Sensitivity Labels & Audit Logging

1. **Workspace-Level Private Link & Trusted Workspace Access:** `finscale-fabric-prod` enforces Azure Private Link and blocks public storage access on `stfinscalepayprod01` via Trusted Workspace Access (`Workspace Identity`).
2. **Microsoft Purview Sensitivity Labels:** All items in `finscale-fabric-prod` inherit **`Confidential — FinScale Finance`**, encrypting `.xlsx`/`.pdf` exports automatically.
3. **Audit & Lineage:** A nightly ingestion job pulls the Fabric Admin **`/admin/activityevents`** REST API (`GetActivityEvents`) into `finscale_prod.governance.fabric_audit_log`, capturing every Shortcut read, XMLA query, workspace role grant, and sensitivity label change for SOC 2 / PCI-DSS audits.

---

## Stage 6 — Performance, Scale & FinOps Tuning

### Direct Lake Internals: Framing, `V-Order` & Fallback Prevention

Unlike **Import** (scheduled full/partition copy into VertiPaq RAM) or **DirectQuery** (translating every visual into SQL), **Direct Lake** reads `V-Order` Delta/Parquet columns straight from OneLake into VertiPaq memory structures **on demand ("column paging")**:

* **Framing (`Reframe`):** When Databricks commits a new Delta transaction log (`_delta_log/00042.json`), calling `Reframe` on `FinScale_Treasury_Risk` updates the semantic model's metadata pointers in **2–4 seconds** without reloading untouched historical Parquet files. Unused columns stay evicted on OneLake until queried; frequently queried columns remain resident in `F64` RAM under LRU eviction.
* **`F64` Direct Lake SKU Guardrails (Hard Ceilings):** On `F64`–`F256` capacities, Direct Lake supports up to **`5,000` Parquet files per table**, **`5,000` row groups per table**, **`1,500M` (`1.5B`) rows per table**, and **`25 GB` max model memory** (whereas smaller `F2`–`F32` SKUs such as our `UAT` `F16` capacity drop to **`1,000` files / `1,000` row groups**). Exceeding any SKU guardrail **silently falls back to DirectQuery** over the SQL Analytics Endpoint unless `DirectLakeBehavior = DirectLakeOnly` is set!

### Capacity Unit (CU) Smoothing, Bursting & Throttling Mechanics

Fabric capacities (`F64` = `64 CUs`, i.e., `64 CU-seconds` available per wall-clock second) do not hard-fail the instant a query spikes above `100%`. Instead, Fabric uses **Smoothing** and **Bursting**:

1. **Interactive Operations (`5-minute` smoothing window):** Power BI DAX queries, Direct Lake column loads, and interactive SQL Endpoint queries spread their CU consumption evenly over a short **`~5-minute` window** (`300 seconds`).
2. **Background Operations (`24-hour` smoothing window):** Spark notebooks, Dataflow Gen2 refreshes, Semantic Model reframes/refreshes, and Warehouse `COPY INTO` spread their CU consumption over **`24 hours` (`86,400 seconds`)**—allowing massive burst jobs (e.g., `4x` capacity bursting) without immediate failure, provided you pay back the **CU Carryforward Debt** within 24 hours.
3. **Throttling State Machine (Accumulated Carryforward Debt in Minutes of Future Capacity):**  
   Crucially, Microsoft Fabric throttling thresholds (`10 minutes`, `60 minutes`, `24 hours`) measure **accumulated carryforward debt in units of future SKU capacity**, *not* wall-clock minutes spent above `100%`. For example, a **`320%` CU burst** (`220%` excess above baseline) accumulates `10 minutes` of future SKU capacity debt in only **`~4.5` wall-clock minutes** (`10 / 2.20`), and reaches `60 minutes` of debt in **`~27.3` wall-clock minutes** (`60 / 2.20`).

| Accumulated Carryforward Debt Threshold | Fabric Throttling State | Production User & Pipeline Impact |
| :--- | :--- | :--- |
| **`0% – 100%` (`Normal` + `Bursting`, `0` net debt)** | Healthy / Smoothing Active | Zero throttling; short bursts borrow against upcoming idle capacity buckets |
| **`10 minutes` of future SKU capacity debt (`Interactive Delay`)** | **Stage 1: Delay** | Every interactive Power BI visual / DAX query receives an artificial **`20-second` delay** before execution |
| **`60 minutes` of future SKU capacity debt (`Interactive Rejection`)** | **Stage 2: Interactive Rejection** | New interactive Power BI visuals **fail immediately** with `Capacity exceeded` until carryforward debt burns below threshold |
| **`24 hours` of future SKU capacity debt (`Background Rejection`)** | **Stage 3: Background Rejection** | Scheduled Spark notebooks, Dataflows, and Semantic Model refreshes are **rejected at submission** until debt clears |

### FinOps Chargeback & Surge Protection

* **Capacity Isolation = Surge Protection:** Because Spark notebooks (`24-hr` background smoothing) and Power BI (`5-min` interactive) share the *same* CU carryforward bucket if hosted on the same capacity, a runaway Spark job on Monday morning can leave `24-hour` carryforward debt that triggers **Interactive Rejection** for Power BI executives all afternoon. Isolating Spark onto `cap-finscale-spark-prod` / Databricks completely immunizes `cap-finscale-bi-prod` (`F64`).
* **Monthly FinOps Discipline:** `F8` (`DEV`) auto-pauses 13 hours/day (`~54%` compute savings), `F64` (`PROD`) runs on a **`1-year` Reserved Instance (`~41%` discount vs PAYG)**, and Azure Monitor alerts fire at **`75%`** and **`85%`** Capacity Utilization before `Interactive Delay` ever engages.

---

## Stage 7 — Production SEV-1 War Story (Incident & Recovery)

### Alert & Business Impact (`09:10 UTC` Tuesday Treasury Window)

At **`09:10 UTC`** during peak Treasury liquidity reporting, FinScale's observability alerts and Finance Slack channel erupted:
* P95 latency on `FinScale_Treasury_Risk` spiked **`10x`** from **`1.4 s` to `14.5 s`**.
* By `09:28 UTC`, 5,000+ Finance and Treasury users hit blank visuals displaying:  
  `This visual has exceeded the available resources / Capacity exceeded for F64 (cap-finscale-bi-prod)`.

### Step-by-Step Triage & Diagnostic Evidence

1. **Microsoft Fabric Capacity Metrics App (`Compute` -> `Timepoint Detail`):**  
   Drilling into the `09:10 UTC` 30-second timepoint exposed **Background CU utilization at `320%`** (`220%` excess burn rate)—which had already crossed **`10 minutes` of future SKU capacity debt** (triggering **Interactive Delay (`20 s`)** in `~4.5` wall-clock minutes) and by `09:28 UTC` exceeded **`60 minutes` of future SKU capacity debt**, pushing `cap-finscale-bi-prod` straight into **Interactive Rejection (`HTTP 429` / `Capacity exceeded`)**.  
   *Culprit item:* An ad-hoc Fabric Spark Notebook (`nb_backfill_merchant_recompute`) executed inside `finscale-fabric-prod` (mistakenly attached to `F64`!) running an unbounded `OPTIMIZE` + full-history repartition since `~09:00 UTC`.
2. **DAX Studio (`Server Timings` + `SQL` Trace) & XMLA DMV Check:**  
   Even *before* the throttling kicked in, `DAX Studio` captured a **`DirectQuery` SQL statement** (`SELECT SUM(...) FROM dbo.vw_merchant_settlement_enriched`) instead of VertiPaq Storage Engine (`SE`) scans—confirming **Direct Lake had silently fallen back to DirectQuery**!
3. **OneLake Delta Log & SQL Endpoint Audit:**  
   Inspecting `FinScale_Treasury_Risk`'s `FactMerchantSettlement` partition revealed two defects:
   * A developer had switched the table binding to a **SQL Analytics Endpoint T-SQL view** (`dbo.vw_merchant_settlement_enriched`) to append a quick `FX_Region` lookup.
   * Upstream micro-batches had accumulated **`12,000` tiny Parquet files** (`~2 MB` each, `~22,000` rows/row-group) on the underlying Delta table—**`2.4x` over `F64`'s `5,000`-file Direct Lake ceiling** (and `12x` over `UAT` `F16`'s `1,000`-file limit)!

### Root Causes (2 Compounding Defects)

1. **Unisolated Background Spark Run (`320%` CU Debt):** Running an unbounded Spark `OPTIMIZE`/recompute notebook directly on the `PROD` BI `F64` capacity accumulated **`> 60 minutes` of future SKU capacity carryforward debt** in under half an hour, triggering **Interactive Rejection** across all executive Power BI dashboards.
2. **Silent Direct Lake -> DirectQuery Fallback (`10x` Latency):** Binding `FactMerchantSettlement` to a SQL view (`vw_merchant_settlement_enriched`) over **`12,000` uncompacted Parquet files** broke Direct Lake framing, routing every slicer click from 5,000 users as expensive **DirectQuery T-SQL queries** through the SQL Analytics Endpoint—further saturating `F64` interactive CUs.

### Immediate Fix, Recovery Metrics & Permanent Guardrails

```tmdl
// semantic-models/FinScale_Treasury_Risk.SemanticModel/definition/model.tmdl
// PERMANENT GUARDRAIL: Enforce DirectLakeOnly so any view or file-limit violation fails in UAT,
// rather than silently falling back to DirectQuery in PROD!
model Model
    culture: en-US
    defaultPowerBIDataSourceVersion: powerBI_V3
    directLakeBehavior: directLakeOnly
```

* **Immediate Mitigation & Fix (Restored `PROD` in 28 Minutes):**
  1. **Stopped Runaway Spark & Cleared Debt:** Cancelled `nb_backfill_merchant_recompute` in the Fabric Monitoring Hub, temporarily scaled `cap-finscale-bi-prod` from **`F64` -> `F128`** for `45 minutes` via Azure CLI (`az fabric capacity update` / portal scale) to instantly burn down the `320%` carryforward debt, then scaled back down to `F64`.
  2. **Compacted Small Files with `V-Order`:** Ran `OPTIMIZE finscale_prod.gold.fact_merchant_settlement VORDER` on Databricks / `cap-finscale-spark-prod`, reducing **`12,000` tiny Parquet files down to `45` V-Ordered files** (`~280 MB` each, **`1.4M+` rows per row group**).
  3. **Removed SQL View & Enforced `DirectLakeOnly`:** Materialized `FX_Region` directly into the physical Gold Delta table, rebound `FactMerchantSettlement` directly to the OneLake Delta table, set `directLakeBehavior: directLakeOnly` in `model.tmdl`, and redeployed via `fabric-cicd`.
* **Verified Recovery Outcome:**
  * `F64` CU utilization dropped from **`320%` (Interactive Rejection)** to **`42%` steady-state** (`0` throttled queries).
  * P95 dashboard latency fell from **`14.5 s` (DirectQuery fallback)** back to **`1.3 s` (pure Direct Lake)**.
* **Permanent Architectural Guardrails:**
  1. **Strict Capacity Boundary:** Blocked notebook creation/execution inside `finscale-fabric-prod` (`BI/Serving` workspace) and moved all Spark maintenance onto `cap-finscale-spark-prod` / Databricks Job Clusters.
  2. **Automated CI/UAT Gates:** Added `test_direct_lake_guardrails.py` (`DirectLakeOnly` assertion, zero `vw_` bindings, `<= 5,000` Parquet files for `F64` `PROD` and `<= 1,000` files for `UAT` `F16` parity) plus an automated post-compaction check in Databricks DABs.

---

## Stage 8 — Best Practices Checklist & Tough Interview Follow-Up Traps

### Pre-Production Hardening Checklist

| Domain | Production Requirement | Verification Gate |
| :--- | :--- | :--- |
| **Capacity & FinOps** | Isolate `PROD` BI/Direct Lake (`F64`) from Spark/Dev (`F8`/`F16`/`F32` or Databricks); configure `75%`/`85%` CU alerts | Azure Monitor + Capacity Metrics App |
| **OneLake & Shortcuts** | Zero-copy `abfss://` Shortcuts via Trusted Workspace Access (`Workspace Identity`); zero Dataflow Gen2 full-table copies | Bicep + OneLake Shortcut audit |
| **Direct Lake Health** | Physical Delta tables only (zero T-SQL views); `OPTIMIZE VORDER` (`1M+` rows/row group, `<= 5,000` files on `F64` / `<= 1,000` `UAT` `F16` budget); `DirectLakeOnly` set | `test_direct_lake_guardrails.py` + `VPAX` |
| **CI/CD & Sync** | Git-integrated workspaces + `fabric-cicd` (`parameter.yml` + OIDC `AzureCliCredential`); call `refreshMetadata` API post-deploy | Azure DevOps YAML + `deploy_fabric.py` |
| **Security & RLS** | `PROD` consumers strictly `Viewer`/App (never `Contributor`+); Fixed Identity + Semantic Model RLS/OLS for Direct Lake | Entra ID RBAC + TMDL review |

### 7 Tough Interview Follow-Up Traps

1. **Compare Fabric Lakehouse, Fabric Warehouse, and legacy Azure Synapse Dedicated SQL Pools — when do you choose each?**  
   *Answer:* **Fabric Lakehouse** is Spark-first and Delta-native (`PySpark`, `Spark SQL`, notebooks) with an auto-generated, **read-only SQL Analytics Endpoint**—ideal for data engineering pipelines and Direct Lake serving over OneLake Shortcuts. **Fabric Warehouse** is a full T-SQL engine storing tables in open Delta Parquet on OneLake, supporting multi-table ACID transactions (`MERGE`, `COPY INTO`, stored procedures, cross-database 3-part queries)—ideal for SQL-centric finance teams and Kimball marts. Legacy **Azure Synapse Dedicated SQL Pool** (`DW1000c`, covered in `07_azure_synapse_production_story.md`) uses proprietary `HASH`/`ROUND_ROBIN` distributions with 60-distribution skew, static concurrency slots, and non-Delta storage—replaced by Fabric/Databricks separation of compute and storage.

2. **How do OneLake Shortcuts connect to Azure Databricks Unity Catalog tables without copying bytes, and how does authentication work behind a storage firewall?**  
   *Answer:* An ADLS Gen2 **OneLake Shortcut** stores only a lightweight virtual pointer (`abfss://container@account.dfs.core.windows.net/path`) inside OneLake; Delta Parquet files remain physically in the Databricks-managed ADLS Gen2 account, giving zero storage duplication. When ADLS Gen2 disables public network access, Fabric authenticates using **Trusted Workspace Access (`Workspace Identity`)**: the Fabric workspace's Entra ID Managed Identity is registered in ADLS Gen2's `resourceAccessRules` and assigned `Storage Blob Data Reader` RBAC, traversing the Azure backbone securely without SAS tokens or storage keys.

3. **What silently triggers Direct Lake fallback to DirectQuery, and how does `DirectLakeBehavior = DirectLakeOnly` protect `PROD`?**  
   *Answer:* Direct Lake silently falls back to **DirectQuery** (routing every visual query as T-SQL through the SQL Analytics Endpoint) whenever: (a) a table binds to a **T-SQL view** instead of a physical Delta table, (b) **OneLake Data Access Roles** or **SQL Endpoint RLS/CLS** are evaluated under **Entra ID SSO**, or (c) the Delta table exceeds your SKU's Direct Lake guardrails (on **`F64`–`F256`**, `> 5,000` Parquet files, `> 5,000` row groups, `> 1.5B` rows per table, or `> 25 GB` max resident model memory; on **`F2`–`F32`** like `UAT` `F16`, `> 1,000` files/row groups). Setting **`directLakeBehavior: directLakeOnly`** in `model.tmdl` disables silent fallback—causing unsupported queries to throw an explicit error in `UAT` testing rather than quietly burning `10x` latency and CUs in `PROD`.

4. **Explain Microsoft Fabric Capacity Unit (CU) Smoothing, Bursting, and the three stages of Throttling — why can a Spark job kill Power BI hours later?**  
   *Answer:* Every Fabric SKU provisions `N` CU-seconds per wall-clock second (`F64` = `64 CU-s/s`). **Interactive** operations (Power BI DAX, Direct Lake page-ins) smooth over a short **`~5-minute` window**, whereas **Background** operations (Spark notebooks, Dataflows, refreshes) smooth over **`24 hours`** (`86,400 s`). **Bursting** lets a job borrow more than `100%` capacity temporarily, accumulating **carryforward CU debt measured in minutes/hours of future SKU capacity** (not wall-clock duration above `100%`—for example, a `320%` burst accumulates **`10 minutes` of future capacity debt** in only **`~4.5` wall-clock minutes**). When accumulated debt hits **`10 minutes`** of future capacity, Fabric triggers **Interactive Delay (`20 s` visual throttling)**; at **`60 minutes`** of future capacity debt, **Interactive Rejection** (`Capacity exceeded` errors); and at **`24 hours`** of future capacity debt, **Background Rejection**. Because both workloads draw from the same capacity pool, an unthrottled morning Spark job creates `24-hour` carryforward debt that pushes Power BI into Interactive Rejection hours later unless Spark and BI capacities are isolated.

5. **Is Fabric `V-Order` a replacement for Delta `Z-Order` or `Liquid Clustering`?**  
   *Answer:* No—they operate at **different granularities** and are **complementary**. **Liquid Clustering** (and legacy `Z-Order`) organizes *which Parquet files* contain which key values (e.g., `settlement_date`, `merchant_id`) so Spark, SQL, and DirectQuery can skip entire files via min/max Delta stats. **`V-Order`** operates *inside each Parquet file* during write (`OPTIMIZE ... VORDER`), sorting row-group columns and optimizing dictionary/RLE encoding so **VertiPaq / Direct Lake** loads pages directly into RAM with minimal CPU transcoding and `10%–50%` better compression. FinScale uses Liquid Clustering for file pruning *plus* `V-Order` for VertiPaq framing.

6. **Why did FinScale choose the `fabric-cicd` Python SDK over Fabric's built-in UI Deployment Pipelines?**  
   *Answer:* Built-in Deployment Pipelines are UI-driven and isolated to Fabric items, making atomic cross-stack releases (Bicep + `.dacpac` + Databricks DABs + Fabric + `.pbip`) awkward. **`fabric-cicd`** works directly from Git/CI artifacts using **`AzureCliCredential()`** (native Azure DevOps OIDC WIF with zero secrets), swaps environment-specific Workspace IDs, Shortcut `abfss://` paths, and SQL Endpoint connection strings declaratively via **`parameter.yml`**, and fits cleanly into a single **build-once, promote-many** YAML pipeline alongside a deterministic **`refreshMetadata`** API sync step.

7. **Explain the security vs. performance trap between OneLake Data Access Roles, SQL Analytics Endpoint RLS, and Direct Lake `SSO` vs. `Fixed Identity`.**  
   *Answer:* If you configure Direct Lake with **Entra ID SSO** to enforce per-user **OneLake Data Access Roles** or **SQL Analytics Endpoint RLS/CLS**, Fabric cannot reuse a shared VertiPaq in-memory cache and cannot read OneLake Parquet files directly under user-scoped SQL rules—forcing **DirectQuery fallback** for every visual! To achieve both strict row/column security and sub-second **Direct Lake** performance, FinScale uses **Fixed Identity** (`Service Principal` / `Workspace Identity`) on the Direct Lake connection, enforces **`Dynamic RLS` + `OLS`** inside the **Power BI Semantic Model**, and restricts `PROD` consumers strictly to **`Viewer` / Power BI App** access (never `Contributor`+, which bypasses RLS).

---

> **Next Chapter:** [`07_azure_synapse_production_story.md`](07_azure_synapse_production_story.md) *(Azure Synapse Dedicated & Serverless SQL Pools, Dual-Run Parity & Cutover)* · **Previous Chapter:** [`05_powerbi_production_story.md`](05_powerbi_production_story.md) · **Spine:** [`00_platform_spine_and_architecture.md`](00_platform_spine_and_architecture.md)
