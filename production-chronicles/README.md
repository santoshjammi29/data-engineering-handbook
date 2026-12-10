# End-to-End Production Lifecycle Chronicles

> **Canonical Hub:** `data-engineering-handbook/production-chronicles/`  
> **Reference Scenario:** **FinScale Enterprise Data Platform** — a unified, multi-environment (`DEV` / `UAT` / `PROD`) financial payments and ledger modernization narrative spanning ingestion, relational/distributed compute, semantic BI, and DevSecOps automation.

---

## Why Production Chronicles? (vs. Rapid-Recall Q&A Banks)

| Asset | Purpose | Best Used For |
| :--- | :--- | :--- |
| [**90 Staff/Principal Talking Points**](../INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md) | High-density rapid recall across 10 sub-tracks (`TP-DBX-*`, `TP-AZ-*`, `TP-SPK-*`, `TP-SQL-*`, `TP-OPS-*`) | 10-minute warm-up, targeted concept drilling, checking exact engine flags |
| **Production Lifecycle Chronicles** *(this sub-track)* | Connected operational narratives tracing every tool from **Provisioning → Development → Testing → CI/CD → Security → Tuning → `SEV-1` Recovery** | 45–60 min Staff/Principal system design & war-story rounds where interviewers probe cross-tool seams |

All metrics, incidents, and operational baselines in these chapters are framed as the **FinScale Reference Architecture** so you can study authentic production failure modes and substitute your own domain numbers during interviews.

---

## End-to-End FinScale Flow

```mermaid
flowchart TB
    SQL["On-Prem / IaaS SQL Server<br/>(SSMS & T-SQL)"] -->|"SHIR + Watermark<br/>(Delta)"| ADF["Azure Data Factory<br/>(Managed VNet IR)"]
    SYN["Azure Synapse Analytics<br/>(Dedicated & Serverless)"] -.->|"Coexistence &<br/>Cutover"| DBX["Azure Databricks<br/>(Spark, PySpark,<br/>Unity Catalog)"]
    ADF -->|"Job parameters"| DBX
    DBX -->|"Delta + V-Order<br/>Tables"| FAB["Microsoft Fabric<br/>(OneLake Shortcuts)"]
    FAB -->|"Direct Lake"| PBI["Power BI<br/>(TMDL / DAX / .pbip)"]

```

Azure DevOps deploys through YAML pipelines with OIDC workload identity federation and DevSecOps checks.

| Target | Deployment mechanism |
| --- | --- |
| Azure Data Factory | ARM / JSON |
| Databricks | Bicep / DacPac / DABs |
| Fabric | fabric-cicd |
| Power BI | XMLA / PBIP |

---

## Directory Index

| Order | Document | Primary Stack | Core Focus |
| :--- | :--- | :--- | :--- |
| **00** | [`00_platform_spine_and_architecture.md`](00_platform_spine_and_architecture.md) | **FinScale Platform Spine** | Unified topology, `DEV`/`UAT`/`PROD` isolation, OIDC WIF, RPO/RTO & FinOps SLAs, seam contracts |
| **01** | [`01_adf_production_story.md`](01_adf_production_story.md) | **Azure Data Factory (ADF)** | Metadata-driven ingestion, SHIR + Managed VNet IR, tumbling windows, ARM CI/CD, dead-letter recovery |
| **02** | [`02_ssms_tsql_production_story.md`](02_ssms_tsql_production_story.md) | **SSMS & T-SQL** | OLTP/warehouse source modeling, parameter sniffing, Query Store, DacPac/SqlPackage CI/CD, masking |
| **03** | [`03_databricks_spark_python_story.md`](03_databricks_spark_python_story.md) | **Databricks (Spark, PySpark, Spark SQL, Python)** | Unity Catalog Medallion, Delta 3.2+ Liquid Clustering & DVs, AQE, DABs CI/CD, Executor OOM rescue |
| **04** | [`04_devops_yaml_cicd_story.md`](04_devops_yaml_cicd_story.md) | **Azure DevOps YAML (CI/CD & DevSecOps)** | Multi-stage templates, OIDC Workload Identity Federation, Gitleaks/Trivy/Checkov gates, rollback |
| **05** | [`05_powerbi_production_story.md`](05_powerbi_production_story.md) | **Power BI (M, DAX, TMDL, `.pbip`, XMLA)** | Star-schema semantic models, Direct Lake vs. Import, VertiPaq memory tuning, RLS/OLS, PBIR/TMDL Git flow |
| **06** | [`06_microsoft_fabric_production_story.md`](06_microsoft_fabric_production_story.md) | **Microsoft Fabric** | OneLake shortcuts, V-Order, Direct Lake framing & fallback guards, F-SKU CU smoothing/throttling, `fabric-cicd` |
| **07** | [`07_azure_synapse_production_story.md`](07_azure_synapse_production_story.md) | **Azure Synapse Analytics** | Dedicated SQL Pool CCI/distribution skew, DWU throttling, Serverless `OPENROWSET`, migration to Databricks/Fabric |

---

## Cross-Tool Seam Matrix

Senior and Principal interviews rarely fail on isolated syntax; they test the **handoff contracts** where one system meets the next.

| Upstream Producer | Downstream Consumer | Handoff Artifact / Protocol | Contract & Failure Guardrail |
| :--- | :--- | :--- | :--- |
| **SSMS / T-SQL** | **Azure Data Factory** | Watermark control table (`dbo.etl_watermark`), CDC / Change Tracking LSN, SQL Auth via Key Vault or Managed Identity | Keyset pagination (`>= @last_lsn`), `READ COMMITTED SNAPSHOT`, and schema drift pre-check before copy |
| **Azure Data Factory** | **Azure Databricks** | Databricks `Jobs Run Now` (`POST /api/2.1/jobs/run-now`) trigger passing `job_id`, `idempotency_token`, and `notebook_params` (`batch_id`, `source_table`, `landing_uri`, `window_start_utc`, `window_end_utc`) | Idempotent `idempotency_token` (`@pipeline().RunId`) + Managed Identity token + strict `timeoutInSeconds` & retry backoff |
| **Azure Synapse (Legacy)** | **Databricks / Fabric** | Dual-run reconciliation views, PolyBase/COPY exports to ADLS Gen2 Parquet/Delta, cutover parity assertions | Row-count + `SUM`/`HASHBYTES` reconciliation check before retiring Dedicated SQL Pool DWUs |
| **Azure Databricks** | **Microsoft Fabric** | ADLS Gen2 OneLake Shortcuts (`abfss://...`), Delta tables written with `V-Order` / Liquid Clustering and Unity Catalog ACLs | Avoid small files (`OPTIMIZE`), maintain Delta protocol compatibility, and enforce column/row governance at source |
| **Microsoft Fabric** | **Power BI** | Direct Lake semantic model framing Delta Parquet columns straight into VertiPaq memory (`@fabric/lakehouse`) | Guard against DirectQuery fallback triggers (complex SQL views, RLS rules without VNet/Direct Lake support, row limits) |
| **Azure DevOps YAML** | **All 6 Data Stacks** | Multi-stage YAML pipeline using OIDC WIF deploying Bicep, ARM (`ADF`), `.dacpac` (`SQL`), `DABs` (`Databricks`), `fabric-cicd` (`Fabric`), and `.pbip`/XMLA (`Power BI`) | Immutable artifact build once in CI, environment approvals in `UAT`/`PROD`, and automated post-deploy smoke checks |

---

## Interview Prep Drill Modes

Use these three structured drills depending on how much time you have before a loop:

1. **Mode A — 30-Minute Full System Walk (Staff/Principal Architecture Round)**
   * Read [`00_platform_spine_and_architecture.md`](00_platform_spine_and_architecture.md) and the **60-Second & 3-Minute Walkthroughs** at the top of Chapters `01`–`07`.
   * Practice narrating a single payment transaction from SQL Server → ADF → Databricks → Fabric OneLake → Power BI Direct Lake while calling out OIDC CI/CD and Zero-Trust network boundaries.
2. **Mode B — Deep-Dive Single-Stack Grill (60-Minute Technical Specialist Round)**
   * Pick the target stack chapter (`01`–`07`), trace **Stage 1 through Stage 6** line-by-line, and write out the **Stage 2 Bad-vs-Good** patterns from memory.
   * Close with the **Stage 8 Tough Interview Follow-Up Traps** to pressure-test edge cases (parameter sniffing, Deletion Vectors, Direct Lake fallback, F-SKU throttling, Dedicated Pool skew).
3. **Mode C — `SEV-1` Incident Defense (Behavioral + Troubleshooting Round)**
   * Jump directly to **Stage 7 — Production SEV-1 War Story** across all 7 chapters.
   * Drill the exact triage sequence: **Alert Symptom → Diagnostic Query/UI Check → Root Cause → Immediate Mitigation → Permanent Guardrail**.

---

## Canonical Whiteboard Visuals

All architecture diagrams live in the monorepo's single canonical whiteboard directory (`../assets/whiteboards/`) — never duplicated inside `production-chronicles/`.

| Visual | Linked Chapter(s) |
| :--- | :--- |
| [ADF Hybrid Architecture](../assets/whiteboards/adf_hybrid_architecture.webp) | Chapter `01` (ADF) |
| [SQL Server Query Engine Optimization](../assets/whiteboards/sql_server_query_engine_optimization.webp) | Chapter `02` (SSMS & T-SQL) |
| [Databricks Medallion Architecture](../assets/whiteboards/databricks_medallion_architecture.webp) | Chapter `03` (Databricks / Spark) |
| [Databricks Asset Bundles DevOps Pipeline](../assets/whiteboards/databricks_dabs_devops_pipeline.webp) | Chapters `03` & `04` (DABs & DevOps) |
| [Enterprise DevSecOps Scanner Pipeline](../assets/whiteboards/enterprise_devsecops_scanner_pipeline.webp) | Chapter `04` (Azure DevOps YAML) |
| [Power BI Direct Lake & VertiPaq](../assets/whiteboards/powerbi_direct_lake_vertipaq.webp) | Chapters `05` & `06` (Power BI & Fabric) |
| [Microsoft Fabric OneLake Architecture](../assets/whiteboards/fabric_onelake_architecture.webp) | Chapter `06` (Microsoft Fabric) |
| [Zero Trust Lakehouse Security Architecture](../assets/whiteboards/zero_trust_lakehouse_security_architecture.webp) | Chapters `00`–`07` (Cross-Platform Security) |
