# Module 09 (Module I): Data Platform Deployment Engineering (Databricks DABs & Microsoft Fabric)

> **Mastery Level**: `L3`–`L4` Senior Engineer / Platform Architect | **Domain**: Azure Databricks Asset Bundles (DABs), Microsoft Fabric Deployment Pipelines, Git Integration, dbt Slim CI & Data Observability  
> **Primary Track**: Azure DevOps + Databricks DABs + Microsoft Fabric | **Secondary Track**: GitHub Actions DABs & OpenLineage Telemetry  
> **Canonical Runnable Home**: Multi-environment DABs & Fabric deployment templates live in [`projects/enterprise-azure-data-platform-devops/`](../../projects/enterprise-azure-data-platform-devops/README.md).

![Databricks Asset Bundles (DABs) & Serverless CI/CD Architecture](../../../assets/whiteboards/databricks_dabs_devops_pipeline.webp)
> *Architectural Blueprint: [Databricks Asset Bundles (DABs) & Serverless CI/CD Architecture](../../docs/whiteboard_diagrams/README.md#databricks-dabs-devops-pipeline).*

![Microsoft Fabric Unified Architecture & OneLake](../../../assets/whiteboards/fabric_onelake_architecture.webp)
> *Architectural Blueprint: [Microsoft Fabric Unified Architecture & OneLake](../../docs/whiteboard_diagrams/README.md#fabric-onelake-architecture).*

---

## 1. Unified Lakehouse CI/CD Control Plane

Deploying a modern Azure Lakehouse requires coordinating three distinct asset planes:
1. **Infrastructure Plane (Terraform / Bicep — Module 05)**: Provisions workspaces, Unity Catalog metastores, ADLS Gen2 accounts, Private Endpoints, and Fabric Capacities.
2. **Data Engineering Compute Plane (Azure Databricks DABs)**: Packages notebooks, Python wheels, Lakeflow Jobs, and DLT/Lakeflow Declarative Pipelines declaratively into [`databricks.yml`](./databricks.yml) with per-environment `targets` (`dev`, `staging`, `prod`).
3. **Analytics & BI Serving Plane (Microsoft Fabric Git + Deployment Pipelines)**: Syncs Lakehouses, Warehouses, Data Pipelines, and Power BI Semantic Models across `DEV → TEST → PROD` workspaces using Fabric Git Integration and Deployment Rules (see [`fabric-deployment-guide.md`](./fabric-deployment-guide.md)).

```mermaid
flowchart TB
    Repo["Azure Repos / GitHub<br/>(Single Source of Truth)"] -->|"1. PR Validation"| CI["Azure DevOps CI<br/>(Ruff, Pytest, DABs<br/>Validate)"]
    CI -->|"2. Deploy DABs (WIF<br/>OIDC)"| DBX["Azure Databricks<br/>(Unity Catalog +<br/>Lakeflow Jobs)"]
    Repo -->|"3. Fabric Workspace<br/>Git Sync"| FabDev["Fabric DEV Workspace"]
    FabDev -->|"4. Fabric Deployment<br/>Pipeline API"| FabTest["Fabric TEST Workspace<br/>(Deployment Rules)"]
    FabTest -->|"5. Approval Gate"| FabProd["Fabric PROD Workspace<br/>(Direct Lake Semantic<br/>Models)"]
```

---

## 2. Anti-Pattern vs Production Standard

| Dimension | ❌ Anti-Pattern / Bad Practice | ✅ Production Standard / Good Practice | Operational Blast Radius |
|---|---|---|---|
| **Databricks Job Auth** | Production jobs running under an individual developer's personal user identity (`run_as: alice@contoso.com`) | **`run_as: service_principal_name`** backed by an Entra ID Service Principal with scoped Unity Catalog grants | Prevents job failures when employees change teams or leave |
| **Workspace State** | Manually editing Databricks Job JSON or Fabric Semantic Models directly in `PROD` UI | **DABs `mode: production`** (prefixes/locks unmanaged edits) + **Fabric Git-backed workspaces** with `PROD` locked to pipeline-only promotion | Eliminates undocumented hotfix drift between `UAT` and `PROD` |
| **Secret Auth to DABs** | Storing long-lived Databricks PATs (`dapi...`) inside Azure DevOps variable groups | Passwordless **Entra ID WIF token exchange** (`az account get-access-token --resource 2ff814a6-3304-4ab8-85cb-cd0e6f879c1d`) | Zero static Databricks PATs or client secrets |
| **Fabric Connections** | Hardcoding `DEV` Lakehouse/SQL server endpoints inside Power BI Semantic Models | **Fabric Deployment Rules** (parameter/data-source rules) automatically rebinding connections during `DEV → TEST → PROD` promotion | Guarantees `PROD` reports never accidentally read `DEV` tables |

---

## 3. Deliverables in This Module

1. **[`databricks.yml`](./databricks.yml)**: Production Databricks Asset Bundle defining variables (`catalog_name`, `sp_application_id`), a multi-task Lakeflow Job, a DLT pipeline resource, and isolated `dev`, `staging`, and `prod` targets.
2. **[`azure-pipelines-databricks-fabric.yml`](./azure-pipelines-databricks-fabric.yml)**: Multi-stage Azure DevOps YAML pipeline validating and deploying DABs via Entra WIF, then promoting Microsoft Fabric stages (`DEV → TEST → PROD`) via Fabric REST API.
3. **[`fabric-deployment-guide.md`](./fabric-deployment-guide.md)**: End-to-end architecture guide explaining how **Azure DevOps**, **GitHub Actions**, **DABs**, and **Fabric Deployment Pipelines** integrate cleanly without split-brain conflicts.

---

## 4. Data Observability Pillars & OpenLineage Telemetry

Deploying pipelines cleanly is only half the operational contract; platform teams must continuously verify post-deployment data health across **The Five Observability Pillars**:

1. **Freshness**: Is the data up-to-date according to consumer SLAs? (Tracked via Lakeflow Job completion timestamps, Delta commit timestamps, and Azure Monitor alerts).
2. **Volume**: Did the expected number of records arrive? (Anomaly detection comparing batch row counts against rolling 14-day historical baselines).
3. **Schema**: Have column names, types, or nullability changed unexpectedly? (Enforced via Unity Catalog schema evolution policies and dbt schema contracts).
4. **Quality**: Do values conform to business constraints and statistical distributions? (Enforced via DLT Expectations / Great Expectations / SQL assertions).
5. **Lineage**: Which downstream dashboards and machine learning models are impacted? (Captured automatically via **Unity Catalog System Tables**, **OpenLineage** events, and **Microsoft Purview** lineage scanning).

---

## 5. Verification & Troubleshooting Commands

```bash
# 1. Validate Databricks Asset Bundle syntax and target variable resolution
databricks bundle validate -t dev --var="sp_application_id=<DEV_SP_APP_ID>"

# 2. Preview exact remote state diff before deploying to PROD
databricks bundle plan -t prod --var="sp_application_id=<PROD_SP_APP_ID>"

# 3. Acquire short-lived Azure Databricks Entra token using Azure CLI (WIF session)
az account get-access-token \
  --resource 2ff814a6-3304-4ab8-85cb-cd0e6f879c1d \
  --query accessToken -o tsv
```

---

## 6. Official Documentation References

- [Databricks Docs: What are Databricks Asset Bundles?](https://docs.databricks.com/aws/en/dev-tools/bundles/)
- [Databricks Docs: Authentication with Microsoft Entra ID Service Principals](https://learn.microsoft.com/azure/databricks/dev-tools/auth/azure-service-principal)
- [Microsoft Learn: Microsoft Fabric Deployment Pipelines Overview](https://learn.microsoft.com/fabric/cicd/deployment-pipelines/intro-to-deployment-pipelines)
- [Microsoft Learn: Automate Fabric Deployment Pipelines with REST APIs](https://learn.microsoft.com/fabric/cicd/deployment-pipelines/pipeline-automation)

---

> *Last verified: `2026-12-02` · Tool versions aligned with [`versions.json`](../../versions.json) (`ubuntu-24.04`, `terraform 1.10.0`, `azurerm ~> 4.0`, `Microsoft.Build.Sql 2.4.0`, `SqlPackage 170.6.60`).*
