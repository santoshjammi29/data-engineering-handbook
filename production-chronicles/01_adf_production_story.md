# Chapter 01 — Azure Data Factory (ADF) Production Lifecycle Story

> **Canonical Spine:** [`00_platform_spine_and_architecture.md`](00_platform_spine_and_architecture.md) · **Parent Index:** [`README.md`](README.md)  
> **Architecture Visual:** [ADF Hybrid Architecture](../assets/whiteboards/adf_hybrid_architecture.webp)  
> **ADF Whiteboard Suite:** [Infra & Security](../assets/whiteboards/adf_infra_networking_security.webp) · [Config & CI/CD](../assets/whiteboards/adf_config_cicd_deployment.webp) · [Features & Patterns](../assets/whiteboards/adf_features_patterns_matrix.webp) · [Logical Flow](../assets/whiteboards/adf_logical_execution_flow.webp) · [Known Blockers & Limits](../assets/whiteboards/adf_known_blockers_service_limits.webp) · [Perf Tuning & Settings](../assets/whiteboards/adf_performance_tuning_settings.webp)  
> **FinScale Scope:** Hybrid ingestion & control plane moving **18M–25M daily settled transactions (~140 GB/day)** across **40+ on-premises SQL Server tables and payment gateway REST APIs** into ADLS Gen2 Bronze and Azure Databricks (`adb-finscale-pay-prod-uks`).

---

## Interview Story Framing (60-Second & 3-Minute Walkthroughs)

### 60-Second Executive Pitch

> "At FinScale, I architected our Azure Data Factory ingestion layer (`adf-finscale-pay-prod-uks`) as a **single metadata-driven orchestration framework** rather than a sprawl of per-table Copy pipelines. Using a two-node High-Availability Self-Hosted Integration Runtime (`SHIR`) over ExpressRoute for on-prem SQL Server and a Managed Virtual Network IR with Private Endpoints for cloud storage, Key Vault, and Databricks, ADF reads a `dbo.etl_watermark` control table, extracts incremental slices via SQL Change Tracking and keyset pagination into ADLS Gen2 Parquet (`bronze/`), and triggers Azure Databricks (`Jobs Run Now` 2.1 API) with an `idempotency_token` (`@pipeline().RunId`) followed by an `Until` status poll before committing the watermark. We eliminated Mapping Data Flows to avoid Spark spin-up costs, deployed deterministically via `@microsoft/azure-data-factory-utilities` npm builds with `PrePostDeploymentScript.ps1` and OIDC Workload Identity Federation, and hardened SHIR concurrency after resolving a month-end `SEV-1` OOM and 5,000-row `Lookup` ceiling incident."

### 3-Minute Principal Architecture Walkthrough

1. **Hybrid Network & Identity Topology:** On-premises payment ledger databases sit behind ExpressRoute private peering; a 2-node HA Windows `SHIR` cluster initiates outbound-only TLS 1.2+/1.3 connections over TCP `443` (zero inbound firewall holes). Cloud-to-cloud legs run inside ADF's **Managed VNet IR** with **Data Exfiltration Protection** and Managed Private Endpoints to ADLS Gen2 (`stfinscalepayprod01`), Key Vault (`kv-finscale-pay-prod-uks`), and Databricks (`adb-finscale-pay-prod-uks`). Every Linked Service authenticates through the system-assigned Managed Identity (`mi-finscale-adf-prod`)—zero stored SAS tokens or connection strings.
2. **Metadata-Driven Control & Seam Contracts:** Instead of 40+ bespoke pipelines, one master pipeline (`pl_master_metadata_ingest`) reads `dbo.etl_watermark`, fans out via `ForEach` (`batchCount: 10`), executes a generic child pipeline (`pl_ingest_table_generic`) that extracts Change Tracking / keyset slices (`>= @last_lsn AND <= @upper_lsn`) to Snappy Parquet, invokes Databricks (`03_databricks_spark_python_story.md` seam) with deterministic `window_start_utc`, `window_end_utc`, and `idempotency_token`, and commits the watermark **only** after downstream Bronze-to-Silver confirmation.
3. **CI/CD & Production Governance:** Only `DEV` binds to the Azure Repos `main` collaboration branch. We bypass manual `adf_publish` commits in CI; Azure DevOps compiles `ARMTemplateForFactory.json` via `@microsoft/azure-data-factory-utilities`, validates all expressions pre-merge, runs `PrePostDeploymentScript.ps1` to stop triggers cleanly before ARM incremental rollout and purge orphaned triggers afterward, and gates `PROD` behind CAB approval.
4. **FinOps & `SEV-1` Resilience:** Replacing Mapping Data Flows with ADF `Copy` + Databricks shared job clusters cut monthly ADF spend from **~\$2,900/month** to **~\$420/month**. When a month-end 90-day restatement triggered a `SEV-1` SHIR `OutOfMemoryException` (`batchCount: 50` on a single 16 GB node) and hit the `5,000`-row / `4 MB` `Lookup` limit, we restored the `05:30 UTC` regulatory close via dynamic keyset range slicing and institutionalized a 2-node 32 GB HA SHIR cluster with `MaxConcurrentJobs` caps.

### Hybrid Ingestion & Control Plane Topology

```mermaid
flowchart TB
    subgraph ONPREM["On-Premises / ExpressRoute Zone"]
        direction LR
        SQL["SQL Server OLTP<br/>(40+ Ledger Tables)"]
        WM["Control Table<br/>dbo.etl_watermark"]
        SHIR["2-Node HA SHIR Cluster<br/>(VMSS, Outbound 443)"]
    end

    subgraph ADFNET["ADF Managed VNet IR (Exfil Guard)"]
        direction LR
        PL["pl_master_metadata_ingest<br/>ForEach (batchCount 10)"]
        KVPE["Managed PE<br/>(Key Vault)"]
        ADLSPE["Managed PE<br/>(ADLS Gen2)"]
        DBXPE["Managed PE<br/>(Databricks API)"]
    end

    subgraph CLOUD["Azure Lakehouse Target<br/>(rg-finscale-pay-prod-uks)"]
        direction LR
        KV["Azure Key Vault<br/>(mi-finscale-adf-prod)"]
        BRZ["ADLS Gen2 Bronze<br/>(Parquet + Snappy + run_id)"]
        DBX["Azure Databricks<br/>(Bronze to Silver CDC)"]
    end

    SQL -->|"Change Tracking &<br/>Keyset Read (RCSI)"| SHIR
    WM -->|"Active Table Metadata<br/>(Under 500 Rows)"| SHIR
    SHIR -->|"TLS 1.3 Relay<br/>(Port 443)"| PL
    PL -->|"Fetch Creds via MI"| KVPE
    KVPE --> KV
    PL -->|"Parquet Copy"| ADLSPE
    ADLSPE --> BRZ
    PL -->|"Jobs 2.1 run-now<br/>+ runs/get poll"| DBXPE
    DBXPE --> DBX
    BRZ --> DBX
```

---

## Stage 1 — Provisioning & Configuration

### Infrastructure-as-Code (Bicep & Azure CLI)

FinScale provisions each ADF factory deterministically via Bicep (`sub-finscale-nonprod` for `DEV`/`UAT`, `sub-finscale-prod` for `PROD`). Public network access is disabled in `UAT` and `PROD`; Git repository binding (`factoryVstsConfiguration`) is provisioned **only in `DEV`** (`isDev = env == 'dev'`) so engineers cannot accidentally edit JSON in `UAT` or `PROD` ADF Studio.

```bicep
// infra/bicep/modules/data_factory.bicep
param env string // 'dev' | 'uat' | 'prod'
param location string = 'uksouth'
param adlsResourceId string
param kvResourceId string
param databricksResourceId string

var factoryName = 'adf-finscale-pay-${env}-uks'
var isDev = env == 'dev'

resource adf 'Microsoft.DataFactory/factories@2018-06-01' = {
  name: factoryName
  location: location
  identity: {
    type: 'SystemAssigned'
  }
  properties: {
    publicNetworkAccess: isDev ? 'Enabled' : 'Disabled'
    repoConfiguration: isDev ? {
      type: 'FactoryVSTSConfiguration'
      accountName: 'finscale-org'
      projectName: 'FinScale-DataPlatform'
      repositoryName: 'finscale-lakehouse'
      collaborationBranch: 'main'
      rootFolder: '/adf'
      disablePublish: true // Force CI/CD npm build instead of Studio Publish
    } : null
  }
}

resource managedVnet 'Microsoft.DataFactory/factories/managedVirtualNetworks@2018-06-01' = {
  parent: adf
  name: 'default'
  properties: {}
}

resource managedVnetIr 'Microsoft.DataFactory/factories/integrationRuntimes@2018-06-01' = {
  parent: adf
  name: 'ir-finscale-managed-vnet'
  properties: {
    type: 'Managed'
    managedVirtualNetwork: {
      referenceName: managedVnet.name
      type: 'ManagedVirtualNetworkReference'
    }
    typeProperties: {
      computeProperties: {
        location: 'AutoResolve'
      }
    }
  }
}

resource shir 'Microsoft.DataFactory/factories/integrationRuntimes@2018-06-01' = {
  parent: adf
  name: 'ir-finscale-shir-onprem'
  properties: {
    type: 'SelfHosted'
    description: '2-node HA Windows Server VMSS SHIR over ExpressRoute'
  }
}

resource peAdls 'Microsoft.DataFactory/factories/managedVirtualNetworks/managedPrivateEndpoints@2018-06-01' = {
  parent: managedVnet
  name: 'mpe-adls-finscale-${env}'
  properties: {
    privateLinkResourceId: adlsResourceId
    groupId: 'dfs'
  }
}

resource peKv 'Microsoft.DataFactory/factories/managedVirtualNetworks/managedPrivateEndpoints@2018-06-01' = {
  parent: managedVnet
  name: 'mpe-kv-finscale-${env}'
  properties: {
    privateLinkResourceId: kvResourceId
    groupId: 'vault'
  }
}

resource peDatabricks 'Microsoft.DataFactory/factories/managedVirtualNetworks/managedPrivateEndpoints@2018-06-01' = {
  parent: managedVnet
  name: 'mpe-adb-finscale-${env}'
  properties: {
    privateLinkResourceId: databricksResourceId
    groupId: 'databricks_ui_api'
  }
}
```

### Bootstrap Verification & SHIR Key Registration (Azure CLI)

During VMSS node provisioning in the on-premises / ExpressRoute DMZ, the Terraform/DSC extension retrieves the SHIR auth key and registers up to 4 nodes into the single logical `ir-finscale-shir-onprem` cluster (FinScale runs 2 active-active `Standard_E4s_v5` nodes):

```bash
# Inspect Managed VNet Private Endpoint approval state and extract SHIR auth key
az datafactory managed-private-endpoint list \
  --resource-group rg-finscale-pay-prod-uks \
  --factory-name adf-finscale-pay-prod-uks \
  --managed-virtual-network-name default \
  --query "[].{Name:name, State:properties.connectionState.status}" -o table

# Retrieve primary SHIR registration key (pushed directly to VMSS CustomScriptExtension)
az datafactory integration-runtime list-auth-key \
  --resource-group rg-finscale-pay-prod-uks \
  --factory-name adf-finscale-pay-prod-uks \
  --name ir-finscale-shir-onprem \
  --query "authKey1" -o tsv
```

### Managed VNet IR vs. Self-Hosted IR (SHIR) Architecture Decisions

| Dimension | Managed VNet IR (`ir-finscale-managed-vnet`) | Self-Hosted IR (`ir-finscale-shir-onprem`) |
| :--- | :--- | :--- |
| **Workload Scope** | Cloud-to-cloud (`ADLS Gen2`, `Key Vault`, `Databricks`, Azure SaaS REST APIs) | On-prem / ExpressRoute SQL Server (`SSMS`) & private firewalled APIs |
| **Network Path** | Managed Private Endpoints (`mpe-*`); **Data Exfiltration Protection** enabled via Azure Policy | Outbound-only TCP `443` TLS 1.2+/1.3 over ExpressRoute / Azure Relay; **zero inbound ports** |
| **Compute & Patching** | Microsoft-managed serverless containers; billed per DIU-hour (`Copy`) / activity | Customer-managed 2-node Windows VMSS (`Standard_E4s_v5`, 32 GB RAM); auto-update staggered at `07:00 UTC` |
| **HA & Scaling** | Automatic elastic DIU scaling (`4`–`32` DIUs) | Active-active 2-node cluster (supports up to 4 nodes); `MaxConcurrentJobs` tuned per node RAM |

### Git Integration & Key Vault Linked Service

* **Git Collaboration (`main`) vs. `adf_publish`:** Notice `disablePublish: true` in the `DEV` Bicep module. Engineers work in feature branches (`feat/adf-merchant-settlement`), preview runs via ADF Studio Debug, and merge JSON definitions under `/adf/` into `main`. CI builds the ARM template deterministically rather than relying on someone clicking **Publish** in the UI to populate `adf_publish` (which routinely overwrites concurrent changes or drifts from `main`).
* **Key Vault Linked Service (`ls_kv_finscale_pay`):** Uses `SystemAssigned` Managed Identity (`mi-finscale-adf-{env}`). Legacy SQL Server Linked Services reference versionless secret names (`sql-onprem-etl-password`) inside `AzureKeyVaultSecret` blocks so secret rotations in Key Vault require **zero** ADF redeployment.

---

## Stage 2 — Development & Core Engineering Patterns

### Control Table & Atomic Watermark Contract (`dbo.etl_watermark`)

Every one of FinScale's 40+ SQL Server tables and payment gateway API endpoints is registered in `dbo.etl_watermark` (full source-side Change Tracking & RCSI hardening is detailed in `02_ssms_tsql_production_story.md`).

```sql
-- Control table hosted in operational metadata DB (read via SHIR under READ COMMITTED SNAPSHOT)
CREATE TABLE dbo.etl_watermark (
    table_id                INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    source_system           VARCHAR(50)  NOT NULL,  -- e.g., 'core_payments', 'gateway_api'
    source_schema           SYSNAME      NOT NULL,
    source_table            SYSNAME      NOT NULL,
    watermark_type          VARCHAR(20)  NOT NULL,  -- 'CT_VERSION' | 'KEYSET_BIGINT' | 'DATETIME2'
    watermark_column        SYSNAME      NOT NULL,
    last_ct_version         BIGINT       NOT NULL DEFAULT 0,
    last_keyset_id          BIGINT       NOT NULL DEFAULT 0,
    last_committed_at_utc   DATETIME2(3) NOT NULL DEFAULT SYSUTCDATETIME(),
    partition_column        SYSNAME      NULL,      -- Integer/Date key for Copy DynamicRange
    batch_slice_size        INT          NOT NULL DEFAULT 500000,
    priority_tier           TINYINT      NOT NULL DEFAULT 2, -- 1 = 15-min SLA, 2 = hourly
    databricks_job_id       BIGINT       NOT NULL,
    is_active               BIT          NOT NULL DEFAULT 1,
    CONSTRAINT UQ_etl_watermark_source UNIQUE (source_system, source_schema, source_table)
);
GO

CREATE OR ALTER PROCEDURE dbo.usp_commit_etl_watermark
    @source_system         VARCHAR(50),
    @source_schema         SYSNAME,
    @source_table          SYSNAME,
    @new_ct_version        BIGINT,
    @new_committed_at_utc  DATETIME2(3),
    @adf_pipeline_run_id   UNIQUEIDENTIFIER
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    -- Guard against out-of-order / stale retry runs regressing the high-water mark
    UPDATE dbo.etl_watermark
    SET
        last_ct_version       = CASE WHEN @new_ct_version > last_ct_version THEN @new_ct_version ELSE last_ct_version END,
        last_committed_at_utc = CASE WHEN @new_committed_at_utc > last_committed_at_utc THEN @new_committed_at_utc ELSE last_committed_at_utc END
    WHERE source_system = @source_system
      AND source_schema = @source_schema
      AND source_table  = @source_table;
END;
GO
```

### Bad vs. Good Engineering Pattern

#### Bad Pattern: Per-Table Pipeline Sprawl + Mapping Data Flows for Simple Ingestion

* **Anti-Pattern:** Cloning 50 hardcoded pipelines (`pl_copy_payment_ledger`, `pl_copy_merchant_settlement`, ...) with static source queries and routing every table through **ADF Mapping Data Flows** just to cast `DECIMAL(18,4)` or rename snake_case columns.
* **Why It Fails in Production:**
  1. Adding column or retry changes requires editing 50 JSON files, turning PRs into merge-conflict nightmares.
  2. Every Mapping Data Flow run pays a **4–6 minute Spark cluster startup tax** (or permanent TTL idle billing) even for a 2 MB reference table, inflating ADF costs above **\$2,900/month** and blowing FinScale's `<= 15 min` intraday SLA.

#### Good Pattern: Single Metadata-Driven Pipeline + Copy to Parquet + Databricks Job Seam

* **Architecture:** One master orchestrator (`pl_master_metadata_ingest`) executes:
  1. `Lookup` (`lk_active_tables`) fetching active rows for the target `priority_tier` (strictly `< 500` rows, well below ADF's `5,000`-row / `4 MB` `Lookup` ceiling).
  2. `ForEach` (`isSequential: false`, `batchCount: 10`) invoking parameterized child pipeline `pl_ingest_table_generic`.
  3. Inside `pl_ingest_table_generic`:
     * `Lookup` (`lk_upper_bound`) reads `CHANGE_TRACKING_CURRENT_VERSION()` and `SYSUTCDATETIME()`.
     * `If Condition` skips downstream compute if `@greater(activity('lk_upper_bound').output.firstRow.upper_ct_version, pipeline().parameters.last_ct_version)` is `false` (zero wasted Databricks launches on quiet intervals).
     * `Copy` extracts keyset/CT rows into ADLS Gen2 `bronze/@{source_system}/@{source_table}/ingest_date=@{window_end_date}/run_id=@{pipeline().RunId}/part-*.parquet` using Snappy compression, where `ingest_date` is pinned once from `lk_upper_bound.window_end_utc` (or explicit slice `window_end_utc`) before `Copy` so `Copy` and Databricks never split across a UTC midnight boundary.
     * `Web` activity (`act_trigger_databricks_job`) calls Databricks `Jobs Run Now` (`POST /api/2.1/jobs/run-now`) authenticated by Managed Identity (`mi-finscale-adf-prod`, resource `2ff814a6-3304-4ab8-85cb-cd0e6f879c1d`), passing `job_id`, `idempotency_token: "@{pipeline().RunId}"`, and `notebook_params` so ADF retries never double-merge Silver tables.
     * `Until` polling loop (`act_wait_dbx_terminal`) polls `GET /api/2.1/jobs/runs/get?run_id=...` every `15 s` until `life_cycle_state` reaches `TERMINATED`, `SKIPPED`, or `INTERNAL_ERROR`.
     * `If Condition` (`act_check_dbx_success`) executes `SqlServerStoredProcedure` (`usp_commit_etl_watermark`) **only** when `life_cycle_state == 'TERMINATED'` and `result_state == 'SUCCESS'` (otherwise raising `Fail` so a failed or in-flight Silver `MERGE` never advances the watermark).

### Parameterized Child Pipeline JSON & Dynamic Expressions

```json
{
  "name": "pl_ingest_table_generic",
  "properties": {
    "parameters": {
      "source_system": { "type": "String" },
      "source_schema": { "type": "String" },
      "source_table": { "type": "String" },
      "last_ct_version": { "type": "Int" },
      "databricks_job_id": { "type": "Int" },
      "databricks_host": { "type": "String" },
      "window_start_utc": { "type": "String", "defaultValue": "" },
      "window_end_utc": { "type": "String", "defaultValue": "" }
    },
    "variables": {
      "pinned_window_start_utc": { "type": "String" },
      "pinned_window_end_utc": { "type": "String" },
      "pinned_ingest_date": { "type": "String" },
      "dbx_life_cycle_state": { "type": "String", "defaultValue": "PENDING" },
      "dbx_result_state": { "type": "String", "defaultValue": "PENDING" }
    },
    "activities": [
      {
        "name": "act_pin_window_start",
        "type": "SetVariable",
        "dependsOn": [{ "activity": "lk_upper_bound", "dependencyConditions": ["Succeeded"] }],
        "typeProperties": {
          "variableName": "pinned_window_start_utc",
          "value": {
            "value": "@if(empty(pipeline().parameters.window_start_utc), string(activity('lk_upper_bound').output.firstRow.window_start_utc), pipeline().parameters.window_start_utc)",
            "type": "Expression"
          }
        }
      },
      {
        "name": "act_pin_window_end",
        "type": "SetVariable",
        "dependsOn": [{ "activity": "lk_upper_bound", "dependencyConditions": ["Succeeded"] }],
        "typeProperties": {
          "variableName": "pinned_window_end_utc",
          "value": {
            "value": "@if(empty(pipeline().parameters.window_end_utc), string(activity('lk_upper_bound').output.firstRow.window_end_utc), pipeline().parameters.window_end_utc)",
            "type": "Expression"
          }
        }
      },
      {
        "name": "act_pin_ingest_date",
        "type": "SetVariable",
        "dependsOn": [{ "activity": "act_pin_window_end", "dependencyConditions": ["Succeeded"] }],
        "typeProperties": {
          "variableName": "pinned_ingest_date",
          "value": {
            "value": "@formatDateTime(variables('pinned_window_end_utc'), 'yyyy-MM-dd')",
            "type": "Expression"
          }
        }
      },
      {
        "name": "act_copy_sql_ct_to_bronze",
        "type": "Copy",
        "dependsOn": [
          { "activity": "act_pin_window_start", "dependencyConditions": ["Succeeded"] },
          { "activity": "act_pin_ingest_date", "dependencyConditions": ["Succeeded"] }
        ],
        "policy": { "timeout": "0.00:25:00", "retry": 2, "retryIntervalInSeconds": 30 },
        "typeProperties": {
          "source": {
            "type": "SqlServerSource",
            "sqlReaderQuery": {
              "value": "@concat('SELECT ct.SYS_CHANGE_VERSION, ct.SYS_CHANGE_OPERATION, t.* FROM ', pipeline().parameters.source_schema, '.', pipeline().parameters.source_table, ' AS t RIGHT OUTER JOIN CHANGETABLE(CHANGES ', pipeline().parameters.source_schema, '.', pipeline().parameters.source_table, ', ', string(pipeline().parameters.last_ct_version), ') AS ct ON t.id = ct.id WHERE ct.SYS_CHANGE_VERSION <= ', string(activity('lk_upper_bound').output.firstRow.upper_ct_version))",
              "type": "Expression"
            },
            "isolationLevel": "ReadCommitted"
          },
          "sink": {
            "type": "ParquetSink",
            "storeSettings": { "type": "AzureBlobFSWriteSettings" },
            "formatSettings": { "type": "ParquetWriteSettings" }
          }
        },
        "inputs": [{ "referenceName": "ds_sql_onprem_generic", "type": "DatasetReference" }],
        "outputs": [
          {
            "referenceName": "ds_adls_bronze_parquet",
            "type": "DatasetReference",
            "parameters": {
              "container": "bronze",
              "folderPath": {
                "value": "@concat(pipeline().parameters.source_system, '/', pipeline().parameters.source_table, '/ingest_date=', variables('pinned_ingest_date'), '/run_id=', pipeline().RunId)",
                "type": "Expression"
              }
            }
          }
        ]
      },
      {
        "name": "act_trigger_databricks_job",
        "type": "WebActivity",
        "dependsOn": [{ "activity": "act_copy_sql_ct_to_bronze", "dependencyConditions": ["Succeeded"] }],
        "policy": { "timeout": "0.00:05:00", "retry": 2, "retryIntervalInSeconds": 15 },
        "typeProperties": {
          "url": {
            "value": "@concat('https://', pipeline().parameters.databricks_host, '/api/2.1/jobs/run-now')",
            "type": "Expression"
          },
          "method": "POST",
          "authentication": {
            "type": "MSI",
            "resource": "2ff814a6-3304-4ab8-85cb-cd0e6f879c1d"
          },
          "body": {
            "value": "@json(concat('{\"job_id\":', string(pipeline().parameters.databricks_job_id), ',\"idempotency_token\":\"', pipeline().RunId, '\",\"notebook_params\":{\"batch_id\":\"', pipeline().RunId, '\",\"source_system\":\"', pipeline().parameters.source_system, '\",\"source_table\":\"', pipeline().parameters.source_table, '\",\"landing_uri\":\"abfss://bronze@stfinscalepayprod01.dfs.core.windows.net/', pipeline().parameters.source_system, '/', pipeline().parameters.source_table, '/ingest_date=', variables('pinned_ingest_date'), '/run_id=', pipeline().RunId, '\",\"window_start_utc\":\"', variables('pinned_window_start_utc'), '\",\"window_end_utc\":\"', variables('pinned_window_end_utc'), '\"}}'))",
            "type": "Expression"
          }
        }
      },
      {
        "name": "act_wait_dbx_terminal",
        "type": "Until",
        "dependsOn": [{ "activity": "act_trigger_databricks_job", "dependencyConditions": ["Succeeded"] }],
        "typeProperties": {
          "expression": {
            "value": "@or(equals(variables('dbx_life_cycle_state'), 'TERMINATED'), or(equals(variables('dbx_life_cycle_state'), 'SKIPPED'), equals(variables('dbx_life_cycle_state'), 'INTERNAL_ERROR')))",
            "type": "Expression"
          },
          "timeout": "0.01:00:00",
          "activities": [
            {
              "name": "act_wait_15s",
              "type": "Wait",
              "typeProperties": { "waitTimeInSeconds": 15 }
            },
            {
              "name": "act_get_dbx_run_status",
              "type": "WebActivity",
              "dependsOn": [{ "activity": "act_wait_15s", "dependencyConditions": ["Succeeded"] }],
              "typeProperties": {
                "url": {
                  "value": "@concat('https://', pipeline().parameters.databricks_host, '/api/2.1/jobs/runs/get?run_id=', string(activity('act_trigger_databricks_job').output.run_id))",
                  "type": "Expression"
                },
                "method": "GET",
                "authentication": {
                  "type": "MSI",
                  "resource": "2ff814a6-3304-4ab8-85cb-cd0e6f879c1d"
                }
              }
            },
            {
              "name": "act_set_dbx_lifecycle",
              "type": "SetVariable",
              "dependsOn": [{ "activity": "act_get_dbx_run_status", "dependencyConditions": ["Succeeded"] }],
              "typeProperties": {
                "variableName": "dbx_life_cycle_state",
                "value": { "value": "@activity('act_get_dbx_run_status').output.state.life_cycle_state", "type": "Expression" }
              }
            },
            {
              "name": "act_set_dbx_result",
              "type": "SetVariable",
              "dependsOn": [{ "activity": "act_get_dbx_run_status", "dependencyConditions": ["Succeeded"] }],
              "typeProperties": {
                "variableName": "dbx_result_state",
                "value": { "value": "@coalesce(activity('act_get_dbx_run_status').output.state?.result_state, 'PENDING')", "type": "Expression" }
              }
            }
          ]
        }
      },
      {
        "name": "act_check_dbx_success",
        "type": "IfCondition",
        "dependsOn": [{ "activity": "act_wait_dbx_terminal", "dependencyConditions": ["Succeeded"] }],
        "typeProperties": {
          "expression": {
            "value": "@and(equals(variables('dbx_life_cycle_state'), 'TERMINATED'), equals(variables('dbx_result_state'), 'SUCCESS'))",
            "type": "Expression"
          },
          "ifTrueActivities": [
            {
              "name": "act_commit_watermark",
              "type": "SqlServerStoredProcedure",
              "typeProperties": {
                "storedProcedureName": "dbo.usp_commit_etl_watermark",
                "storedProcedureParameters": {
                  "source_system": { "value": "@pipeline().parameters.source_system", "type": "String" },
                  "source_schema": { "value": "@pipeline().parameters.source_schema", "type": "String" },
                  "source_table": { "value": "@pipeline().parameters.source_table", "type": "String" },
                  "new_ct_version": { "value": "@activity('lk_upper_bound').output.firstRow.upper_ct_version", "type": "Int64" },
                  "new_committed_at_utc": { "value": "@formatDateTime(variables('pinned_window_end_utc'), 'yyyy-MM-ddTHH:mm:ss.fff')", "type": "String" },
                  "adf_pipeline_run_id": { "value": "@pipeline().RunId", "type": "String" }
                }
              },
              "linkedServiceName": { "referenceName": "ls_sql_onprem_meta", "type": "LinkedServiceReference" }
            }
          ],
          "ifFalseActivities": [
            {
              "name": "act_fail_dbx_run",
              "type": "Fail",
              "typeProperties": {
                "message": {
                  "value": "@concat('Databricks run failed or timed out: life_cycle=', variables('dbx_life_cycle_state'), ', result=', variables('dbx_result_state'))",
                  "type": "Expression"
                },
                "errorCode": "DBX_MERGE_FAILED"
              }
            }
          ]
        }
      }
    ]
  }
}
```

> **Cross-Tool Seam Invariant:** Passing `idempotency_token` (`@pipeline().RunId`) to `POST /api/2.1/jobs/run-now` guarantees that if ADF experiences a transient HTTP 502/timeout and retries `act_trigger_databricks_job`, Databricks returns the **existing** `run_id` rather than launching a duplicate Silver `MERGE`. Polling `GET /api/2.1/jobs/runs/get` inside `Until` (`act_wait_dbx_terminal`) guarantees `dbo.usp_commit_etl_watermark` executes **only** after terminal `TERMINATED / SUCCESS`.

---

## Stage 3 — Testing & Quality Verification

ADF does not have a local unit-test runtime for pipeline JSON, so FinScale enforces a **two-layer verification gate**: static validation in CI using Microsoft's official utilities package, followed by an automated synthetic integration run in `DEV`.

### Layer 1: Pre-PR Static Validation (`@microsoft/azure-data-factory-utilities`)

Every PR touching `/adf/` runs `npm run build validate` inside the CI agent. This parses every pipeline, dataset, linked service, trigger, and `@` expression against the ADF schema—catching broken references, missing dataset parameters, cyclic pipeline calls, and invalid JSON syntax before any merge.

```bash
# Run locally or in Azure DevOps PR validation stage
npm --prefix adf-ci install --no-save @microsoft/azure-data-factory-utilities@1.0.4
npx @microsoft/azure-data-factory-utilities validate \
  "$(pwd)/adf" \
  "/subscriptions/00000000-0000-0000-0000-000000000001/resourceGroups/rg-finscale-pay-dev-uks/providers/Microsoft.DataFactory/factories/adf-finscale-pay-dev-uks"
```

### Layer 2: `DEV` Integration & Idempotency Test Harness

After `DEV` deployment (or on release-candidate validation), the integration script seeds deterministic synthetic rows into `DEV` `dbo.etl_watermark`, runs `pl_ingest_table_generic` for a fixed `window_start_utc`–`window_end_utc` slice, verifies Parquet output + watermark advancement, and **immediately executes an idempotent replay** with the same slice to prove zero duplicate writes and non-regressing watermarks.

```bash
#!/usr/bin/env bash
set -euo pipefail

RG="rg-finscale-pay-dev-uks"
ADF="adf-finscale-pay-dev-uks"
PIPELINE="pl_ingest_table_generic"
SQL_SERVER="sql-finscale-meta-dev-uks.database.windows.net"
SQL_DB="finscale_meta_dev"
DBX_HOST="adb-finscale-pay-dev-uks.azuredatabricks.net"
DBX_WH_ID="d4e5f6a7b8c90123"
WINDOW_START="2026-12-01T00:00:00.000Z"
WINDOW_END="2026-12-01T00:15:00.000Z"

poll_adf_run() {
  local run_id="$1"
  while true; do
    local status
    status=$(az datafactory pipeline-run show \
      --resource-group "$RG" --factory-name "$ADF" --run-id "$run_id" \
      --query "status" -o tsv)
    echo "Run $run_id status: $status"
    [[ "$status" == "Succeeded" ]] && return 0
    [[ "$status" == "Failed" || "$status" == "Cancelled" ]] && return 1
    sleep 10
  done
}

query_silver_slice_count() {
  local token
  token=$(az account get-access-token --resource "2ff814a6-3304-4ab8-85cb-cd0e6f879c1d" --query "accessToken" -o tsv)
  curl -sfS -X POST "https://${DBX_HOST}/api/2.0/sql/statements" \
    -H "Authorization: Bearer ${token}" \
    -H "Content-Type: application/json" \
    -d "{\"warehouse_id\":\"${DBX_WH_ID}\",\"wait_timeout\":\"30s\",\"statement\":\"SELECT COUNT(*) FROM finscale_dev.silver.payment_ledger_synth WHERE window_end_utc = TIMESTAMP '${WINDOW_END}'\"}" \
    | python3 -c "import json,sys; print(json.load(sys.stdin)['result']['data_array'][0][0])"
}

# 1. Seed/reset synthetic DEV watermark row (Entra ID auth, zero passwords)
sqlcmd -S "$SQL_SERVER" -d "$SQL_DB" --authentication-method=ActiveDirectoryDefault -b -Q "
MERGE dbo.etl_watermark AS tgt
USING (SELECT 'core_payments' AS source_system, 'dbo' AS source_schema, 'payment_ledger_synth' AS source_table) AS src
  ON tgt.source_system = src.source_system AND tgt.source_schema = src.source_schema AND tgt.source_table = src.source_table
WHEN MATCHED THEN UPDATE SET last_ct_version = 100, last_committed_at_utc = '2026-12-01T00:00:00.000', is_active = 1
WHEN NOT MATCHED THEN INSERT (source_system, source_schema, source_table, watermark_type, watermark_column, last_ct_version, last_committed_at_utc, databricks_job_id, is_active)
VALUES ('core_payments', 'dbo', 'payment_ledger_synth', 'CT_VERSION', 'SYS_CHANGE_VERSION', 100, '2026-12-01T00:00:00.000', 4012, 1);
"

SLICE_PARAMS=$(cat <<JSON
{
  "source_system": "core_payments",
  "source_schema": "dbo",
  "source_table": "payment_ledger_synth",
  "last_ct_version": 100,
  "databricks_job_id": 4012,
  "databricks_host": "${DBX_HOST}",
  "window_start_utc": "${WINDOW_START}",
  "window_end_utc": "${WINDOW_END}"
}
JSON
)

# 2. Run 1: Trigger synthetic DEV slice & poll to terminal Succeeded
RUN_1=$(az datafactory pipeline create-run \
  --resource-group "$RG" --factory-name "$ADF" --name "$PIPELINE" \
  --parameters "$SLICE_PARAMS" --query "runId" -o tsv)
poll_adf_run "$RUN_1"

# 3. Verify Parquet output landed under pinned ingest_date and run_id in ADLS Gen2 DEV
FILE_COUNT=$(az storage fs file list \
  --account-name stfinscalepaydev01 --file-system bronze \
  --path "core_payments/payment_ledger_synth/ingest_date=2026-12-01" \
  --auth-mode login \
  --query "[?contains(name, 'run_id=$RUN_1') && ends_with(name, '.parquet')] | length(@)" -o tsv)
test "$FILE_COUNT" -ge 1 || { echo "Missing Parquet output for $RUN_1"; exit 1; }

# 4. Verify watermark advancement & baseline Silver row count
WM_AFTER_1=$(sqlcmd -S "$SQL_SERVER" -d "$SQL_DB" --authentication-method=ActiveDirectoryDefault -h -1 -W -Q \
  "SET NOCOUNT ON; SELECT CONCAT(last_ct_version, '|', CONVERT(VARCHAR(23), last_committed_at_utc, 126)) FROM dbo.etl_watermark WHERE source_system='core_payments' AND source_table='payment_ledger_synth';")
WM_CT_1="${WM_AFTER_1%%|*}"
WM_TS_1="${WM_AFTER_1##*|}"
test "$WM_CT_1" -gt 100 || { echo "Watermark CT did not advance: $WM_AFTER_1"; exit 1; }
test "$WM_TS_1" = "2026-12-01T00:15:00.000" || { echo "Unexpected committed slice timestamp: $WM_TS_1"; exit 1; }
SILVER_COUNT_1=$(query_silver_slice_count)
test "$SILVER_COUNT_1" -ge 1 || { echo "Expected Silver rows >= 1 after Run 1"; exit 1; }

# 5. Run 2 (Idempotent Replay): Re-run exact same slice & assert non-regressing watermark + zero duplicate Silver rows
RUN_2=$(az datafactory pipeline create-run \
  --resource-group "$RG" --factory-name "$ADF" --name "$PIPELINE" \
  --parameters "$SLICE_PARAMS" --query "runId" -o tsv)
poll_adf_run "$RUN_2"

WM_AFTER_2=$(sqlcmd -S "$SQL_SERVER" -d "$SQL_DB" --authentication-method=ActiveDirectoryDefault -h -1 -W -Q \
  "SET NOCOUNT ON; SELECT CONCAT(last_ct_version, '|', CONVERT(VARCHAR(23), last_committed_at_utc, 126)) FROM dbo.etl_watermark WHERE source_system='core_payments' AND source_table='payment_ledger_synth';")
test "$WM_AFTER_2" = "$WM_AFTER_1" || { echo "Watermark regressed/drifted on replay: $WM_AFTER_1 -> $WM_AFTER_2"; exit 1; }
SILVER_COUNT_2=$(query_silver_slice_count)
test "$SILVER_COUNT_2" -eq "$SILVER_COUNT_1" || { echo "Duplicate Silver rows on replay: $SILVER_COUNT_1 -> $SILVER_COUNT_2"; exit 1; }

echo "Integration, watermark contract & idempotent replay verified ($FILE_COUNT Parquet files, Silver rows=$SILVER_COUNT_2, WM=$WM_AFTER_2)."
```

---

## Stage 4 — CI/CD & Production Deployment

FinScale uses a **build-once, promote-everywhere** Azure DevOps YAML pipeline authenticating exclusively via **OIDC Workload Identity Federation (WIF)** (`sp-ado-wif-finscale-uat` / `sp-ado-wif-finscale-prod`; see `04_devops_yaml_cicd_story.md`).

### Why `npm build export` Replaces the `adf_publish` Branch

* **The `adf_publish` Trap:** Relying on Studio's manual **Publish** button causes engineers to forget publishing before merging, creates unreviewable 20,000-line diffs in `adf_publish`, and allows someone to publish uncommitted debug edits directly from a branch.
* **The Deterministic CI Fix:** CI checks out `main`, executes `npm run build export` via `@microsoft/azure-data-factory-utilities` to compile `ARMTemplateForFactory.json` + `ARMTemplateParametersForFactory.json` into a single immutable pipeline artifact, and deploys that exact artifact across `UAT` and `PROD`.

### Azure DevOps Deployment YAML (OIDC WIF + `PrePostDeploymentScript.ps1`)

```yaml
# azure-pipelines-adf.yml (excerpt — UAT & PROD promotion stages)
stages:
  - stage: Build_ADF_Artifact
    jobs:
      - job: CompileARM
        pool: { vmImage: 'ubuntu-latest' }
        steps:
          - task: NodeTool@0
            inputs: { versionSpec: '20.x' }
          - script: |
              npm --prefix adf-ci ci
              npx @microsoft/azure-data-factory-utilities validate \
                "$(System.DefaultWorkingDirectory)/adf" \
                "/subscriptions/$(DEV_SUB_ID)/resourceGroups/rg-finscale-pay-dev-uks/providers/Microsoft.DataFactory/factories/adf-finscale-pay-dev-uks"
              npx @microsoft/azure-data-factory-utilities export \
                "$(System.DefaultWorkingDirectory)/adf" \
                "/subscriptions/$(DEV_SUB_ID)/resourceGroups/rg-finscale-pay-dev-uks/providers/Microsoft.DataFactory/factories/adf-finscale-pay-dev-uks" \
                "$(Build.ArtifactStagingDirectory)/ArmTemplate"
            displayName: 'Validate & Export Immutable ADF ARM Template'
          - publish: '$(Build.ArtifactStagingDirectory)/ArmTemplate'
            artifact: 'adf-arm-package'

  - stage: Deploy_PROD
    dependsOn: Deploy_UAT
    condition: and(succeeded(), eq(variables['Build.SourceBranch'], 'refs/heads/main'))
    jobs:
      - deployment: DeployADFFactoryProd
        environment: 'finscale-prod-cab-gate' # Manual Staff Engineer / CAB approval gate
        pool: { vmImage: 'ubuntu-latest' }
        strategy:
          runOnce:
            deploy:
              steps:
                - task: AzurePowerShell@5
                  displayName: 'Pre-Deploy: Stop Active Triggers & Snapshot Trigger State'
                  inputs:
                    azureSubscription: 'sc-ado-wif-finscale-prod' # OIDC WIF (zero secrets)
                    ScriptType: 'FilePath'
                    ScriptPath: '$(Pipeline.Workspace)/adf-arm-package/PrePostDeploymentScript.ps1'
                    ScriptArguments: >
                      -armTemplate "$(Pipeline.Workspace)/adf-arm-package/ARMTemplateForFactory.json"
                      -ResourceGroupName "rg-finscale-pay-prod-uks"
                      -DataFactoryName "adf-finscale-pay-prod-uks"
                      -predeployment $true
                      -deleteDeployment $false
                    azurePowerShellVersion: 'LatestVersion'

                - task: AzureResourceManagerTemplateDeployment@3
                  displayName: 'Deploy Immutable ADF ARM Template (PROD Overrides)'
                  inputs:
                    deploymentScope: 'Resource Group'
                    azureResourceManagerConnection: 'sc-ado-wif-finscale-prod'
                    subscriptionId: '$(PROD_SUB_ID)'
                    resourceGroupName: 'rg-finscale-pay-prod-uks'
                    location: 'UK South'
                    templateLocation: 'Linked artifact'
                    csmFile: '$(Pipeline.Workspace)/adf-arm-package/ARMTemplateForFactory.json'
                    csmParametersFile: '$(Pipeline.Workspace)/adf-arm-package/ARMTemplateParametersForFactory.json'
                    overrideParameters: >
                      -factoryName "adf-finscale-pay-prod-uks"
                      -ls_adls_finscale_pay_properties_typeProperties_url "https://stfinscalepayprod01.dfs.core.windows.net"
                      -ls_kv_finscale_pay_properties_typeProperties_baseUrl "https://kv-finscale-pay-prod-uks.vault.azure.net/"
                      -databricks_host "adb-finscale-pay-prod-uks.azuredatabricks.net"
                    deploymentMode: 'Incremental'

                - task: AzurePowerShell@5
                  displayName: 'Post-Deploy: Purge Orphaned Resources & Restart Triggers'
                  inputs:
                    azureSubscription: 'sc-ado-wif-finscale-prod'
                    ScriptType: 'FilePath'
                    ScriptPath: '$(Pipeline.Workspace)/adf-arm-package/PrePostDeploymentScript.ps1'
                    ScriptArguments: >
                      -armTemplate "$(Pipeline.Workspace)/adf-arm-package/ARMTemplateForFactory.json"
                      -ResourceGroupName "rg-finscale-pay-prod-uks"
                      -DataFactoryName "adf-finscale-pay-prod-uks"
                      -predeployment $false
                      -deleteDeployment $true
                    azurePowerShellVersion: 'LatestVersion'
```

### Trigger Lifecycle & Rollback Runbook

* **Why `PrePostDeploymentScript.ps1` Is Mandatory:** Azure Resource Manager rejects updates to any active `ScheduleTrigger` or `TumblingWindowTrigger`. Running `-predeployment $true` stops triggers cleanly, ARM `Incremental` deploys the new resources, and `-predeployment $false -deleteDeployment $true` **deletes orphaned triggers/pipelines/datasets** removed from Git before restarting triggers configured to run.
* **Fast Rollback (`RTO <= 1 hour`):** Because `adf-arm-package` is immutable per build ID, rolling back a bad `PROD` release requires zero code revert pressure: re-run the `Deploy_PROD` stage from Azure Pipelines build `N-1`. `PrePostDeploymentScript.ps1` stops current triggers, restores the `N-1` ARM JSON, deletes any newly introduced broken resources, and restarts triggers. (For `TumblingWindowTrigger` instances, confirm `startTime` in `ARMTemplateParametersForFactory` stays pinned to the original historical anchor so ADF does not re-fire already completed windows.)

---

## Stage 5 — Security & Governance Hardening

FinScale operates regulated payment and settlement data; zero public network paths or static secrets are permitted in `UAT` or `PROD`.

1. **Managed Identity Least Privilege (`mi-finscale-adf-prod`):**
   * **ADLS Gen2 (`stfinscalepayprod01`):** Granted `Storage Blob Data Contributor` scoped **strictly at container level** on `landing` and `bronze` containers (`silver` and `gold` deny ADF Managed Identity writes/reads—only `ac-finscale-uc-prod` governs Silver/Gold via Unity Catalog).
   * **Key Vault (`kv-finscale-pay-prod-uks`):** Granted `Key Vault Secrets User` (RBAC authorization enabled, legacy Access Policies disabled) solely to fetch rotating SQL Server credentials when Entra Integrated Auth is unavailable on legacy nodes.
   * **Databricks (`adb-finscale-pay-prod-uks`):** Added as an Entra ID Service Principal with `Can Manage Run` on specific ingestion jobs—never `Workspace Admin`.
2. **Managed VNet Data Exfiltration Protection:**
   * All cloud Linked Services route exclusively over `ir-finscale-managed-vnet` using approved `ManagedPrivateEndpoints`.
   * Azure Policy enforces `Microsoft.DataFactory/factories/managedVirtualNetworks` + Data Exfiltration Protection, preventing an engineer (or compromised pipeline) from adding a Linked Service pointing to an unapproved external storage account or personal webhook.
3. **Human RBAC Lockdown in `PROD`:**
   * `Data Factory Contributor` is **revoked from all human users** in `sub-finscale-prod` (`rg-finscale-pay-prod-uks`). Engineers hold `Data Factory Reader` + `Monitoring Reader` for run inspection; emergency break-glass access requires Entra ID PIM JIT approval with ticket justification.
4. **Audit & Diagnostic Telemetry (`Log Analytics`):**
   * Factory diagnostic settings stream `PipelineRuns`, `ActivityRuns`, `TriggerRuns`, `SandboxPipelineRuns`, and `SSISIntegrationRuntimeLogs` / SHIR node metrics to `law-finscale-prod-uks` (`90-day` hot retention + immutable storage archive `7 years` for PCI/financial audit).

```kusto
// Alert query in law-finscale-prod-uks: Detect failed ADF activities or SHIR queue spikes
ADFActivityRun
| where TimeGenerated > ago(30m)
| where Status == "Failed" or (ActivityType == "Copy" and Output has "QueueDuration" and toint(parse_json(Output).executionDetails[0].detailedDurations.queuingDuration) > 300)
| project TimeGenerated, PipelineName, ActivityName, PipelineRunId, ErrorCode, ErrorMessage
| order by TimeGenerated desc
```

---

## Stage 6 — Performance, Scale & FinOps Tuning

### FinOps Comparison: Tuning Knobs & Cost Impact

| Tuning Lever | Default / Naive Setting | FinScale Production Setting | Measured Cost & Latency Impact |
| :--- | :--- | :--- | :--- |
| **Transformation Engine** | ADF Mapping Data Flows (`TTL: 10 min`, 8+8 vCores) | ADF `Copy` to Parquet + Databricks Job Cluster (`Photon`) | Cut monthly ADF bill from **~\$2,900/mo** to **~\$420/mo** (`-85%`); eliminated 5-min Data Flow spin-up tax |
| **DIU (`AzureIR` Copy)** | `Auto` (unpredictable `4`–`32` DIUs billed at `$0.25/DIU-hr`) | Explicit `DIU: 4` for `< 500 MB` API/ref tables; `DIU: 16`–`32` for `50 GB+` bulk backfills | Prevented `32`-DIU over-billing on small metadata/API slices while hitting `1.4 GB/s` on historical loads |
| **`parallelCopies` & Partitioning** | `parallelCopies: Auto` + `partitionOption: None` (single-threaded read) | `parallelCopies: 8` + `DynamicRange` on `ledger_id` / `posted_date` | Reduced `25M`-row ledger extract from **47 min** to **6.5 min** without saturating SQL OLTP workers |
| **Staged Copy (`enableStaging`)** | Enabled unnecessarily on ADLS Gen2 direct loads | **Disabled** for SQL → ADLS Gen2 Parquet; **Enabled** only for compressed cross-region / Synapse PolyBase paths | Eliminated double-write ADLS transaction fees and halved copy duration |
| **Wire Format & Compression** | Uncompressed CSV / JSON landing | Direct Snappy **Parquet** (SQL) + `.json.gz` (API payloads) | `~5x` wire reduction over ExpressRoute (`140 GB/day` raw -> `~28 GB/day` transferred) |
| **SHIR `ConcurrentJobs` Limit** | Auto-scaled `28` jobs on a `16 GB` VM (OOM risk) | Capped at **`16` concurrent jobs per `32 GB` node** (`32` across 2 HA nodes) | Zero `OutOfMemoryException` crashes; deterministic `P95` queue latency `< 45 s` |

### Key FinOps Rule: Never Pay the Mapping Data Flow Tax Twice

FinScale already pays for **Azure Databricks** (`03_databricks_spark_python_story.md`) with Photon and Unity Catalog governance. Running Spark inside ADF Mapping Data Flows duplicates Spark cluster management, adds a proprietary expression DSL that cannot be unit-tested with `pytest`, and charges minimum 8-vCore Spark warm-up/TTL overhead (`~$2.19/hr` minimum per flow). ADF stays strictly an **orchestrator and zero-transform mover**, landing immutable Snappy Parquet in ADLS Gen2 `bronze/` at pennies per gigabyte.

---

## Stage 7 — Production SEV-1 War Story (Incident & Recovery)

### Incident Timeline: Month-End Restatement SHIR OOM & 5,000-Row `Lookup` Collapse

* **Context:** On the 1st of the month at `01:15 UTC`, an upstream core payments patch triggered a **90-day historical restatement** across 42 SQL Server tables (`~35M` incremental + restated rows) overlapping the regular intraday run.
* **Alert (`01:37 UTC`):** PagerDuty fired `SEV-1: FinScale_Tier1_PaymentLedger_SLA_At_Risk` (`02:00 UTC` intraday cutoff missed; `05:30 UTC` regulatory close threatened).

```mermaid
%%{init: {'sequence': {'actorMargin': 20, 'width': 125}}}%%
sequenceDiagram
    autonumber
    participant Sched as ADF Trigger<br/>(01:15 UTC)
    participant Master as pl_master_<br/>ingest
    participant SHIR as SHIR Node 1<br/>(16 GB)
    participant SQL as SQL Server<br/>On-Prem

    Sched->>Master: Trigger 42-table restatement<br/>+ intraday batch
    Master->>SHIR: Fan out ForEach (batchCount 50)<br/>+ Lookup 18,000 keys
    SHIR->>SQL: Run 42 parallel Copy queries<br/>(16 parallelCopies each)
    SQL-->SHIR: Stream 42 Parquet row-group<br/>buffers into DiaHost RAM
    Note over SHIR: Available RAM drops under 200 MB<br/>and DiaHost crashes (OOM)
    Master->>SHIR: Lookup lk_get_partition_keys<br/>hits 5,000-row / 4 MB cap
    SHIR-->Master: Return ErrorCode<br/>IntegrationRuntimeMemoryNotEnough
```

### Triage Sequence (Exact Checks Executed)

1. **ADF Monitor UI (`01:40 UTC`):** `pl_master_metadata_ingest` showed 38 `Copy` activities stuck in `Queued` for `22 minutes`, followed by `ErrorCode=UserErrorIntegrationRuntimeMemoryNotEnough` and `Integration Runtime ir-finscale-shir-onprem is offline`. Simultaneously, `lk_get_merchant_partitions` failed with: `The size of the output exceeds 4 MB` (and `5,000` row limit exceeded).
2. **Log Analytics & Windows Event Viewer (`01:46 UTC`):** Querying `ADFActivityRun` in `law-finscale-prod-uks` and RDP-ing via Bastion to the SHIR VM showed Windows Event ID `1000` / `System.OutOfMemoryException` in `DiaHost.exe` and PerfMon `Memory\Available MBytes` bottoming out at `142 MB`.
3. **Root Cause Analysis (`01:52 UTC`):** Two latent defects collided under month-end volume:
   * **Defect A (Concurrency & Single-Point SHIR):** `ForEach` had `isSequential: false` and `batchCount: 50` (ADF's maximum), launching 42 simultaneous `Copy` jobs—each holding `parallelCopies: 16` and Parquet row-group buffers (`~600–900 MB` per job)—against a **single-node 16 GB RAM SHIR** whose auto-computed `MaxConcurrentJobs` was `28`. Total memory demand (`> 26 GB`) killed the `DiaHost` worker process.
   * **Defect B (`Lookup` Hard Limit):** The restatement pipeline attempted to return `18,000` distinct `merchant_id` partition keys via `Lookup` (`lk_get_merchant_partitions`) to iterate over, hitting ADF's hard **`5,000` row / `4 MB` payload cap**.

### Immediate Mitigation (`01:55 UTC` – `04:48 UTC`)

1. Restarted `DIAHostService` on the SHIR node and temporarily throttled SHIR `MaxConcurrentJobs` to `8` via PowerShell (`Set-AzDataFactoryV2IntegrationRuntime` / local `dmgcmd.exe -Stop` & node cap) so the VM could not OOM during recovery.
2. Applied an emergency fast-track PR (`UAT` smoke + CAB override) setting `ForEach` `batchCount: 6` and reducing non-Tier-1 `Copy` `parallelCopies` from `16` to `4`.
3. Replaced the `18,000`-row `Lookup` with a SQL keyset bucketing query (`NTILE(20)` / `MIN`/`MAX` range boundaries) returning **20 range slices** (`< 4 KB`) fed into `Copy` `DynamicRange` partitioning.
4. Re-ran the failed slice: thanks to `idempotency_token` (`@pipeline().RunId`) and `run_id`-isolated Bronze landing paths, **zero duplicate rows** were committed to Silver, and the `05:30 UTC` regulatory close completed cleanly at **`04:48 UTC`** (`42 minutes` ahead of breach).

### Permanent Guardrails Institutionalized

* **2-Node HA SHIR Upgrade:** Replaced the single `16 GB` VM with a **2-node `Standard_E4s_v5` (`32 GB` RAM each) active-active VMSS cluster**, capping `MaxConcurrentJobs = 16` per node (`32` cluster-wide) and staggering OS/SHIR auto-updates across nodes.
* **Proactive Memory & Queue Alerts:** Configured Azure Monitor alerts on SHIR `Available Memory < 25%` (`< 8 GB`) and `ADFActivityRun` `queuingDuration > 180 s`.
* **CI Guardrail on `Lookup` & `ForEach`:** Added a PR policy check rejecting any `ForEach` `batchCount > 15` on SHIR-bound pipelines and enforcing `TOP 500` / range-slice contracts on every `Lookup` activity.

---

## Stage 8 — Best Practices Checklist & Tough Interview Follow-Up Traps

### Production Readiness Checklist

* [ ] **Network & Identity:** `publicNetworkAccess: Disabled` in `UAT`/`PROD`; Managed VNet IR with Data Exfiltration Protection + Private Endpoints; system-assigned MI (`mi-finscale-adf-{env}`) scoped to `landing`/`bronze` containers only; zero SAS tokens or connection strings.
* [ ] **Orchestration:** Single metadata-driven pipeline (`dbo.etl_watermark`) instead of per-table clones; explicit `ForEach` `batchCount` (`<= 10` for SHIR); `idempotency_token` passed to Databricks `Jobs Run Now` (`2.1`) with `Until` polling before watermark commit.
* [ ] **CI/CD:** Only `DEV` connects to Git (`disablePublish: true`); CI builds immutable ARM templates via `@microsoft/azure-data-factory-utilities`; `PrePostDeploymentScript.ps1` stops triggers pre-deploy and deletes orphaned resources post-deploy.
* [ ] **FinOps & Resilience:** Zero Mapping Data Flows for trivial ETL; explicit `DIU` sizing; `2+` HA SHIR nodes with `MaxConcurrentJobs` bound to physical RAM; Diagnostic Logs exported to Log Analytics.

### Tough Interview Follow-Up Traps

1. **Why did your `Lookup` activity fail at 5,001 rows even though your SQL query returned only two small columns (`< 500 KB`)?**
   * *Trap:* Candidates think the `Lookup` limit is only `4 MB`. In reality, ADF enforces **both** `4 MB` payload size **and** a hard **`5,000`-row ceiling** (`firstRowOnly: false`)—whichever is hit first.
   * *Answer:* Never iterate row-by-row in ADF `Lookup`. Either return coarse **keyset range buckets** (`NTILE` / `MIN`–`MAX` ranges, e.g., 20–50 rows) and pass them to `Copy` `DynamicRange` partitioning, use an `Until` pagination loop (`OFFSET/FETCH` or cursor token) if calling an API, or push chunked fan-out directly into Databricks.

2. **Why does FinScale disable the Studio `Publish` button (`adf_publish` branch) in CI/CD in favor of `@microsoft/azure-data-factory-utilities` npm builds?**
   * *Trap:* Many teams blindly follow older Microsoft tutorials that deploy straight from the `adf_publish` branch.
   * *Answer:* `adf_publish` requires a human to click **Publish** in the ADF UI, which encourages deploying unreviewed uncommitted changes, generates massive merge-conflict-prone ARM diffs, and violates **build-once artifact promotion**. Compiling `ARMTemplateForFactory.json` from `main` via `npm run build validate` + `export` guarantees every PR is expression-validated before merge and `UAT`/`PROD` deploy the exact same immutable artifact.

3. **When do you choose a `TumblingWindowTrigger` over a `ScheduleTrigger` for incremental ingestion, and what is the backfill trap?**
   * *Trap:* Saying "they both run on a schedule."
   * *Answer:* `TumblingWindowTrigger` is state-aware for contiguous, non-overlapping time slices (`@trigger().outputs.windowStartTime` / `windowEndTime`), supports **built-in retry policies**, **self-dependency** (`offset: '-1.00:00:00'` so hour `N+1` waits for hour `N` to succeed), and `maxConcurrency` throttling during historical backfills. `ScheduleTrigger` is stateless wall-clock firing (`utcNow()`): if a run fails for 3 hours, the next `ScheduleTrigger` skips or drifts unless backed by a `dbo.etl_watermark` table. **Trap on `TumblingWindowTrigger`:** changing `startTime` or `frequency` requires deleting and recreating the trigger (stopping alone is insufficient), and redeploying an old `startTime` without care can trigger unwanted historical replays.

4. **How do `SHIR` and `Managed VNet IR` differ on network path, billing, and when you must chain both?**
   * *Trap:* Thinking `SHIR` requires inbound firewall ports opened from Azure, or thinking `Managed VNet IR` can reach on-prem ExpressRoute without Private Link Service / VM forwarding.
   * *Answer:* `SHIR` initiates **outbound-only TCP `443`** connections to Azure Relay / Storage / ADF Control Plane (zero inbound ports) and runs on customer-billed VMs. `Managed VNet IR` runs on Microsoft-managed serverless containers billed per DIU-hour and connects via Managed Private Endpoints (`Private Link`). When copying from on-prem SQL Server to a Private-Endpoint-only ADLS Gen2 or Synapse Dedicated Pool, `SHIR` can read on-prem over ExpressRoute and either write directly to ADLS Gen2 (if `SHIR` resolves `privatelink.dfs.core.windows.net` via Private DNS over ExpressRoute) or use **Staged Copy** into an intermediate ADLS container where `Managed VNet IR` takes over.

5. **Why did you remove ADF Mapping Data Flows, and is there *any* scenario where you would keep one?**
   * *Trap:* Blanket-banning a tool without understanding its trade-off.
   * *Answer:* In FinScale, Mapping Data Flows duplicated our Databricks Spark compute while adding a 4–6 minute cold-start penalty (or 24/7 TTL idle cost) and weak Git/unit-test ergonomics (`pytest` cannot test Data Flow DSL locally). Removing them saved **~\$2,480/month**. The only legitimate case to keep a Mapping Data Flow is a small team with **zero** Databricks/Spark footprint needing visual row-level SCD Type 2 / JSON flattening where a 5-minute startup latency is acceptable.

6. **What happens in `PROD` if you delete a `Trigger` or `Pipeline` in Git and run a standard ARM `Incremental` deployment without `PrePostDeploymentScript.ps1`?**
   * *Trap:* Assuming `Incremental` ARM mode syncs deletions like Terraform `apply`, or suggesting `Complete` mode (which would wipe the Data Factory or non-ADF resources in the RG!).
   * *Answer:* ARM `Incremental` mode is **additive/upsert-only**—deleted triggers in Git remain **orphaned and actively firing** in `PROD`! Worse, ARM blocks updates to any running trigger. `PrePostDeploymentScript.ps1` solves both: pre-deployment stops running triggers cleanly; post-deployment diffs the live factory against `ARMTemplateForFactory.json`, explicitly deletes orphaned triggers/pipelines/datasets (`-deleteDeployment $true`), and restarts only triggers configured as `Started`.

7. **How does your ADF pipeline handle upstream schema drift (e.g., an upstream SQL team adds or widens a column on `dbo.payment_ledger`) without breaking `PROD` overnight?**
   * *Trap:* Saying "enable schema drift / auto-mapping in Copy and let it flow straight to Gold."
   * *Answer:* Blind auto-mapping breaks downstream strict-schema Delta tables or silently turns `DECIMAL(18,4)` into `STRING`. At FinScale, additive changes flow safely because `Copy` writes **schema-on-write Parquet** into ADLS Gen2 `bronze/` with explicit `run_id` folders without touching Silver directly; Databricks Auto Loader / PySpark (`03_databricks_spark_python_story.md`) evaluates `schemaEvolutionMode` (`addNewColumns` vs `rescue` into `_rescued_data`) against Unity Catalog data contracts, while destructive upstream column drops/renames are caught **before** ADF `Copy` starts by our `02_ssms_tsql` schema-contract pre-check.
