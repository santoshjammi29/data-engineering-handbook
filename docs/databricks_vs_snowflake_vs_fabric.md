# Databricks vs. Snowflake vs. Microsoft Fabric — Architecture & FinOps Matrix

> **Executive Summary:** All three platforms have converged on **open Parquet + Iceberg/Delta storage** and **SaaS serverless compute**, yet they differ sharply in primary DNA: **Databricks** leads in Spark/AI/open lakehouse engineering, **Snowflake** leads in zero-ops ANSI SQL concurrency and clean multi-cloud elasticity, and **Microsoft Fabric** leads in unified Microsoft/Power BI (`Direct Lake`) enterprise consolidation.

## 1. End-to-End Platform Comparison Matrix

| Dimension | **Databricks Data Intelligence Platform** | **Snowflake AI Data Cloud** | **Microsoft Fabric** |
| :--- | :--- | :--- | :--- |
| **Core DNA** | Open Lakehouse built on Spark, **Photon** (C++), and **Delta Lake** / **Iceberg** | Elastic cloud **SQL Data Warehouse** expanding into Iceberg, Snowpark & streaming | Unified SaaS analytics suite combining **OneLake**, Spark, Warehouse, ADF & **Power BI** |
| **Storage & Open Format** | **Delta Lake** (default) + **UniForm** (Iceberg/Hudi metadata) stored in **your cloud account** (`S3`/`ADLS`/`GCS`) | Proprietary micro-partitions (default) OR **Apache Iceberg** tables (Snowflake-managed or external Polaris/Glue catalog) | **OneLake** (ADLS Gen2 SaaS) storing **Delta Parquet** with **V-Order** compression + cross-cloud **Shortcuts** |
| **Compute & Scaling** | **Serverless SQL Warehouses**, Classic/Serverless Jobs clusters, **Photon** vectorized engine | **Virtual Warehouses** (`XS`–`6XL`), multi-cluster autoscaling (`STANDARD`/`ECONOMY`), **Snowpark Container Services** | Shared **F-SKU Capacity Units (`CU`)** pooled across Spark, T-SQL Warehouse, Eventhouse & Power BI with **24h smoothing** |
| **Ingestion & Streaming** | **Auto Loader** (`cloud_files`), **Lakeflow Connect**, **Lakeflow Declarative Pipelines** (DLT), Spark Structured Streaming | **Snowpipe** (file event), **Snowpipe Streaming** (low-latency rows), **Dynamic Tables** (`TARGET_LAG`) | **Data Pipelines** (ADF Copy), **Dataflow Gen2** (Power Query), **Eventstream** (KQL/Eventhouse), **Database Mirroring** |
| **Programming & Transformations** | PySpark, Spark SQL, Scala, **Lakeflow SQL/Python**, dbt | Best-in-class ANSI SQL, **Snowpark** (Python/Java/Scala), **dbt-Snowflake**, Cortex SQL | PySpark Notebooks, T-SQL Warehouse, Power Query M, **dbt-Fabric** |
| **Governance & Catalog** | **Unity Catalog** (cross-workspace tables, volumes, ML models, lineage, ABAC, RLS/CLS, Open Source UC) | **Horizon Catalog** + **Apache Polaris** (Iceberg REST catalog), RBAC, Row Access Policies, Masking | **OneLake Catalog** + **Purview**, Workspace/Item roles, OneLake Data Access Roles, Warehouse **OLS/RLS/CLS** |
| **BI & Semantic Serving** | **AI/BI Dashboards**, **Databricks Genie**, Unity Catalog Metric Views, JDBC/BI connectors | **Snowsight**, **Cortex Analyst**, Streamlit in Snowflake, native BI connectors | Native **Power BI Direct Lake** (reads OneLake Delta directly into VertiPaq RAM without import refresh), **Copilot** |
| **AI & ML Ecosystem** | **MLflow**, **Mosaic AI** (Agent Framework, Vector Search, Model Serving, GPU clusters) | **Snowflake Cortex** (managed LLMs, Cortex Search, Document AI), Snowpark ML | Azure AI Foundry / OpenAI integration, Fabric MLflow experiments, Copilot in Fabric |
| **CI/CD & DevOps** | **Databricks Asset Bundles (`DABs`)** + Git Folders + Terraform | **Snowflake CLI (`snow`)**, Terraform provider, **Git Integration** / `EXECUTE IMMEDIATE FROM`, Schemachange / dbt | **Fabric Git Integration** + **Deployment Pipelines** (`Dev/Test/Prod`) + `fabric-cicd` / Terraform |
| **FinOps Billing Unit** | **DBU** (Databricks Units per second) + separate **Cloud VM & S3/ADLS** bill from AWS/Azure/GCP | **Snowflake Credits** (`1` credit/hr at `XS`, doubling per size) + pass-through cloud storage (`$23–$40/TB/mo`) | **Capacity SKU (`F2`–`F2048`)** flat hourly/reserved CU pool + OneLake storage (`~$23/TB/mo`) |

## 2. Architectural Trade-Off Diagram

```mermaid
flowchart TD
    Q{"Primary Organization Driver?"} -->|"Heavy PySpark, ML/AI, Multi-Cloud Open Delta/Iceberg"| DBX["Databricks (Unity Catalog + Photon + DABs)"]
    Q -->|"Zero-Ops ANSI SQL, High Concurrency, Fast Multi-Tenant BI"| SNF["Snowflake (Virtual Warehouses + Dynamic Tables + Horizon)"]
    Q -->|"Microsoft 365 / Power BI Shop, Direct Lake, Consolidated F-SKU"| FAB["Microsoft Fabric (OneLake + Shortcuts + Direct Lake)"]
```

## 3. Workload-by-Workload Selection Guide

| Scenario | Recommended Platform | Why |
| :--- | :--- | :--- |
| **Heavy unstructured/ML + custom Python/Spark + full cloud VPC ownership** | **Databricks** | Data never leaves your S3/ADLS buckets; Photon + Serverless + MLflow + GPU serving live in one Unity Catalog plane |
| **High-concurrency SQL analytics with minimal platform engineering headcount** | **Snowflake** | Sub-second warehouse spin-up, `AUTO_SUSPEND = 60`, multi-cluster concurrency scaling, and zero cluster-tuning overhead |
| **Enterprise Microsoft estate standardized on Power BI & Azure SQL/Cosmos** | **Microsoft Fabric** | **Direct Lake** eliminates Power BI import refresh pipelines while **Database Mirroring** + **Shortcuts** minimize ETL duplication |
| **Multi-Engine Lakehouse (read same tables from Spark, Trino, Snowflake & DuckDB)** | **Databricks UniForm / Apache Iceberg** | Store Parquet once in object storage with Iceberg metadata (`Polaris` / `Unity Catalog` / `Glue`) to avoid lock-in and egress duplication |

## 4. FinOps Pitfalls Unique to Each Platform

1. **Databricks:** Leaving interactive All-Purpose clusters idle (`2x–4x` higher DBU rate than Jobs Compute), forgetting Photon break-even checks on non-vectorizable Python UDFs, or failing to set `AUTO_TERMINATION`.
2. **Snowflake:** Setting `AUTO_SUSPEND` too high (e.g., `600s` instead of `60s` — remember each resume charges a 60s minimum), over-sizing warehouses (`XL` when `M` finishes in the same cache time), or leaving `SELECT *` micro-partition spills unclustered.
3. **Microsoft Fabric:** Ignoring **24-hour background CU smoothing** (a spiky Spark notebook or unoptimized Power Query staging Dataflow Gen2 causes interactive Power BI throttling hours later) or triggering accidental **Direct Lake -> DirectQuery fallback** via SQL Endpoint RLS/views.

## Cross-Links

- [40 Essential Data Engineering Terms](40_data_engineering_terms.md)
- [DP-700 Microsoft Fabric Exam Mapping](../databricks/azure-reference/dp700_exam_mapping.md)
- [Databricks Free Edition Quickstart](../databricks/docs/databricks_free_edition_e2e_quickstart.md)
- [OBT vs. Star Schema vs. Data Vault 2.0](../data-system-design/docs/obt_vs_star_schema_vs_data_vault.md)
- [ClickHouse OLAP Internals & DuckDB Comparison](../sql/docs/clickhouse_olap_internals_and_duckdb_comparison.md)
