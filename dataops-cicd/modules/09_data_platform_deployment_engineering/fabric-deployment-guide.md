# Enterprise Architecture Guide: Integrating Azure DevOps, GitHub Actions, Databricks DABs & Microsoft Fabric Deployment Pipelines

## 1. The Architectural Problem: Avoiding "Split-Brain" Lakehouse CI/CD

Modern Microsoft Azure data platforms frequently combine **Azure Databricks** (for heavy Spark ETL, Delta Live Tables, and ML engineering) with **Microsoft Fabric** (for OneLake Shortcuts, Fabric Warehouses, and Direct Lake Power BI Semantic Models). Without a deliberate CI/CD boundary, teams suffer from split-brain deployments:
- Databricks notebooks are deployed from Git via DABs, while Fabric items are edited manually inside the Fabric web portal.
- Power BI Semantic Models in `PROD` accidentally point back to `DEV` Lakehouse SQL Analytics Endpoints.
- Release approvals happen in two disconnected places (Azure DevOps and the Fabric Portal).

---

## 2. How the Four Systems Fit Together

| System | Primary Responsibility | Boundary & Handoff |
|---|---|---|
| **Azure DevOps (Primary Enterprise Control Plane)** | Source of Truth Git (`Azure Repos`), PR validation, Environment Approval Gates, ServiceNow CRQ checks, orchestrating Terraform + DABs + Fabric REST APIs | Owns **when** and **who** approves promotion to `TEST`, `STAGING`, and `PROD` |
| **GitHub Actions (Cross-Platform Equivalent)** | Same CI/CD orchestration pattern for GitHub-hosted teams using OIDC + `databricks/setup-cli` | Uses `reusable_dabs_deploy.yml` with GitHub Environments instead of Azure DevOps Environments |
| **Databricks Asset Bundles (DABs)** | Declarative IaC for Databricks notebooks, wheels, Lakeflow Jobs, DLT pipelines, and Model Serving endpoints (`databricks.yml`) | Owns `dev` / `staging` / `prod` workspace deployments via `databricks bundle deploy -t <target>` |
| **Microsoft Fabric Git + Deployment Pipelines** | Native workspace synchronization (`DEV` workspace <-> Git branch) and artifact promotion (`DEV -> TEST -> PROD`) with **Deployment Rules** | Owns internal Fabric item dependency ordering (Lakehouse -> Notebook -> Semantic Model -> Report) and connection rebinding |

---

## 3. Recommended Enterprise Integration Topology

### Pattern A: Hybrid Git + Fabric Deployment Pipelines (Recommended for Most Enterprises)
1. **Feature Branching (`feature/*` -> `main`)**:
   - Developers connect **personal/feature Fabric workspaces** to feature branches in Azure Repos (or GitHub) using **Fabric Git Integration** (supports both Azure DevOps and GitHub natively).
   - Once tested, changes are merged via Pull Request into `main`.
2. **Synchronize `DEV` Workspace**:
   - The shared **`Fabric DEV`** workspace is synced with `main` (via Fabric Git API `updateFromGit` triggered by Azure Pipelines on merge to `main`).
3. **Promote `DEV -> TEST -> PROD` via Fabric Deployment Pipelines API**:
   - Azure DevOps Environment approvals (`env-lakehouse-prod`) govern the release.
   - Once approved, the Azure DevOps pipeline calls `POST https://api.fabric.microsoft.com/v1/deploymentPipelines/{pipelineId}/deploy` using a **Service Principal / Entra WIF token**.
   - **Fabric Deployment Rules** automatically rewrite Lakehouse shortcuts, SQL connection strings, and parameter values for `TEST` and `PROD` during promotion.
4. **Lock `TEST` and `PROD` Workspaces**:
   - Direct Git write-back or manual UI edits in `TEST` and `PROD` are disabled via workspace RBAC (`Viewer` for engineers, `Contributor/Admin` strictly for the CI/CD Service Principal).

### Pattern B: Pure Git-Based Code-First Deployment (`fabric-cicd`)
For teams requiring 100% file-based GitOps without Fabric Deployment Pipelines (e.g., sovereign clouds or strict multi-region DR replication):
- Every workspace (`DEV`, `TEST`, `PROD`) syncs directly from Git branches or via Microsoft's open-source **`fabric-cicd`** Python library executed inside an Azure DevOps pipeline using `parameter.yml` find-and-replace rules.

---

## 4. Parameterization & OneLake Shortcut Rules

When Azure Databricks writes Gold Delta tables to ADLS Gen2 / Unity Catalog and Microsoft Fabric consumes them via **OneLake Shortcuts** in **Direct Lake** mode:
1. **Terraform / Bicep** provisions separate ADLS Gen2 storage accounts per environment (`stdatalakedev01`, `stdatalakeprod01`).
2. **DABs (`databricks.yml`)** parameterizes the target Unity Catalog (`dev_retail_lakehouse` -> `prod_retail_lakehouse`).
3. **Fabric Deployment Rules** (or `fabric-cicd` `parameter.yml`) automatically swap the OneLake Shortcut target URL / connection ID from `stdatalakedev01` to `stdatalakeprod01` when promoting `DEV -> TEST -> PROD`.

---

## 5. Official Documentation References

- [Microsoft Learn: Fabric CI/CD Workflow Options (Git Integration vs Deployment Pipelines)](https://learn.microsoft.com/fabric/cicd/manage-deployment)
- [Microsoft Learn: Deployment Rules in Fabric Deployment Pipelines](https://learn.microsoft.com/fabric/cicd/deployment-pipelines/create-rules)
- [Microsoft Learn: Fabric `updateFromGit` REST API](https://learn.microsoft.com/rest/api/fabric/core/git/update-from-git)
- [Databricks Docs: DABs CI/CD Best Practices](https://docs.databricks.com/aws/en/dev-tools/bundles/ci-cd)
