# FinScale Enterprise Data Platform — Unified Spine & Architecture

> **Canonical Reference Spine:** `production-chronicles/00_platform_spine_and_architecture.md`  
> **Parent Index:** [`README.md`](README.md)  
> **Baseline Framing:** All throughput figures, SLAs, FinOps budgets, and `SEV-1` recovery targets across Chapters `01`–`07` represent the **FinScale Reference Architecture** baseline.

---

## 1. Business & Technical Context (FinScale Reference Architecture)

**FinScale** is a multi-region digital payments, merchant acquiring, and treasury ledger platform processing **18M–25M daily settled transactions** (~140 GB/day raw JSON/CDC events, ~4.2 TB/month incremental Delta growth, 38 TB active Silver/Gold history).

Prior to modernization, FinScale operated a brittle hybrid analytics estate:
* **Operational Source Tier:** On-premises / IaaS **SQL Server** instances (`SSMS` / `T-SQL`) running core payment authorization, settlement batches, and double-entry ledger tables (`dbo.payment_ledger`, `dbo.merchant_settlement`). Direct `NOLOCK` reporting queries triggered blocking, tempdb contention, and parameter-sniffing regressions during peak merchant payout windows.
* **Legacy Analytics Warehouse:** **Azure Synapse Analytics** Dedicated SQL Pools (`DW1000c`) suffering from 60-distribution data skew, `CCI` (Clustered Columnstore Index) fragmentation from micro-batches, concurrency slot exhaustion (`resource_class` queuing), and weekend maintenance lockouts.

### Modernization Target State

FinScale executes a zero-downtime, dual-run migration onto a governed **Azure Lakehouse + Microsoft Fabric** stack orchestrated and deployed end-to-end with Zero-Trust identity:

1. **Ingestion & Control Orchestration ([`01_adf_production_story.md`](01_adf_production_story.md)):** Metadata-driven **Azure Data Factory (ADF)** pipelines using Self-Hosted Integration Runtime (`SHIR`) over ExpressRoute for on-prem SQL Server and Managed Virtual Network IR (`Private Endpoint`) for cloud sources.
2. **Relational Source & Contract Engineering ([`02_ssms_tsql_production_story.md`](02_ssms_tsql_production_story.md)):** Hardened SQL Server Change Tracking / CDC watermark contracts, `READ COMMITTED SNAPSHOT`, Query Store plan-regression locks, and `.dacpac` schema governance.
3. **Medallion Lakehouse Compute ([`03_databricks_spark_python_story.md`](03_databricks_spark_python_story.md)):** **Azure Databricks** (`DBR 15.4 LTS+`, `Photon`, `Unity Catalog`, `Delta Lake 3.2+` with Liquid Clustering and Deletion Vectors) executing Bronze → Silver → Gold transformations via PySpark and Spark SQL, packaged as **Databricks Asset Bundles (DABs)**.
4. **Zero-Trust DevSecOps Control Plane ([`04_devops_yaml_cicd_story.md`](04_devops_yaml_cicd_story.md)):** **Azure DevOps YAML** multi-stage pipelines authenticating strictly via **OIDC Workload Identity Federation (WIF)** with zero static client secrets, enforcing Gitleaks, Checkov, Trivy, `sqlfluff`, `pytest`, and `databricks bundle validate` gates.
5. **Semantic Layer & BI Delivery ([`05_powerbi_production_story.md`](05_powerbi_production_story.md)):** **Power BI** star-schema semantic models authored in **TMDL / `.pbip`**, tuned for **Direct Lake** VertiPaq framing, incremental refresh fallback guards, and Dynamic RLS.
6. **Unified Storage & Serving Plane ([`06_microsoft_fabric_production_story.md`](06_microsoft_fabric_production_story.md)):** **Microsoft Fabric** (`F64` capacity in `PROD`) exposing Databricks Gold Delta tables zero-copy through **OneLake Shortcuts** (`abfss://`), `V-Order` optimization, Capacity Unit (CU) smoothing, and `fabric-cicd` workspace promotion.
7. **Legacy Coexistence & Decommissioning ([`07_azure_synapse_production_story.md`](07_azure_synapse_production_story.md)):** **Azure Synapse Analytics** Dedicated & Serverless SQL Pools managed through dual-run parity reconciliation (`HASHBYTES` + ledger balance assertions), DWU scale-down, and controlled cutover.

---

## 2. End-to-End Architecture Diagram

```mermaid
flowchart LR
    subgraph SRC["Operational & Legacy Sources"]
        SQL["On-Prem / IaaS SQL Server (SSMS & T-SQL)"]
        SAAS["Payment Gateway & SaaS APIs (REST / Webhook)"]
        SYN["Azure Synapse Dedicated SQL Pool (Legacy DW1000c)"]
    end

    subgraph ING["Orchestration & Ingestion"]
        SHIR["SHIR Cluster (ExpressRoute)"]
        ADF["Azure Data Factory (Managed VNet IR)"]
    end

    subgraph LH["Azure Databricks Medallion Lakehouse (Unity Catalog)"]
        BRZ["ADLS Gen2 Bronze (Raw Append + Audit)"]
        SLV["ADLS Gen2 Silver (CDC Merge + DQ Quarantine)"]
        GLD["ADLS Gen2 Gold (Delta 3.2+ Liquid Clustering + V-Order)"]
        DBX["Databricks Compute (PySpark / Spark SQL / Photon)"]
    end

    subgraph FAB["Serving & Semantic BI Tier"]
        OL["Microsoft Fabric OneLake (Zero-Copy Shortcuts)"]
        PBI["Power BI Semantic Model (Direct Lake / TMDL / .pbip)"]
    end

    subgraph DEVOPS["Control Plane (Zero-Trust CI/CD)"]
        ADO["Azure DevOps YAML (OIDC WIF + DevSecOps Gates)"]
        KV["Azure Key Vault & Entra ID Managed Identities"]
    end

    SQL -->|"Change Tracking LSN & Keyset Read"| SHIR
    SHIR -->|"Encrypted Tunnel (TLS 1.3)"| ADF
    SAAS -->|"Private Endpoint / OAuth2"| ADF
    ADF -->|"Copy Activity (Parquet Landing)"| BRZ
    ADF -->|"Jobs Run Now (2.1 API + Params)"| DBX
    BRZ --> DBX
    DBX --> SLV
    SLV --> GLD
    SYN -.->|"Dual-Run Parquet Export & Parity Check"| GLD
    GLD -->|"OneLake Shortcut (abfss)"| OL
    OL -->|"Direct Lake Column Framing"| PBI

    ADO -->|"Deploys Bicep & ARM (ADF)"| ADF
    ADO -->|"Deploys .dacpac (SqlPackage)"| SQL
    ADO -->|"Deploys DABs (Databricks)"| DBX
    ADO -->|"Deploys fabric-cicd"| OL
    ADO -->|"Deploys .pbip & XMLA"| PBI
    KV -.->|"RBAC & Federated Token Auth"| ADF
    KV -.->|"Storage Credential & UC Access"| DBX
```

---

## 3. CI/CD & Zero-Trust Sequence Diagram

FinScale prohibits long-lived service principal secrets (`client_secret`), SAS tokens, and storage account keys in CI/CD variable groups or runtime notebooks. Every deployment exchanges a short-lived Git/Pipeline OIDC JWT for an Entra ID access token scoped to the target environment.

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Data Engineer
    participant PR as Azure Repos Pull Request
    participant CI as Azure DevOps CI Agent
    participant Sec as DevSecOps Scanners (Gitleaks / Checkov / Trivy)
    participant Entra as Microsoft Entra ID (OIDC WIF)
    participant UAT as UAT Environment (Approval Gate)
    participant Prod as PROD Platform (Bicep / DacPac / ADF / DABs / Fabric / PBI)

    Dev->>PR: Push feature branch (SQL, PySpark, DABs, TMDL, Bicep)
    PR->>CI: Trigger PR validation pipeline
    CI->>Sec: Run secret scan, IaC policy check, and container CVE scan
    Sec-->CI: Zero critical findings (SARIF uploaded)
    CI->>CI: Run sqlfluff, pytest, databricks bundle validate, and build immutable artifact
    CI-->PR: Mark build checks green for peer review
    Dev->>PR: Complete 2-reviewer code approval and merge to main
    CI->>Entra: Request federated OIDC token for UAT Service Connection
    Entra-->CI: Issue short-lived JWT scoped to rg-finscale-data-uat
    CI->>UAT: Deploy Bicep, .dacpac, ADF ARM, DABs, fabric-cicd, and .pbip
    UAT->>UAT: Execute synthetic ledger smoke test and Direct Lake framing check
    UAT-->Prod: Request manual CAB / Staff Engineer environment approval
    CI->>Entra: Request federated OIDC token for PROD Service Connection
    Entra-->CI: Issue short-lived JWT scoped to rg-finscale-data-prod
    CI->>Prod: Deploy immutable CI artifact across all 6 data stacks
    Prod-->CI: Verify post-deploy health, UC permissions, and SLA heartbeat
    Note over CI,Prod: Build-once artifact promotion with zero static secrets and automated smoke gate
```

---

## 4. Environment Topology, Naming & FinOps/SLA Targets

### Environment Isolation Boundaries

* **Strict Subscription / Resource Group Isolation:** `DEV` and `UAT` reside in a non-production subscription (`sub-finscale-nonprod`); `PROD` resides in an isolated production subscription (`sub-finscale-prod`) with no VNet peering back to `DEV`.
* **Catalog & Workspace Boundaries:** Unity Catalog enforces three distinct catalogs (`finscale_dev`, `finscale_uat`, `finscale_prod`) backed by separate ADLS Gen2 storage accounts and separate Entra ID Access Connectors. Fabric isolates capacities (`F16` shared non-prod vs. `F64` dedicated prod).
* **Data Privacy Rule:** Production PII (`cardholder_pan_hash`, `iban`, `tax_id`) never crosses into `DEV` or `UAT`; lower environments consume deterministic Faker/tokenized synthetic datasets generated during `UAT` seed runs.

### Naming Standard

`{prefix}-finscale-{domain}-{stack}-{env}-{region}` (e.g., `rg-finscale-pay-data-prod-uks`, `stfinscalepayprod01`, `adb-finscale-pay-prod-uks`, `adf-finscale-pay-prod-uks`, `kv-finscale-pay-prod-uks`).

### Topology, RPO/RTO, Latency SLO & FinOps Guardrail Matrix

| Dimension | `DEV` (Sandbox & Feature) | `UAT` (Pre-Prod & Parity) | `PROD` (Live Regulated Ledger) |
| :--- | :--- | :--- | :--- |
| **Azure Subscription / RG** | `sub-finscale-nonprod` / `rg-finscale-pay-dev-uks` | `sub-finscale-nonprod` / `rg-finscale-pay-uat-uks` | `sub-finscale-prod` / `rg-finscale-pay-prod-uks` |
| **Unity Catalog Root** | `finscale_dev` (`LRS` ADLS Gen2) | `finscale_uat` (`ZRS` ADLS Gen2) | `finscale_prod` (`RA-GZRS` ADLS Gen2 + Soft Delete 30d) |
| **Databricks Compute** | Single-node / small autoscale (`1–2` workers), auto-stop `15 min` | Job clusters (`2–6` workers), Photon enabled for perf baselines | Ephemeral Job Clusters (`4–24` workers, Photon), SQL Warehouse `Medium` (`10 min` auto-stop) |
| **Fabric Capacity** | `F8` paused off-hours (08:00–19:00 UTC) | `F16` shared pre-prod validation | `F64` reserved capacity with autoscaling guard & CU alerts at `80%` |
| **Identity & Auth** | Developer Entra group + per-dev sandbox schema | OIDC WIF `sp-ado-wif-finscale-uat` + `mi-finscale-*-uat` | OIDC WIF `sp-ado-wif-finscale-prod` + `mi-finscale-*-prod` (zero static secrets) |
| **RPO Target** | `24 hours` (best-effort; reproducible via IaC + seed) | `4 hours` (aligned with CI nightly parity snapshot) | **`15 minutes`** (`RA-GZRS` storage + Delta CDF / Event Hubs replay) |
| **RTO Target** | `1 business day` | `4 hours` | **`1 hour`** for Tier-1 settlement & ledger pipelines (`4 hours` for historical backfill) |
| **Pipeline Latency SLO** | On-demand PR / manual trigger | Batch parity complete within `45 min` | Intraday micro-batch `<= 15 min` E2E; T+1 regulatory close by **`05:30 UTC`** |
| **BI Query Latency SLO** | N/A | P95 Direct Lake query `<= 4.0 s` | P95 Direct Lake query **`<= 2.5 s`** (zero unapproved DirectQuery fallbacks) |
| **Monthly FinOps Cap** | **\$1,500 / month** (budget alert at `75%` & `100%`) | **\$3,500 / month** (nightly cluster cleanup) | **\$18,000 / month** (`1-yr` Compute/Fabric RI + Synapse DWU step-down) |

---

## 5. Cross-Tool Seam Contracts

Staff and Principal architecture reviews focus on the **seams between tools**, where silent data loss, duplicate writes, authentication failures, or unexpected fallback queries happen.

| Upstream Producer | Downstream Consumer | Exact Handoff Artifact / Protocol | Contract Invariants & Failure Guardrails |
| :--- | :--- | :--- | :--- |
| **SSMS / T-SQL** | **Azure Data Factory** | Control table `dbo.etl_watermark` (`table_name`, `last_lsn`, `last_committed_at_utc`) + SQL Server Change Tracking (`CHANGETABLE(CHANGES ...)`) | Read under `READ COMMITTED SNAPSHOT`; keyset pagination (`>= @last_lsn AND <= @upper_lsn`); schema-drift check blocks incompatible column drops before ADF Copy begins; auth via `SHIR` + Managed Identity / Key Vault secret rotation. |
| **Azure Data Factory** | **Azure Databricks** | `Jobs Run Now` (`POST /api/2.1/jobs/run-now`) payload passing `job_id`, `idempotency_token`, and `notebook_params`: `batch_id`, `source_system`, `source_table`, `landing_uri`, `window_start_utc`, `window_end_utc` | ADF injects deterministic `idempotency_token` (`@pipeline().RunId`) to prevent duplicate Bronze/Silver runs on retry; Databricks Job Cluster authenticates via `mi-finscale-adf-prod` (Entra ID bearer token); strict `timeoutInSeconds` + dead-letter alert to Ops channel. |
| **Azure Synapse (Legacy)** | **Databricks / Fabric** | Dual-run Parquet/Delta exports (`CETAS` / `COPY INTO` to ADLS Gen2 `migration_stage/`) + automated parity views | Before any dashboard or downstream consumer cuts over from Dedicated SQL Pool, automated reconciliation asserts **exact row count**, **decimal currency `SUM()`**, and **`HASHBYTES('SHA2_256', ...)`** equality across a 14-day parallel window. |
| **Azure Databricks** | **Microsoft Fabric** | ADLS Gen2 **OneLake Shortcuts** (`abfss://gold@stfinscalepayprod01.dfs.core.windows.net/...`) pointing to Unity Catalog managed/external Delta tables | Databricks writes **Delta Lake 3.2+** tables with `delta.enableDeletionVectors = true` (or materialized without DVs if a legacy reader requires), `OPTIMIZE` target file size (`128 MB–512 MB`), and `V-Order` Parquet encoding where serving read-heavy Direct Lake models; small-file sprawl is blocked by post-write compaction. |
| **Microsoft Fabric** | **Power BI** | **Direct Lake** semantic model (`expressions.tmdl` binding `@fabric/lakehouse` via `AzureStorage.DataLake` / `Sql.Database` SQL Analytics Endpoint) + `.pbip` / XMLA deployment | Enforce **Framing Guardrails**: never bind Direct Lake tables to T-SQL views in the SQL Analytics Endpoint, avoid unsupported row-level security constructs that silently trigger **DirectQuery fallback**, and validate resident VertiPaq memory stays within `F64` SKU limits (`MaxMemory` guardrail). |
| **Azure DevOps YAML** | **Bicep, ADF, DacPac, DABs, Fabric, Power BI** | Build-once CI Universal Package containing compiled `.bicep` / ARM templates, `.dacpac`, `databricks.yml` bundle, `fabric-cicd` workspace folder, and `.pbip` TMDL project | Pipeline authenticates exclusively via **OIDC WIF** (`FederatedToken`); `UAT` deploys automatically on merge to `main`, runs smoke checks, and freezes the exact immutable build ID until a human approver unlocks `PROD`. |

---

## 6. Zero-Trust Identity & Network Guardrails

1. **Zero Public Data Plane Endpoints:** ADLS Gen2, Key Vault, Databricks Control/Data Planes (VNet Injection + Secure Cluster Connectivity / No Public IP), SQL Managed Instance / IaaS SQL, and Synapse use **Azure Private Endpoints** with Private DNS Zones (`privatelink.dfs.core.windows.net`, `privatelink.azuredatabricks.net`, `privatelink.vaultcore.azure.net`).
2. **Managed Identity Chain:**
   * `mi-finscale-adf-{env}` → `Storage Blob Data Contributor` on Landing/Bronze only, `Key Vault Secrets User` for legacy on-prem SQL credentials, and `Databricks Job Launcher` permission.
   * `ac-finscale-uc-{env}` (Azure Databricks Access Connector) → `Storage Blob Data Contributor` on Bronze/Silver/Gold, scoped strictly inside **Unity Catalog Storage Credentials & External Locations** (never mounted via DBFS or cluster Spark conf keys).
3. **Governance Propagation:** Row-level and column-level masking (PCI PAN masking, regional merchant isolation) are authored in Unity Catalog (`CREATE FUNCTION` column masks + row filters) and mirrored at the Power BI semantic layer via Dynamic RLS for Direct Lake consumers.

---

## 7. Chapter Navigation & Canonical Whiteboards

### Production Lifecycle Chapters (`01`–`07`)

Follow the FinScale lifecycle sequentially or jump directly to the stack under review:

| Chapter | Document | Primary Stack | Key `SEV-1` War Story & Seam Focus |
| :--- | :--- | :--- | :--- |
| **01** | [`01_adf_production_story.md`](01_adf_production_story.md) | **Azure Data Factory** | Tumbling-window watermark drift, `SHIR` memory exhaustion, and dead-letter replay into Databricks |
| **02** | [`02_ssms_tsql_production_story.md`](02_ssms_tsql_production_story.md) | **SSMS & T-SQL** | Parameter sniffing during settlement close, Query Store plan forcing, and `.dacpac` zero-downtime rollout |
| **03** | [`03_databricks_spark_python_story.md`](03_databricks_spark_python_story.md) | **Databricks (Spark / PySpark / Python)** | `OOM` (`Exit Code 137`) from salted merchant skew, Deletion Vectors + Liquid Clustering, and `DABs` promotion |
| **04** | [`04_devops_yaml_cicd_story.md`](04_devops_yaml_cicd_story.md) | **Azure DevOps YAML CI/CD** | Broken OIDC WIF federation + leaked-key scanner block, immutable artifact promotion, and fast rollback |
| **05** | [`05_powerbi_production_story.md`](05_powerbi_production_story.md) | **Power BI (M, DAX, TMDL, `.pbip`)** | Silent Direct Lake → DirectQuery fallback spike, VertiPaq dictionary bloat, and XMLA rollback |
| **06** | [`06_microsoft_fabric_production_story.md`](06_microsoft_fabric_production_story.md) | **Microsoft Fabric** | `F64` Capacity Unit (`CU`) interactive throttling storm, OneLake shortcut auth drift, and `V-Order` compaction |
| **07** | [`07_azure_synapse_production_story.md`](07_azure_synapse_production_story.md) | **Azure Synapse Analytics** | Dedicated SQL Pool `HASH` distribution skew (`tempdb` spill) and dual-run parity cutover to Databricks/Fabric |

### Canonical Architecture Whiteboards

All diagrams live in the monorepo's single canonical whiteboard directory (`../assets/whiteboards/`):

* [Zero Trust Lakehouse Security Architecture](../assets/whiteboards/zero_trust_lakehouse_security_architecture.webp) — Private Link, Entra ID Managed Identities, Unity Catalog, and Key Vault boundaries.
* [Lakehouse CI/CD Promotion Lifecycle Architecture](../assets/whiteboards/lakehouse_cicd_promotion_lifecycle_architecture.webp) — Build-once `DEV` → `UAT` → `PROD` promotion and OIDC federation.
* [Lakehouse BCDR Failover Architecture](../assets/whiteboards/lakehouse_bcdr_failover_architecture.webp) — `RA-GZRS` replication, `15 min` RPO / `1 hr` RTO failover topology.
* [Lakehouse FinOps Cost Optimization](../assets/whiteboards/lakehouse_finops_cost_optimization.webp) — Photon sizing, cluster auto-termination, and SKU governance.
* [ADF Hybrid Architecture](../assets/whiteboards/adf_hybrid_architecture.webp) — On-prem `SHIR` + Managed VNet IR ingestion topology.
* [SQL Server Query Engine Optimization](../assets/whiteboards/sql_server_query_engine_optimization.webp) — Query Store, parameter sniffing, and index/concurrency tuning.
* [Databricks Medallion Architecture](../assets/whiteboards/databricks_medallion_architecture.webp) — Unity Catalog Bronze/Silver/Gold Lakehouse flow.
* [Databricks Asset Bundles DevOps Pipeline](../assets/whiteboards/databricks_dabs_devops_pipeline.webp) — `databricks.yml` CI/CD validation and deployment.
* [Enterprise DevSecOps Scanner Pipeline](../assets/whiteboards/enterprise_devsecops_scanner_pipeline.webp) — Gitleaks, Checkov, and Trivy PR gates.
* [Microsoft Fabric OneLake & Direct Lake Architecture](../assets/whiteboards/fabric_onelake_direct_lake_architecture.webp) — OneLake shortcuts, `V-Order`, and Direct Lake column framing.
* [Power BI Direct Lake & VertiPaq](../assets/whiteboards/powerbi_direct_lake_vertipaq.webp) — VertiPaq memory framing and fallback prevention.
