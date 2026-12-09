# Chapter 07 — Azure Synapse Analytics (Dedicated & Serverless SQL Pools, Dual-Run Parity & Cutover) Production Lifecycle Story

> **Canonical Spine:** [`00_platform_spine_and_architecture.md`](00_platform_spine_and_architecture.md) · **Parent Index:** [`README.md`](README.md)  
> **Architecture Visuals:** [Zero Trust Lakehouse Security Architecture](../assets/whiteboards/zero_trust_lakehouse_security_architecture.webp) · [Lakehouse FinOps Cost Optimization](../assets/whiteboards/lakehouse_finops_cost_optimization.webp) · [Lakehouse CI/CD Promotion Lifecycle Architecture](../assets/whiteboards/lakehouse_cicd_promotion_lifecycle_architecture.webp) · [SQL Server Query Engine Optimization](../assets/whiteboards/sql_server_query_engine_optimization.webp)  
> **FinScale Scope:** Legacy Enterprise Warehouse & Lakehouse SQL Coexistence Plane (`synw-finscale-pay-dev-uks`, `synw-finscale-pay-uat-uks`, `synw-finscale-pay-prod-uks`) running Dedicated SQL Pool `sqldw_finscale_prod` at **`DW500c`** (stepped down from `DW1000c`) alongside the **`Built-in` Serverless SQL Pool** over ADLS Gen2 (`stfinscalepay{env}01`), executing a **14-day parallel shadow run** with **`HASHBYTES('SHA2_256', ...)` parity reconciliation** into Azure Databricks and Microsoft Fabric without breaking Power BI SLAs, deployed via Azure DevOps OIDC YAML (`Synapse workspace deployment` + Dedicated SQL `.dacpac` `SqlPackage /p:DatabaseLockTimeout=10`).

---

## Interview Story Framing (60-Second & 3-Minute Walkthroughs)

### 60-Second Executive Pitch

> "At FinScale, our modernization began with **Azure Synapse Analytics** (`synw-finscale-pay-prod-uks`) already serving regulatory treasury reporting on a **`DW1000c` Dedicated SQL Pool** (`sqldw_finscale_prod`), while incurring steep compute bills, 60-distribution skew, and concurrency-slot queuing. Rather than attempting a risky big-bang cutover, I stabilized Dedicated SQL at **`DW500c`** using Workload Isolation Groups, `HASH(account_id)` distribution alignment, `CTAS` partition swaps, and `COPY INTO` batching, while pairing the **`Built-in` Serverless SQL Pool** (`OPENROWSET(FORMAT='DELTA')`) over ADLS Gen2 to decouple ad-hoc lakehouse exploration from Dedicated DWUs. We locked down the workspace with **Managed Virtual Network** + **Data Exfiltration Protection**, promoted Synapse artifacts via Azure DevOps OIDC (`Synapse workspace deployment` + `.dacpac` `SqlPackage /p:DatabaseLockTimeout=10`), and ran a **14-day dual-run shadow reconciliation** comparing row counts, decimal ledger sums, and **`HASHBYTES('SHA2_256', ...)`** checksums against Databricks Gold and Fabric Direct Lake—cutting over zero-downtime and reclaiming **62% of legacy DWU spend**."

### 3-Minute Principal Architecture Walkthrough

1. **Zero-Trust Workspace Provisioning & Pool Topology (`synw-finscale-pay-{env}-uks`):** We provisioned Synapse workspaces with **Managed Virtual Network** and **Data Exfiltration Protection** locked to FinScale's approved Microsoft Entra ID tenant, routing all ADLS Gen2 and Key Vault traffic through **Managed Private Endpoints**. Dedicated SQL Pool (`sqldw_finscale_prod`, `60`-distribution MPP engine) ran core T-SQL marts at `DW500c` with explicit **Workload Groups & Classifiers** (`wg_etl_batch` vs `wg_bi_interactive`) replacing legacy `xlargerc` free-for-alls, while the **Serverless SQL Pool (`Built-in`)** queried ADLS Gen2 Delta/Parquet files on demand with strict daily/weekly TB caps (`sp_set_data_processed_limit`).
2. **MPP Modeling & Lakehouse Coexistence Patterns:** On Dedicated SQL, large facts (`FactPayments`, `FactSettlement`) use `HASH(account_id)` to align joins across the 60 distributions without Data Movement Service (`DMS`) shuffles, dimensions under `2 GB` use `REPLICATE`, and transient staging tables use `ROUND_ROBIN` loaded via high-throughput `COPY INTO` + minimally logged **`CTAS`** swaps. On Serverless SQL, views wrap `OPENROWSET(BULK ..., FORMAT='DELTA')` with explicit column projection (`VARCHAR(100)` instead of `VARCHAR(8000)` inference bloat) and **`CETAS`** materializes dual-run Parquet exports into `migration_stage/`.
3. **Shift-Left Testing & Dual-Run OIDC CI/CD:** Dedicated SQL schemas compile as SSDT `.sqlproj` targeting `SqlDwDatabaseSchemaProvider` (`DSP`), validated in `DEV`/`UAT` for `DBCC PDW_SHOWSPACEUSED` distribution skew (`<= 10%`), `EXPLAIN` plan `DMS` movement regressions (`ShuffleMoveOperation` / `BroadcastMoveOperation`), and Serverless bytes-scanned budgets. Azure DevOps OIDC YAML deploys `TemplateForWorkspace.json` via `Synapse workspace deployment` (`collaboration` -> `workspace_publish`) alongside a separate `SqlPackage` `.dacpac` job (`/p:DatabaseLockTimeout=10`) with automated `DWU` pause/scale guards, orchestrating a 14-day shadow parity gate before Power BI endpoints repoint to Fabric Direct Lake.
4. **Hardened Security, FinOps & `SEV-1` Resilience:** Security layers **Synapse RBAC** (`Synapse SQL Administrator`, `Synapse Artifact User`), Azure RBAC, granular SQL permissions, **Managed Identity** `COPY INTO` / Serverless `DATABASE SCOPED CREDENTIAL`, Dynamic Data Masking, Row-Level Security, and Customer-Managed Key TDE. After a `SEV-1` incident where a `batch_status`-skewed `FactPayments` table (`94%` of rows on 2 of 60 distributions), `4,000+` micro-batch CCI deltastore rowgroups, and concurrent `xlargerc` sessions deadlocked `DW500c` and breached morning BI SLAs, we instituted automated CI skew checks, Workload Isolation, and Databricks-batched `COPY INTO` ingestion.

### End-to-End FinScale Synapse Coexistence & Cutover Topology

```mermaid
flowchart LR
    subgraph SRC["Operational & Lakehouse Sources"]
        ADLS["ADLS Gen2 (stfinscalepayprod01 Delta & Parquet)"]
        KV["Azure Key Vault (CMK & Secrets)"]
    end

    subgraph SYNW["synw-finscale-pay-prod-uks (Managed VNet + Exfil Protection)"]
        DW["Dedicated SQL Pool (sqldw_finscale_prod DW500c - 60 Dist)"]
        SLS["Serverless SQL Pool (Built-in OPENROWSET DELTA)"]
        WLM["Workload Groups (wg_etl_batch vs wg_bi_interactive)"]
    end

    subgraph MIG["14-Day Dual-Run Parity & Cutover Plane"]
        STG["ADLS migration_stage (CETAS / COPY Parquet)"]
        PAR["Parity Auditor (COUNT + SUM + HASHBYTES SHA2_256)"]
        DBX["Azure Databricks & Fabric OneLake (Target Gold)"]
        PBI["Power BI Semantic Models (Direct Lake Cutover)"]
    end

    subgraph CD["Azure DevOps YAML (OIDC WIF)"]
        GIT["Synapse Git (collaboration + workspace_publish)"]
        DAC["SqlPackage (.dacpac LockTimeout 10s)"]
    end

    ADLS -->|"Managed Private Endpoint + COPY INTO"| DW
    ADLS -->|"Managed Identity + OPENROWSET DELTA"| SLS
    KV -.->|"TDE CMK + Managed Identity"| SYNW
    WLM -.->|"Concurrency Slots & Importance"| DW
    DW -->|"CETAS Dual-Run Export"| STG
    SLS -->|"Read-Only Lakehouse Views"| PAR
    STG --> PAR
    DBX -->|"Parallel Gold Output"| PAR
    PAR -->|"14-Day Zero-Drift Gate Passed"| PBI
    DBX -->|"OneLake Shortcuts"| PBI
    GIT -->|"Synapse workspace deployment"| SYNW
    DAC -->|"Schema Deploy + DWU Guard"| DW
```

---

## Stage 1 — Provisioning & Configuration

### Managed Virtual Network, Data Exfiltration Protection & Private Endpoints

Legacy Synapse deployments often leaked data plane exposure through open workspace firewalls or unconstrained outbound Spark/SQL connectivity. At FinScale, every environment (`synw-finscale-pay-{env}-uks`) is provisioned via Bicep with **zero public network access** and **Data Exfiltration Protection** enabled **at workspace creation time** (it cannot be toggled on later without recreating the workspace):

* **Managed Virtual Network (`managedVirtualNetworkSettings`):** Places Synapse Spark pools and Data Integration Runtimes inside an isolated Microsoft-managed VNet while connecting to ADLS Gen2 (`stfinscalepay{env}01`), Azure Key Vault (`kv-finscale-pay-{env}-uks`), and Azure SQL sources exclusively over **Managed Private Endpoints** approved via Private Link.
* **Data Exfiltration Protection (`preventDataExfiltration: true`):** Restricts all outbound Managed Private Endpoint connections solely to FinScale's **`allowedAadTenantIds`**, preventing a compromised notebook or `CETAS` statement from shipping PCI/ledger data to an external Azure subscription's storage account.
* **Dedicated SQL Pool (`sqldw_finscale_prod`) vs. Serverless SQL Pool (`Built-in`):**
  * **Dedicated SQL Pool (`DW100c`–`DW1000c`):** Always provisions **60 fixed distributions** decoupled from compute nodes. Compute scales in Data Warehouse Units (`DW100c` = 1 compute node / 60 distributions per node; `DW500c` = 1 compute node with scaled memory/IOPS; `DW1000c` = 2 compute nodes / 30 distributions each). FinScale stepped `sqldw_finscale_prod` down from `DW1000c` to **`DW500c`** during Databricks coexistence (`DW100c` in `DEV`, `DW200c` in `UAT`).
  * **Serverless SQL Pool (`Built-in`):** Always-on distributed query service with **zero provisioned DWU cost** when idle, billed strictly per TB of data scanned (**~\$5 per TB**, rounded up to a **`10 MB` minimum per query**). Without governance, a single unpruned `SELECT *` over `38 TB` of raw JSON or unpartitioned Parquet burns **\$190** in one query—so FinScale enforces strict `5 TB`+ cost awareness and hard daily/weekly/monthly TB guardrails via `sp_set_data_processed_limit`.
* **Synapse Studio Git Integration:** Only `synw-finscale-pay-dev-uks` connects directly to Azure Repos (`collaboration` branch = `main`, `publish` branch = `workspace_publish`). `UAT` and `PROD` remain disconnected from Git (`Live Mode` only), receiving immutable ARM artifacts built from `workspace_publish`.

### Bicep Workspace Security & T-SQL Workload Management Provisioning

```bicep
// infra/synapse/workspace.bicep — Zero-Trust Synapse Workspace with Managed VNet & Exfiltration Guard
param env string // 'dev' | 'uat' | 'prod'
param location string = 'uksouth'
param approvedTenantId string
param adlsResourceId string
param keyVaultResourceId string

resource synapseWs 'Microsoft.Synapse/workspaces@2021-06-01' = {
  name: 'synw-finscale-pay-${env}-uks'
  location: location
  identity: { type: 'SystemAssigned' }
  properties: {
    publicNetworkAccess: 'Disabled'
    managedVirtualNetwork: 'default'
    managedVirtualNetworkSettings: {
      preventDataExfiltration: true
      allowedAadTenantIdsForLinking: [ approvedTenantId ]
      linkedAccessCheckOnTargetResource: true
    }
    encryption: {
      cmk: {
        key: {
          name: 'cmk-finscale-synapse-${env}'
          keyVaultUrl: 'https://kv-finscale-pay-${env}-uks.vault.azure.net/keys/cmk-finscale-synapse-${env}'
        }
      }
    }
    defaultDataLakeStorage: {
      accountUrl: 'https://stfinscalepay${env}01.dfs.core.windows.net'
      filesystem: 'synapse-fs'
      createManagedPrivateEndpoint: true
    }
  }
}

resource mpeAdls 'Microsoft.Synapse/workspaces/managedVirtualNetwork/managedPrivateEndpoints@2021-06-01' = {
  name: '${synapseWs.name}/default/mpe-adls-gold'
  properties: {
    privateLinkResourceId: adlsResourceId
    groupId: 'dfs'
  }
}

resource mpeKv 'Microsoft.Synapse/workspaces/managedVirtualNetwork/managedPrivateEndpoints@2021-06-01' = {
  name: '${synapseWs.name}/default/mpe-keyvault'
  properties: {
    privateLinkResourceId: keyVaultResourceId
    groupId: 'vault'
  }
}
```

```sql
-- sql/dedicated/01_workload_management.sql
-- Replace legacy static/dynamic resource classes (xlargerc/staticrc80) with isolated Workload Groups!
CREATE WORKLOAD GROUP wg_etl_batch
WITH (
    MIN_PERCENTAGE_RESOURCE = 40,          -- Guarantees 40% DW500c memory/CPU floor for nightly COPY/CTAS
    CAP_PERCENTAGE_RESOURCE = 70,          -- Prevents ETL from starving BI completely during overlap
    REQUEST_MIN_RESOURCE_GRANT_PERCENT = 10, -- 4 concurrent heavy ETL slots guaranteed (4 x 10% = 40%)
    REQUEST_MAX_RESOURCE_GRANT_PERCENT = 25,
    IMPORTANCE = ABOVE_NORMAL,
    QUERY_EXECUTION_TIMEOUT_SEC = 3600
);

CREATE WORKLOAD GROUP wg_bi_interactive
WITH (
    MIN_PERCENTAGE_RESOURCE = 30,          -- Dedicated 30% lane reserved for Treasury & Power BI queries
    CAP_PERCENTAGE_RESOURCE = 60,
    REQUEST_MIN_RESOURCE_GRANT_PERCENT = 3,  -- Up to 10–20 concurrent small BI queries
    REQUEST_MAX_RESOURCE_GRANT_PERCENT = 10,
    IMPORTANCE = HIGH,                     -- Preempts ETL queue priority for sub-5s SLA reads
    QUERY_EXECUTION_TIMEOUT_SEC = 300
);

CREATE WORKLOAD CLASSIFIER wc_etl_mi
WITH (
    WORKLOAD_GROUP = 'wg_etl_batch',
    MEMBERNAME = 'mi-finscale-adf-prod',
    IMPORTANCE = ABOVE_NORMAL
);

CREATE WORKLOAD CLASSIFIER wc_pbi_reader
WITH (
    WORKLOAD_GROUP = 'wg_bi_interactive',
    MEMBERNAME = 'svc_finscale_pbi_reader',
    IMPORTANCE = HIGH
);
```

---

## Stage 2 — Development & Core Engineering Patterns

### Dedicated SQL Pool MPP Modeling & `CTAS` / `COPY INTO` Discipline

In Synapse Dedicated SQL Pool, every table is stored across **60 independent distributions**. Choosing the wrong distribution strategy triggers catastrophic **Data Movement Service (`DMS`)** network shuffles between compute nodes or fills `tempdb` on a single node:

| Distribution Type | Ideal Table Profile (FinScale Baseline) | Physical Placement & Join Behavior | Critical Anti-Pattern to Avoid |
| :--- | :--- | :--- | :--- |
| **`HASH(col)`** | Large Fact tables and large Dimensions **`>= 2 GB`** (e.g., `FactPayments` 1.8B rows, `DimAccount` 85M rows) | Deterministic hash places rows with matching key onto the exact same distribution (`0` shuffle when joining on the same key) | Hashing on low-cardinality (`batch_status`), nullable (`merchant_ref` 40% `NULL`), or monotonic `date` keys |
| **`REPLICATE`** | Small Dimensions **`< 2 GB`** compressed (e.g., `DimCurrency`, `DimCountry`, `DimPaymentRail`) | Full copy cached on every compute node (`1` copy per node) — eliminates `DMS` broadcast during fact joins | Putting `REPLICATE` on volatile tables updated every 15 minutes (invalidates cache and triggers rebuild on first `SELECT`) |
| **`ROUND_ROBIN`** | Transient staging tables (`stg_payments_raw`) with no natural join key | Uniformly sprays rows across all 60 distributions (`0%` skew) for maximum `COPY INTO` throughput | Leaving production `Fact*` or `Dim*` tables as `ROUND_ROBIN` (forces `DMS` shuffle on every join!) |

* **Why `CTAS` (`CREATE TABLE AS SELECT`) Beats `INSERT`/`UPDATE`:** Standard `INSERT ... SELECT` and multi-row `UPDATE`/`DELETE` statements are **fully transaction-logged** row-by-row operations that bloat the transaction log and stall rollbacks on `DW500c`. **`CTAS`** executes **parallel, minimally logged** bulk writes directly across all 60 distributions, enabling atomic partition/table swaps via `RENAME OBJECT`.
* **High-Throughput `COPY INTO`:** Replaces legacy PolyBase external-table ceremony for Parquet/CSV ingestion from ADLS Gen2 using Managed Identity (`CREDENTIAL = (IDENTITY = 'Managed Identity')`), natively reading Snappy-compressed Parquet directly into Dedicated distributions.
* **Serverless SQL `OPENROWSET(FORMAT = 'DELTA')` + `CETAS`:** On the `Built-in` Serverless pool, `OPENROWSET(..., FORMAT = 'DELTA')` natively reads Delta Lake `_delta_log` checkpoints for partition pruning without manual file globbing, while **`CETAS`** (`CREATE EXTERNAL TABLE AS SELECT`) exports Clean Parquet snapshots into `migration_stage/` for Databricks/Fabric reconciliation.

### **Bad** vs. **Good**: Skewed `ROUND_ROBIN` + Logged `MERGE` + `SELECT *` vs. Co-Located `HASH` + `CTAS` + Typed `DELTA` Views

```sql
-- ============================================================================
-- BAD PATTERN: Skewed / ROUND_ROBIN storage, logged MERGE, and Serverless SELECT *
-- ============================================================================

-- 1. BAD (Dedicated SQL): Default ROUND_ROBIN staging-style fact + skewed NULL/low-card HASH
CREATE TABLE dwh.FactPayments_Bad (
    payment_id      VARCHAR(64) NOT NULL,
    account_id      VARCHAR(36) NULL,
    batch_status    VARCHAR(16) NOT NULL,  -- Only 3 values: 'SETTLED', 'PENDING', 'FAILED'!
    amount_gbp      DECIMAL(18, 4) NOT NULL
)
WITH (
    DISTRIBUTION = HASH(batch_status),     -- 94% of rows land on 2 of 60 distributions!
    CLUSTERED COLUMNSTORE INDEX
);

-- 2. BAD (Dedicated SQL): Row-logged MERGE on a 1.8B-row CCI table causes transaction log bloat
-- and forces DMS BroadcastMove if joined against a ROUND_ROBIN table
MERGE dwh.FactPayments_Bad AS tgt
USING stg.PaymentsDelta AS src ON tgt.payment_id = src.payment_id
WHEN MATCHED THEN UPDATE SET tgt.batch_status = src.batch_status
WHEN NOT MATCHED THEN INSERT (payment_id, account_id, batch_status, amount_gbp)
VALUES (src.payment_id, src.account_id, src.batch_status, src.amount_gbp);

-- 3. BAD (Serverless SQL): SELECT * over unpartitioned Parquet/CSV without explicit types
-- Infers VARCHAR(8000) for every string column, inflating memory grant & scanning all columns!
SELECT *
FROM OPENROWSET(
    BULK 'https://stfinscalepayprod01.dfs.core.windows.net/gold/fact_payments/**',
    FORMAT = 'PARQUET'
) AS r;


-- ============================================================================
-- GOOD PATTERN: Aligned HASH(account_id), COPY INTO + CTAS Swap, Typed DELTA View
-- ============================================================================

-- 1. GOOD (Dedicated SQL): Staging table ROUND_ROBIN for parallel COPY INTO,
-- then CTAS into aligned HASH(account_id) matching DimAccount for zero-shuffle joins
CREATE TABLE stg.PaymentsBatch (
    payment_id      VARCHAR(64)    NOT NULL,
    account_id      VARCHAR(36)    NOT NULL,
    settlement_date DATE           NOT NULL,
    batch_status    VARCHAR(16)    NOT NULL,
    amount_gbp      DECIMAL(18, 4) NOT NULL
)
WITH ( DISTRIBUTION = ROUND_ROBIN, HEAP );

COPY INTO stg.PaymentsBatch
FROM 'https://stfinscalepayprod01.dfs.core.windows.net/landing/payments/2026/12/09/*.parquet'
WITH (
    FILE_TYPE = 'PARQUET',
    CREDENTIAL = (IDENTITY = 'Managed Identity')
);

-- Minimally logged CTAS rebuild/partition-swap co-located on account_id
CREATE TABLE dwh.FactPayments_New
WITH (
    DISTRIBUTION = HASH(account_id),       -- High cardinality, non-NULL, matches DimAccount!
    CLUSTERED COLUMNSTORE INDEX,
    PARTITION (settlement_date RANGE RIGHT FOR VALUES ('2026-01-01', '2026-07-01', '2026-12-01'))
)
AS
SELECT
    p.payment_id,
    p.account_id,
    p.settlement_date,
    p.batch_status,
    p.amount_gbp
FROM dwh.FactPayments AS p
WHERE p.settlement_date < '2026-12-09'
UNION ALL
SELECT payment_id, account_id, settlement_date, batch_status, amount_gbp
FROM stg.PaymentsBatch;

RENAME OBJECT dwh.FactPayments TO FactPayments_Old;
RENAME OBJECT dwh.FactPayments_New TO FactPayments;
DROP TABLE dwh.FactPayments_Old;
UPDATE STATISTICS dwh.FactPayments;        -- Refresh histograms immediately after CTAS!

-- 2. GOOD (Serverless SQL): DELTA format + explicit narrow schema (WITH) + partition pruning
CREATE OR ALTER VIEW lakehouse.vw_fact_payments_delta AS
SELECT
    payment_id,
    account_id,
    settlement_date,
    amount_gbp
FROM OPENROWSET(
    BULK 'https://stfinscalepayprod01.dfs.core.windows.net/gold/delta/fact_payments/',
    FORMAT = 'DELTA'
) WITH (
    payment_id      VARCHAR(64),           -- Avoids VARCHAR(8000) memory-grant bloat
    account_id      VARCHAR(36),
    settlement_date DATE,
    amount_gbp      DECIMAL(18, 4)
) AS rows;
```

---

## Stage 3 — Testing & Quality Verification

### SSDT `.sqlproj` (`DSP`) Compilation, Skew Gate & `EXPLAIN` DMS Regression Checks

Synapse Dedicated SQL Pool supports a strict subset of T-SQL (for example, no `CROSS APPLY` on distributed tables in certain contexts, no `FOR XML`, and specific `CTAS` rules). Relying on manual Synapse Studio execution lets syntax errors and `DMS` shuffles slip straight into `PROD`:

1. **SSDT `.sqlproj` Build (`SqlDwDatabaseSchemaProvider`):** Every PR compiles `finscale_sqldw.sqlproj` on an Ubuntu/Windows CI agent using `dotnet build` with `<DSP>Microsoft.Data.Tools.Schema.Sql.SqlDwDatabaseSchemaProvider</DSP>`, catching unsupported T-SQL grammar and broken object references before deployment.
2. **Unit & Data Quality Assertions (`tSQLt` / `pytest` + `pyodbc` in `DEV`):** After deploying to `DEV` (`DW100c`), CI executes synthetic ledger batches and validates `SUM(amount_gbp)` double-entry balance (`0.00` net variance) and non-null distribution keys.
3. **Automated Distribution Skew Gate (`DBCC PDW_SHOWSPACEUSED`):** Any `HASH`-distributed table exceeding **`10%` row-count skew** across the 60 distributions fails the `UAT` quality gate.
4. **`EXPLAIN` Plan `DMS` Verification:** Critical Power BI / Treasury queries run under `EXPLAIN` in `UAT` to verify **zero `ShuffleMoveOperation`** on co-located fact-dimension joins and **zero unexpected `BroadcastMoveOperation`** on large tables.
5. **Serverless Bytes-Scanned Budget Test:** CI runs `UAT` Serverless views against a `7-day` filtered query and inspects `sys.dm_external_data_processed` (or query execution stats) to confirm partition pruning keeps bytes scanned below **`500 MB`** per slice rather than scanning the entire Delta lakehouse.

```sql
-- tests/synapse/check_skew_and_dms.sql
-- Executed in UAT CI gate after .dacpac deployment and synthetic load

-- 1. Assert distribution skew <= 10% across all 60 distributions for HASH tables
WITH dist_stats AS (
    SELECT
        t.name                               AS table_name,
        nps.distribution_id,
        SUM(nps.row_count)                   AS dist_rows
    FROM sys.tables AS t
    INNER JOIN sys.pdw_table_mappings AS tm ON t.object_id = tm.object_id
    INNER JOIN sys.pdw_nodes_tables AS nt ON tm.physical_name = nt.name
    INNER JOIN sys.pdw_nodes_partitions AS nps
        ON nt.object_id = nps.object_id
       AND nt.pdw_node_id = nps.pdw_node_id
       AND nt.distribution_id = nps.distribution_id
    INNER JOIN sys.pdw_table_distribution_properties AS dp ON t.object_id = dp.object_id
    WHERE dp.distribution_policy_desc = 'HASH'
    GROUP BY t.name, nps.distribution_id
),
skew_calc AS (
    SELECT
        table_name,
        MIN(dist_rows) AS min_rows,
        MAX(dist_rows) AS max_rows,
        AVG(CAST(dist_rows AS FLOAT)) AS avg_rows,
        (MAX(dist_rows) - MIN(dist_rows)) * 100.0 / NULLIF(AVG(CAST(dist_rows AS FLOAT)), 0) AS skew_pct
    FROM dist_stats
    GROUP BY table_name
)
SELECT table_name, min_rows, max_rows, CAST(skew_pct AS DECIMAL(6, 2)) AS skew_pct
FROM skew_calc
WHERE skew_pct > 10.0; -- CI script fails build if > 0 rows returned!

-- 2. Inspect XML execution plan for forbidden ShuffleMoveOperation on co-located join
EXPLAIN WITH_RECOMMENDATIONS
SELECT a.merchant_tier, SUM(f.amount_gbp) AS total_gbp
FROM dwh.FactPayments AS f
INNER JOIN dwh.DimAccount AS a
    ON f.account_id = a.account_id
WHERE f.settlement_date = '2026-12-09'
GROUP BY a.merchant_tier;
```

---

## Stage 4 — CI/CD & Production Deployment

### Dual-Artifact Promotion (`Synapse workspace deployment` + `.dacpac` `SqlPackage`) & 14-Day Shadow Cutover

Deploying Synapse properly requires **two separate immutable artifact streams** inside the same Azure DevOps OIDC YAML pipeline ([`04_devops_yaml_cicd_story.md`](04_devops_yaml_cicd_story.md)):

1. **Workspace Artifact (`Synapse workspace deployment` task):** Promotes Synapse Pipelines, Datasets, Linked Services, Notebooks, and Serverless SQL scripts from the `workspace_publish` branch (`TemplateForWorkspace.json` + `TemplateParametersForWorkspace.json` overridden per environment via `OverrideArmParameters`).
2. **Dedicated SQL Pool Schema (`SqlPackage` `.dacpac`):** Synapse Git integration does **not** version-control Dedicated SQL tables, views, or Workload Groups! Those compile from `finscale_sqldw.sqlproj` into `finscale_sqldw.dacpac` and deploy via `SqlPackage /Action:Publish /p:DatabaseLockTimeout=10` (failing fast in `10 seconds` rather than blocking active BI queries behind a metadata schema-lock queue).
3. **Safe `DWU` Scale/Resume Guard Around Deployments:** In `UAT`, the pipeline automatically resumes the paused pool (`az synapse sql pool resume`), deploys `.dacpac` + runs parity smoke checks, and pauses it afterward; in `PROD`, deployments occur outside the `05:30 UTC` regulatory close window with `/p:BlockOnPossibleDataLoss=true`.
4. **14-Day Parallel Shadow Run & Parity Cutover (Synapse -> Databricks & Fabric):**
   * Before redirecting any Power BI dataset from `sqldw_finscale_prod` to Fabric OneLake Direct Lake ([`06_microsoft_fabric_production_story.md`](06_microsoft_fabric_production_story.md)), Synapse continues serving `PROD` while Databricks writes identical daily Gold tables (`finscale_prod.gold.fact_payments`).
   * A daily automated reconciliation job compares **exact row count**, **exact `DECIMAL(18,4)` currency sum**, and **`HASHBYTES('SHA2_256', ...)`** row-level canonical digests across a **14-day rolling window**. Only after `14` consecutive zero-drift days do we repoint Power BI and step Dedicated SQL down (`DW1000c` -> `DW500c` -> pause/decommission).

```yaml
# .azuredevops/pipelines/deploy-synapse.yml — OIDC WIF Workspace + DacPac + Parity Cutover
trigger:
  branches:
    include: [ main, workspace_publish ]

stages:
  - stage: Deploy_UAT_Synapse
    pool: pool-finscale-priv-vmss           # Self-hosted VNet VMSS able to reach Private Endpoints
    jobs:
      - deployment: Synapse_UAT
        environment: 'finscale-uat'
        strategy:
          runOnce:
            deploy:
              steps:
                - task: AzureCLI@2
                  displayName: 'OIDC: Ensure UAT Dedicated Pool Resumed'
                  inputs:
                    azureSubscription: 'sc-ado-wif-finscale-uat'
                    scriptType: bash
                    scriptLocation: inlineScript
                    inlineScript: |
                      az synapse sql pool resume \
                        --name sqldw_finscale_uat \
                        --workspace-name synw-finscale-pay-uat-uks \
                        --resource-group rg-finscale-pay-uat-uks || true

                - task: Synapse workspace deployment@2
                  displayName: 'Deploy Synapse Workspace ARM (OIDC)'
                  inputs:
                    TemplateFile: '$(Pipeline.Workspace)/synapse-arm/TemplateForWorkspace.json'
                    ParametersFile: '$(Pipeline.Workspace)/synapse-arm/TemplateParametersForWorkspace.json'
                    azureSubscription: 'sc-ado-wif-finscale-uat'
                    ResourceGroupName: 'rg-finscale-pay-uat-uks'
                    TargetWorkspaceName: 'synw-finscale-pay-uat-uks'
                    OverrideArmParameters: |
                      -workspaceName synw-finscale-pay-uat-uks
                      -LS_ADLS_Gold_properties_typeProperties_url https://stfinscalepayuat01.dfs.core.windows.net
                    DeleteArtifactsNotInTemplate: true
                    DeployManagedPrivateEndpoints: true

                - task: AzureCLI@2
                  displayName: 'Deploy Dedicated SQL .dacpac via SqlPackage (OIDC Token)'
                  inputs:
                    azureSubscription: 'sc-ado-wif-finscale-uat'
                    scriptType: bash
                    scriptLocation: inlineScript
                    inlineScript: |
                      TOKEN=$(az account get-access-token --resource https://database.windows.net/ --query accessToken -o tsv)
                      sqlpackage /Action:Publish \
                        /SourceFile:"$(Pipeline.Workspace)/dacpac/finscale_sqldw.dacpac" \
                        /TargetServerName:"synw-finscale-pay-uat-uks.sql.azuresynapse.net" \
                        /TargetDatabaseName:"sqldw_finscale_uat" \
                        /AccessToken:"$TOKEN" \
                        /p:DatabaseLockTimeout=10 \
                        /p:BlockOnPossibleDataLoss=true
```

```sql
-- sql/migration/parity_reconciliation_14d.sql
-- Compares Synapse CETAS Parquet snapshot vs Databricks Gold Delta via Serverless SQL
WITH syn_digest AS (
    SELECT
        settlement_date,
        COUNT_BIG(*) AS row_cnt,
        SUM(CAST(amount_gbp AS DECIMAL(38, 4))) AS total_gbp,
        CHECKSUM_AGG(BINARY_CHECKSUM(
            HASHBYTES('SHA2_256', CONCAT_WS('|', payment_id, account_id, batch_status, CAST(amount_gbp AS VARCHAR(32))))
        )) AS sha256_bucket_digest
    FROM OPENROWSET(
        BULK 'https://stfinscalepayprod01.dfs.core.windows.net/migration_stage/fact_payments/**',
        FORMAT = 'PARQUET'
    ) WITH (
        payment_id      VARCHAR(64),
        account_id      VARCHAR(36),
        settlement_date DATE,
        batch_status    VARCHAR(16),
        amount_gbp      DECIMAL(18, 4)
    ) AS s
    WHERE settlement_date >= DATEADD(DAY, -14, CAST(SYSUTCDATETIME() AS DATE))
    GROUP BY settlement_date
),
dbx_digest AS (
    SELECT
        settlement_date,
        COUNT_BIG(*) AS row_cnt,
        SUM(CAST(amount_gbp AS DECIMAL(38, 4))) AS total_gbp,
        CHECKSUM_AGG(BINARY_CHECKSUM(
            HASHBYTES('SHA2_256', CONCAT_WS('|', payment_id, account_id, batch_status, CAST(amount_gbp AS VARCHAR(32))))
        )) AS sha256_bucket_digest
    FROM OPENROWSET(
        BULK 'https://stfinscalepayprod01.dfs.core.windows.net/gold/delta/fact_payments/',
        FORMAT = 'DELTA'
    ) WITH (
        payment_id      VARCHAR(64),
        account_id      VARCHAR(36),
        settlement_date DATE,
        batch_status    VARCHAR(16),
        amount_gbp      DECIMAL(18, 4)
    ) AS d
    WHERE settlement_date >= DATEADD(DAY, -14, CAST(SYSUTCDATETIME() AS DATE))
    GROUP BY settlement_date
)
SELECT
    COALESCE(s.settlement_date, d.settlement_date) AS settlement_date,
    s.row_cnt AS syn_rows,
    d.row_cnt AS dbx_rows,
    (s.total_gbp - d.total_gbp) AS gbp_delta,
    CASE
        WHEN s.row_cnt = d.row_cnt
         AND s.total_gbp = d.total_gbp
         AND s.sha256_bucket_digest = d.sha256_bucket_digest THEN 'PARITY_PASS'
        ELSE 'PARITY_DRIFT_BLOCK_CUTOVER'
    END AS parity_status
FROM syn_digest AS s
FULL OUTER JOIN dbx_digest AS d ON s.settlement_date = d.settlement_date;
```

---

## Stage 5 — Security & Governance Hardening

### Zero-Trust Identity Separation, Data Exfiltration Control & SQL Granular Guardrails

Synapse operates **three distinct authorization planes** that engineers frequently confuse (`Azure RBAC` vs `Synapse RBAC` vs `SQL Engine Permissions`). Granting someone `Contributor` on the Azure resource group gives them control-plane management—not automatic access to query `sqldw_finscale_prod` or trigger Spark notebooks unless Synapse RBAC and SQL roles are explicitly bound:

| Security Plane | Scope & FinScale Roles | Key Hardening Rules |
| :--- | :--- | :--- |
| **Network & Exfiltration** | Managed VNet + `preventDataExfiltration: true` + Managed Private Endpoints | `publicNetworkAccess: Disabled`; only approved Entra tenant IDs allowed for outbound Private Endpoints (`stfinscalepay{env}01`, `kv-finscale-pay-{env}-uks`) |
| **Azure RBAC** | Azure Resource Manager (`Owner`, `Contributor`, `Reader`) | Infrastructure/Terraform/Bicep deployments only via `sp-ado-wif-finscale-{env}`; zero human permanent `Contributor` in `PROD` |
| **Synapse RBAC** | Workspace plane (`Synapse SQL Administrator`, `Synapse Artifact User`, `Synapse Spark Administrator`) | Engineers hold `Synapse Artifact User` in `DEV`; only `sp-ado-wif-finscale-prod` holds `Synapse Administrator` for CI/CD publishing in `PROD` |
| **Dedicated & Serverless SQL Auth** | Entra ID Authentication Only (SQL Auth disabled in `PROD`); `GRANT SELECT` on `dwh` schema | `COPY INTO` uses workspace **Managed Identity**; Serverless `OPENROWSET` uses `DATABASE SCOPED CREDENTIAL` (`IDENTITY = 'Managed Identity'`) with zero SAS tokens |
| **Encryption & Data Protection** | Transparent Data Encryption (`TDE`) with Key Vault **Customer-Managed Key (CMK)** + **DDM** + **RLS** | Dynamic Data Masking obscures `cardholder_pan_hash` / `iban` for non-privileged analysts; Row-Level Security isolates regional merchant cohorts |

```sql
-- sql/dedicated/05_security_ddm_rls.sql
-- Managed Identity credential for Serverless SQL + DDM & RLS for Dedicated SQL Pool

-- Serverless SQL: Zero-secret credential backed by Synapse Managed Identity
CREATE DATABASE SCOPED CREDENTIAL [cred_finscale_mi]
WITH IDENTITY = 'Managed Identity';

CREATE EXTERNAL DATA SOURCE [eds_finscale_gold]
WITH (
    LOCATION   = 'https://stfinscalepayprod01.dfs.core.windows.net/gold',
    CREDENTIAL = [cred_finscale_mi]
);

-- Dedicated SQL Pool: Dynamic Data Masking (DDM) on sensitive merchant/tax identifiers
ALTER TABLE dwh.DimAccount
    ALTER COLUMN iban ADD MASKED WITH (FUNCTION = 'partial(4, "XXXX-XXXX-", 4)');

-- Row-Level Security (RLS): Restrict regional analysts to their assigned region_code
CREATE SCHEMA sec;
GO
CREATE FUNCTION sec.fn_region_predicate(@region_code VARCHAR(10))
RETURNS TABLE
WITH SCHEMABINDING
AS
RETURN
    SELECT 1 AS fn_result
    WHERE @region_code = CAST(SESSION_CONTEXT(N'region_code') AS VARCHAR(10))
       OR IS_MEMBER('role_global_treasury_admin') = 1;
GO
CREATE SECURITY POLICY sec.MerchantRegionPolicy
ADD FILTER PREDICATE sec.fn_region_predicate(region_code) ON dwh.FactPayments
WITH (STATE = ON);
```

---

## Stage 6 — Performance, Scale & FinOps Tuning

### Distribution Skew, `DMS` Elimination, `CCI` Rowgroup Math & Serverless Cost Caps

At FinScale, Dedicated SQL Pool tuning centers on **four physical mechanics** of the 60-distribution MPP architecture, plus FinOps discipline across both pools:

1. **Eliminate Distribution Data Skew (`DBCC PDW_SHOWSPACEUSED`):** Because a query completes only when the **slowest** of the 60 distributions finishes, `90%` skew turns a `DW500c` warehouse into a single-threaded bottleneck spilling to `tempdb`. FinScale enforces `< 10%` variance across all `HASH` tables.
2. **Eliminate Data Movement Service (`DMS`) Shuffles:** Align `HASH(account_id)` on both `FactPayments` and `DimAccount` so joins execute **locally** on each distribution (`0` network transfer), while keeping small dimensions (`< 2 GB`) `REPLICATE`d.
3. **Clustered Columnstore Index (`CCI`) Rowgroup Health (`60M+` Row Threshold):** Each distribution maintains its own columnstore segments, and an optimal compressed CCI rowgroup holds **`1,048,576` (`~1M`) rows**. Across **60 distributions**, a table needs **`60 × 1M = 60M+` rows** (per partition!) before CCI compression pays off! On smaller tables (`< 60M` rows) or partitioned tables with daily partitions of only `200k` rows, CCI fragments into thousands of uncompressed **deltastore** or tiny compressed rowgroups, degrading scan speed by `5x–10x`—switch those to **`HEAP`** or **`CLUSTERED INDEX`**, and consolidate micro-batches in ADLS Gen2 before `COPY INTO` or run `ALTER INDEX ALL ON ... REORGANIZE`.
4. **Statistics Freshness (`AUTO_CREATE_STATISTICS` + Explicit `UPDATE STATISTICS`):** Synapse Dedicated auto-creates single-column stats, **never** multi-column stats and **never** auto-updates stale histograms immediately after `CTAS`/`COPY INTO`! Outdated stats trick the MPP optimizer into choosing `BroadcastMove` on a `50M`-row table instead of `ShuffleMove`, exploding `tempdb`. Always run `UPDATE STATISTICS` post-`CTAS`.
5. **DWU Pause/Scale Schedules & Serverless Hard Caps:**
   * `DEV` (`DW100c`) and `UAT` (`DW200c`) auto-pause after `15 minutes` of inactivity via Azure Automation / pipeline hooks (**~75% monthly compute savings**).
   * `PROD` stepped down from `DW1000c` (**~\$11,000/month**) to `DW500c` (**~\$5,500/month**) once Databricks absorbed heavy Spark ETL, with scheduled overnight scale-up (`DW1000c` for `02:00–04:00 UTC` batch window only, then back down to `DW500c` for daytime BI).
   * **Serverless SQL Pool Cost Caps:** Enforce hard daily/weekly/monthly TB thresholds so an unpruned ad-hoc Power BI or analyst query automatically aborts before generating surprise bills.

```sql
-- sql/serverless/06_finops_cost_caps.sql
-- Hard TB processed guardrails on Synapse Serverless SQL Pool (Built-in)
EXEC sys.sp_set_data_processed_limit @type = N'daily',   @limit_tb = 2;   -- Hard stop at 2 TB/day (~$10/day)
EXEC sys.sp_set_data_processed_limit @type = N'weekly',  @limit_tb = 10;
EXEC sys.sp_set_data_processed_limit @type = N'monthly', @limit_tb = 35;

-- Inspect current consumption vs configured limits
SELECT * FROM sys.dm_external_data_processed;
```

---

## Stage 7 — Production SEV-1 War Story (Incident & Recovery)

### Alert & Business Impact (`04:15 UTC` Regulatory Close Window)

At **`04:15 UTC`**, FinScale's PagerDuty on-call fired a `SEV-1` alert:
* The nightly `sqldw_finscale_prod` (**`DW500c`**) batch had stalled for **2 hours 10 minutes**, threatening the **`05:30 UTC`** T+1 regulatory close SLA.
* **34 Power BI and Treasury queries** sat in `Queued` state across `sqldw_finscale_prod`, pushing early UK morning executive dashboards into timeout.

### Step-by-Step Triage & Diagnostic Evidence

```sql
-- Triage Query 1: Identify queued vs running requests, resource classes & wait types
SELECT
    r.request_id,
    r.status,
    r.submit_time,
    r.start_time,
    r.total_elapsed_time / 1000.0 AS elapsed_sec,
    r.resource_class,
    r.importance,
    w.type                        AS wait_type,
    w.object_type,
    LEFT(r.command, 140)          AS command_snippet
FROM sys.dm_pdw_exec_requests AS r
LEFT JOIN sys.dm_pdw_waits AS w ON r.request_id = w.request_id
WHERE r.status IN ('Running', 'Suspended', 'Queued')
ORDER BY r.submit_time ASC;

-- Triage Query 2: Inspect DMS network shuffle progress & slowest distribution worker
SELECT TOP 10
    request_id,
    step_index,
    dms_step_index,
    status,
    type,
    SUM(bytes_processed) / 1048576.0 AS mb_processed,
    MAX(total_elapsed_time) / 1000.0 AS max_worker_sec
FROM sys.dm_pdw_dms_workers
WHERE status <> 'StepComplete'
GROUP BY request_id, step_index, dms_step_index, status, type
ORDER BY max_worker_sec DESC;

-- Triage Query 3: Expose 60-distribution skew on FactPayments
DBCC PDW_SHOWSPACEUSED('dwh.FactPayments');
```

Running those three DMVs immediately exposed **three compounding root causes**:

1. **Catastrophic Distribution Skew (`94%` on 2 of 60 Distributions):** A newly deployed `dwh.FactPayments` table (`1.4B` rows) had been created with **`DISTRIBUTION = HASH(batch_status)`**—which had only **`3` distinct values** (`SETTLED`, `PENDING`, `FAILED`). **`94%` of all rows (`1.31B` rows)** hashed onto **just 2 of the 60 distributions**, exhausting local `tempdb` during a join and hanging `DMS` workers while the other 58 distributions sat idle.
2. **Fragmented CCI Deltastore (`4,000+` Tiny Rowgroups):** Upstream ADF pipelines were executing **hourly micro-loads (`~180k` rows/hour)** directly via `INSERT INTO` into `dwh.FactPayments` rather than batching in ADLS Gen2. Because `180k / 60 = ~3,000` rows per distribution—far below the `102,400`-row bulk-load threshold—every hourly load created **uncompressed open/closed deltastore rowgroups**, accumulating **`4,000+` fragmented CCI rowgroups** that amplified scan CPU `8x`.
3. **Concurrency Slot Exhaustion via `xlargerc`:** Four concurrent ETL sessions running under legacy **`xlargerc`** consumed **`100%` of `DW500c`'s `32` concurrency slots** (at `DW500c`, `xlargerc` grabs `70%–100%` of memory/slots per session!), forcing all 34 BI and Treasury queries into `Queued` (`UserConcurrencyResourceType` wait).

### Immediate Fix, Recovery Metrics & Permanent Guardrails

```sql
-- Immediate Recovery Step 3: Rebuild skewed FactPayments onto HASH(account_id) via CTAS + REORGANIZE
CREATE TABLE dwh.FactPayments_Fixed
WITH (
    DISTRIBUTION = HASH(account_id),       -- Uniform across all 60 distributions (< 2% skew)
    CLUSTERED COLUMNSTORE INDEX
)
AS
SELECT * FROM dwh.FactPayments;

RENAME OBJECT dwh.FactPayments TO FactPayments_Broken;
RENAME OBJECT dwh.FactPayments_Fixed TO FactPayments;
DROP TABLE dwh.FactPayments_Broken;

ALTER INDEX ALL ON dwh.FactPayments REORGANIZE WITH (COMPRESS_ALL_ROW_GROUPS = ON);
UPDATE STATISTICS dwh.FactPayments;
```

* **Immediate Mitigation (Restored Service Before `05:15 UTC`):**
  1. **Killed Runaway `DMS` Shuffle:** Executed `KILL 'SID...'` on the stuck `xlargerc` `DMS` shuffle session.
  2. **Temporary Scale-Up (`DW500c` -> `DW1000c`):** Scaled `sqldw_finscale_prod` temporarily to **`DW1000c`** (`2` compute nodes, `64` concurrency slots, `2x` memory) via `az synapse sql pool update` to instantly drain the `34`-query backlog.
  3. **Skew Rebuild & CCI Compaction:** Executed the `CTAS` rebuild onto **`HASH(account_id)`**, compacted fragmented deltastores with `ALTER INDEX ALL ON dwh.FactPayments REORGANIZE WITH (COMPRESS_ALL_ROW_GROUPS = ON)`, ran `UPDATE STATISTICS`, and scaled back down to **`DW500c`**.
* **Verified Recovery Outcome:**
  * Distribution skew dropped from **`94%` on 2 distributions** to **`1.8%` variance** across all 60 distributions.
  * Fragmented CCI rowgroups dropped from **`4,120` deltastores** to **`1,260` dense compressed rowgroups** (`~1.1M` rows each); nightly batch runtime plunged from **`2h 10m+` (stalled)** to **`14 minutes`**, clearing the `05:30 UTC` regulatory SLA.
* **Permanent Architectural Guardrails:**
  1. **CI Skew Gate (`< 15%` Hard Block):** Added the automated `DBCC PDW_SHOWSPACEUSED` / `sys.pdw_nodes_partitions` check to `UAT` CI/CD—blocking any `HASH` table exceeding **`15%`** skew (and warning above `10%`).
  2. **Workload Group Isolation:** Revoked `xlargerc` membership across all service principals and enforced **`wg_etl_batch`** (`CAP = 70%`) vs **`wg_bi_interactive`** (`MIN = 30%`, `IMPORTANCE = HIGH`) so ETL can never starve BI slots.
  3. **Batched ADLS/Databricks Micro-Load Staging:** Prohibited hourly `INSERT INTO` micro-loads into Dedicated SQL CCI; micro-batches now accumulate in ADLS Gen2 / Databricks Delta and land in Synapse via consolidated **`COPY INTO` + `CTAS`** windows (`>= 60M` rows per CCI batch or `HEAP` staging).

---

## Stage 8 — Best Practices Checklist & Tough Interview Follow-Up Traps

### Pre-Production Hardening Checklist

| Domain | Production Requirement | Verification Gate |
| :--- | :--- | :--- |
| **Network & Exfil** | `publicNetworkAccess: Disabled`, Managed VNet, `preventDataExfiltration: true`, Managed Private Endpoints | Bicep validation + Private Endpoint approval check |
| **Distribution & CCI** | High-cardinality non-NULL `HASH` key on facts (`>= 2 GB`), `REPLICATE` (`< 2 GB`), `<= 10%` skew, `60M+` rows for CCI | `DBCC PDW_SHOWSPACEUSED` + `sys.dm_pdw_nodes_db_column_store_row_group_physical_stats` |
| **Workload Isolation** | Explicit `WORKLOAD GROUP` + `WORKLOAD CLASSIFIER` (`wg_etl_batch` vs `wg_bi_interactive`); zero `xlargerc` in `PROD` | `sys.workload_management_workload_groups` audit |
| **CI/CD & Parity** | `.sqlproj` (`DSP`) + `SqlPackage /p:DatabaseLockTimeout=10` + `Synapse workspace deployment` + 14-day `HASHBYTES` parity | Azure DevOps OIDC YAML + parity reconciliation report |
| **FinOps & Serverless** | `DEV`/`UAT` auto-pause; `sp_set_data_processed_limit` daily/weekly/monthly TB caps; `FORMAT='DELTA'` + explicit `WITH` types | `sys.dm_external_data_processed` + Azure Cost alerts |

### 7 Tough Interview Follow-Up Traps

1. **Why does Synapse Dedicated SQL Pool always have `60` distributions regardless of `DWU` size, and what happens if you put a `Clustered Columnstore Index (CCI)` on a `10M`-row partitioned table?**  
   *Answer:* Synapse Dedicated separates `60` fixed storage distributions from compute nodes so scaling DWUs (`DW100c` = 1 node holding 60 distributions, `DW1000c` = 2 nodes holding 30 each, `DW3000c` = 6 nodes holding 10 each) only re-attaches distributions without reshuffling petabytes of data. However, because CCI builds rowgroups **independently per distribution (and per partition)**, a `10M`-row table holds only `~166k` rows per distribution—and if partitioned into `30` daily partitions, each partition-distribution holds just `~5,500` rows! That falls far short of the **`1,048,576` (`~1M`) rows per rowgroup** optimal CCI threshold (`60M+` rows per partition before CCI pays off), creating thousands of uncompressed **deltastore** rowgroups that make queries slower than a `HEAP` or `CLUSTERED INDEX`.

2. **Compare `HASH`, `REPLICATE`, and `ROUND_ROBIN` distributions — and explain the hidden `REPLICATE` cache rebuild penalty.**  
   *Answer:* **`HASH(col)`** colocates rows deterministically across the 60 distributions (`0` shuffle when joined on the same key); **`ROUND_ROBIN`** distributes rows evenly with zero skew for fast staging ingestion (`COPY INTO`), at the cost of `DMS` shuffles on every join; **`REPLICATE`** caches a full copy of a small dimension (`< 2 GB`) on every compute node to eliminate broadcast movement. The hidden trap with `REPLICATE`: any `INSERT`, `UPDATE`, `DELETE`, or `CTAS` on a `REPLICATE` table **invalidates the replicated cache across compute nodes**. The *next* `SELECT` query pays a synchronous **cache-rebuild penalty** (`BuildReplicatedTableCache`) across the nodes—so never mark frequently updated tables as `REPLICATE`.

3. **In `EXPLAIN` plans and `sys.dm_pdw_dms_workers`, what is the difference between `ShuffleMoveOperation` and `BroadcastMoveOperation`, and which is worse at scale?**  
   *Answer:* **`ShuffleMoveOperation`** re-hashes rows across the network between all 60 distributions so matching join keys land on the same distribution—manageable for medium tables, catastrophic if skewed or repeated on 1B-row facts. **`BroadcastMoveOperation`** copies the entire smaller input from one side of the join onto **every compute node** (`N` copies). Broadcast is fast for a `50 MB` dimension, but if stale statistics (`UPDATE STATISTICS` skipped after `CTAS`) fool the optimizer into broadcasting a **`20 GB` table** across `DW1000c` nodes, it explodes memory, saturates network I/O, and crashes `tempdb` across the entire cluster.

4. **Why do Senior Engineers insist on `CTAS` + `RENAME OBJECT` instead of `INSERT INTO` or `MERGE` in Synapse Dedicated SQL Pool?**  
   *Answer:* `INSERT INTO`, `UPDATE`, `DELETE`, and `MERGE` are **fully transaction-logged** operations in Dedicated SQL Pool that write row-level log records, fragment CCI deltastores (`< 102,400` rows stay uncompressed in delta rowgroups), and can take hours to roll back if cancelled. **`CTAS`** (`CREATE TABLE AS SELECT`) is **minimally logged**, executes in parallel across all 60 distributions, writes directly into compressed CCI segments, and pairs with instant metadata-only **`RENAME OBJECT`** swaps for atomic zero-lock table refreshes.

5. **What are the two biggest performance and cost traps when querying ADLS Gen2 with Synapse Serverless SQL `OPENROWSET`?**  
   *Answer:* First, **schema inference bloat**: omitting the explicit `WITH (...)` schema clause causes Serverless SQL to default every string column to **`VARCHAR(8000)`**, inflating memory grants and causing `tempdb` spills or query failures on wide joins—even when the underlying Parquet data holds 12-character IDs. Second, **`FORMAT = 'PARQUET'` vs `FORMAT = 'DELTA'` + `SELECT *`**: reading Delta folders with `FORMAT = 'PARQUET'` reads uncommitted/deleted historical Parquet files (corrupting ACID reads!), whereas `FORMAT = 'DELTA'` reads `_delta_log` for ACID correctness and file/partition pruning—combined with projecting only needed columns rather than `SELECT *` (since Serverless bills **~\$5/TB scanned** with a `10 MB` minimum per query).

6. **How do legacy Resource Classes (`smallrc`–`xlargerc`, `staticrc10`–`staticrc80`) differ from Workload Management Groups & Classifiers, and why did `xlargerc` cause our `SEV-1`?**  
   *Answer:* Legacy **Resource Classes** assign fixed concurrency-slot consumption and memory percentages per session (`xlargerc` on `DW500c` consumes up to `70%–100%` of memory/concurrency slots, leaving almost nothing for other queries) with **no resource floor, no cap across concurrent jobs, and no priority preemption**. **Workload Management (`CREATE WORKLOAD GROUP` + `CREATE WORKLOAD CLASSIFIER`)** introduces explicit **`MIN_PERCENTAGE_RESOURCE`** isolation (reserving a `30%` BI lane), **`CAP_PERCENTAGE_RESOURCE`** ceilings (`70%` max for ETL), and **`IMPORTANCE`** (`HIGH` vs `ABOVE_NORMAL`) so BI queries never starve behind batch ETL.

7. **When migrating off Azure Synapse Dedicated SQL Pool, how do you decide between Azure Databricks (`Photon` + Unity Catalog) and Microsoft Fabric Warehouse?**  
   *Answer:* Move heavy multi-TB ingestion, complex Python/PySpark transformations, streaming CDC, and ML/Medallion pipelines onto **Azure Databricks (`Photon` + Delta 3.2+ Liquid Clustering + Unity Catalog)**—especially when teams need elastic ephemeral job clusters, open-source Spark ecosystems, and zero idle DWU spend. Choose **Microsoft Fabric Warehouse** (or **Fabric Lakehouse + Direct Lake** bridged from Databricks Gold via OneLake Shortcuts, FinScale's pattern) for **T-SQL-first finance/BI teams** requiring multi-table ACID T-SQL `MERGE`, stored procedures, and sub-second **Direct Lake** Power BI serving over open Delta Parquet without `60`-distribution skew or legacy DWU sizing limits.

---

> **Previous Chapter:** [`06_microsoft_fabric_production_story.md`](06_microsoft_fabric_production_story.md) · **Platform Spine:** [`00_platform_spine_and_architecture.md`](00_platform_spine_and_architecture.md) · **Parent Index:** [`README.md`](README.md)
