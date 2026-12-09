# Module 07 (Module G): Release Management, Approval Governance & Production Ops

> **Mastery Level**: `L3` Senior Engineer | **Domain**: Multi-Environment Promotion (`DEV → TEST → SIT → UAT → PROD`), Approvals & Checks, Separation of Duties, ServiceNow Change Management, Artifact Immutability, Blue-Green & Write-Audit-Publish (WAP)  
> **Primary Track**: Azure DevOps Environments, Resource Security Checks & Immutable Artifacts | **Secondary Track**: Cross-Platform Lakehouse & Airflow WAP Patterns

![Enterprise Lakehouse CI/CD Promotion & Governance Lifecycle](../../../assets/whiteboards/lakehouse_cicd_promotion_lifecycle_architecture.webp)
> *Architectural Blueprint: [Enterprise Lakehouse CI/CD Promotion & Governance Lifecycle](../../docs/whiteboard_diagrams/README.md#lakehouse-cicd-promotion-lifecycle).*

![Data Quality Observability & Write-Audit-Publish (WAP) Circuit Breaker Flow](../../../assets/whiteboards/data_quality_wap_quarantine_architecture.webp)
> *Architectural Blueprint: [Data Quality Observability & Write-Audit-Publish (WAP) Circuit Breaker Flow](../../docs/whiteboard_diagrams/README.md#data-quality-wap-quarantine).*

---

## 1. Enterprise Promotion Topology (`DEV → TEST → SIT → UAT → PROD`)

In regulated enterprises (banking, insurance, healthcare), code and infrastructure must never be rebuilt per environment. Instead, a single immutable artifact is compiled once in CI and promoted deterministically across five isolated environments, each governed by **Azure DevOps Environment Approvals and Checks**:

```mermaid
flowchart TB
    CI["CI Build Stage<br/>Immutable Artifact +<br/>SBOM + SHA256"] --> DEV["DEV Auto-Deploy on main"]
    DEV --> TEST["TEST Automated<br/>Validation + Smoke"]
    TEST --> SIT["SIT Integration +<br/>Exclusive Lock"]
    SIT -->|"QA / Business<br/>Sign-Off"| UAT["UAT Business Acceptance<br/>+ Branch Control"]
    UAT -->|"2-Person Approval +<br/>ServiceNow CRQ +<br/>Business Hours + Lock"| PROD["PROD Blue-Green Swap +<br/>Smoke Test"]
```

---

## 2. CRITICAL: YAML Conditions vs. Azure DevOps UI Resource Checks

> [!IMPORTANT]
> **A YAML `condition:` alone NEVER provides production approval or security isolation.**  
> Anyone with write access to a branch can edit `azure-pipelines.yml` and remove `condition: eq(variables['Build.SourceBranch'], 'refs/heads/main')`. Real security boundaries live on **Protected Resources** in the Azure DevOps UI (`Environments`, `Service Connections`, `Variable Groups`, `Secure Files`, `Agent Pools`, and `Repositories`), which **pipelines cannot bypass even if YAML is modified**.

### Responsibility Boundary Matrix

| Security / Governance Layer | Configured Where? | What It Controls | Can Developer YAML Bypass It? |
|---|---|---|---|
| **YAML `condition:` / `parameters:`** | `azure-pipelines.yml` | Execution flow, skipping optional stages, compile-time template expansion | **Yes** (editable in feature branch) |
| **Repository Branch Policies** | Project Settings → Repositories → `main` → Policies | Minimum reviewers (`>= 2`), prevent self-approval of PR, PR Build Validation, Work Item linking, Squash merge | **No** (enforced by Azure Repos server) |
| **Environment Approvals & Checks** | Pipelines → Environments → `<env>` → Approvals and checks | Manual Approvers, Separation of Duties (disallow approver = requester), Business Hours, Exclusive Lock, Invoke REST API (ServiceNow), Required Template | **No** (enforced by Azure Pipelines before `deployment:` job starts) |
| **Service Connection Security** | Project Settings → Service connections → `<sc>` → Security & Approvals | Which pipelines may use the WIF identity (`Grant access permission to all pipelines` = OFF), Branch Control (`refs/heads/main`), Approvals | **No** (token exchange rejected before job receives OIDC token) |
| **Variable Group & Secure File Auth** | Pipelines → Library → `<vg>` / Secure files → Pipeline permissions | Which pipelines can read Key Vault-linked secrets or signing certificates | **No** |
| **Agent Pool Permissions** | Project/Org Settings → Agent pools → `<pool>` → Security & Checks | Restricts `pool-ebdp-private-prod` (with Private Link access to Prod SQL/KV) strictly to approved `main` pipelines | **No** |

---

## 3. Complete Environment Governance Matrix (`DEV → PROD`)

| Control | DEV | TEST | SIT | UAT | PROD |
|---|---|---|---|---|---|
| **Branch restriction (`Branch control`)** | Documented (`main` + `feat/*` CI) | Documented (`main` preferred) | Documented (`refs/heads/main`) | Documented (`refs/heads/main`) | **Required** (`refs/heads/main` only on Env & Service Connection) |
| **Manual approval** | Optional (Auto-deploy) | Optional (Auto-deploy) | Defined (Integration Lead on demand) | **Required** (QA / Business Owner) | **Required** (2-person rule: Tech Lead + Release/CAB) |
| **Prevent self-approval (SoD)** | No | No | Recommended | **Required** | **Mandatory** (`Approvers cannot approve own runs`) |
| **Business approval / CAB** | No | No | Optional | **Required** (Business Sign-Off) | **As required / Mandatory** (CAB + ServiceNow CRQ) |
| **Business-hours check** | No | No | No | Optional | **Required** (Approved Maintenance Window) |
| **Exclusive lock (`Sequential`)** | Defined (optional) | Defined (optional) | **Required** | **Required** | **Required** (`lockBehavior: sequential` + Env Exclusive Lock check) |
| **Required template check** | Optional | Optional | Recommended | **Required** | **Required** (`extends:` central platform template) |
| **Smoke tests** | **Required** | **Required** | **Required** | **Required** | **Required** (7-point `verify-deployment.ps1`) |
| **Rollback plan** | Basic (re-run / revert) | **Required** | **Required** | **Required** | **Mandatory** (PITR + Forward-Fix + Slot Swap documented) |

---

## 4. Step-by-Step Azure DevOps UI Configuration Guide

Where screenshots are not present in Markdown, follow these exact Azure DevOps Services navigation paths:

1. **Configure Environment Approvals, Self-Approval Block, Business Hours, Exclusive Lock & Required Template**:
   - Navigate to **Pipelines → Environments → Select `ebdp-prod` → `⋮` (More actions) → Approvals and checks → `+`**.
   - Add **Approvals**: Select `grp-ebdp-prod-approvers` and `grp-ebdp-cab-approvers`. Under **Advanced**, **uncheck** *"Allow approvers to approve their own runs"* (enforces Separation of Duties).
   - Add **Branch control**: Set **Allowed branches** = `refs/heads/main`, check **Verify branch protection**.
   - Add **Business hours**: Set approved deployment window (e.g., Tue/Thu `01:00–05:00 UTC` or maintenance window).
   - Add **Exclusive lock**: Ensures only one release mutates `ebdp-prod` at any moment.
   - Add **Required template**: Point to central `PlatformEngineering/pipeline-templates` repository, `refs/tags/v2.x`, path `templates/stages/stage-deploy-environment.yml`.
   - Add **Invoke REST API**: Configure ServiceNow Change Management verification (see [`servicenow-change-integration.md`](./servicenow-change-integration.md)).
2. **Configure Service Connection Security**:
   - Navigate to **Project Settings → Service connections → `sc-ebdp-wif-prod` → `⋮` → Security**.
   - Under **Pipeline permissions**, click `⋮` → **Restrict permission** (never leave *"Open access"* enabled) and add only `azure-pipelines-master.yml`.
   - Under **Approvals and checks**, add **Branch control** (`refs/heads/main`) so even a compromised pipeline cannot exchange a `PROD` WIF token from a feature branch.
3. **Configure Variable Group, Secure File & Agent Pool Authorization**:
   - **Variable Groups**: **Pipelines → Library → `vg-ebdp-prod` → Pipeline permissions** → restrict to production pipeline only.
   - **Secure Files**: **Pipelines → Library → Secure files → `<cert/config>` → Pipeline permissions** → authorize per pipeline.
   - **Agent Pools**: **Project Settings → Agent pools → `pool-ebdp-private-prod` → Security** (`User` role for authorized pipelines only) + **Approvals and checks** (Branch control `refs/heads/main`).
4. **Configure Repository Branch Policies**:
   - **Repos → Branches → `main` → `⋮` → Branch policies** → Enable *Require a minimum number of reviewers (2)*, *Prohibit most recent pusher from approving*, *Check for linked work items*, *Check for comment resolution*, *Limit merge types (Squash merge)*, and *Build Validation* pointing to `PR_Validation`.

---

## 5. ServiceNow / ITSM Change Management Integration

See the dedicated architectural guide and REST specification in **[`servicenow-change-integration.md`](./servicenow-change-integration.md)** (which also clarifies **SM9** vs **ServiceNow / SNOW** terminology) and the upgraded pipeline in **[`release-promotion-pipeline.yml`](./release-promotion-pipeline.yml)**.

---

## 6. Immutable Pipeline Artifacts, Blue-Green & Write-Audit-Publish (WAP)

- **Pipeline Artifacts (`PublishPipelineArtifact@1` / `DownloadPipelineArtifact@2`)**: Packages compiled `.dacpac`, ADF `ARMTemplateForFactory.json`, Logic Apps zip packages, and CycloneDX SBOM + SHA256 checksums into an immutable bundle tied to `$(Build.BuildId)`.
- **Container Digest Pinning**: For AKS workloads, promote immutable `acr.azurecr.io/dataops-worker@sha256:...` digests rather than `:latest`.
- **Database Caution**: SQL Server DACPAC deployments are **not automatically reversible** via simple artifact re-run if destructive column drops occurred. Pair `SqlPackage /Action:DeployReport` review gates with Expand-and-Contract migrations (see [Module 02](../02_sql_server_database_devops/README.md)).
- **Blue-Green Slot Swaps**: Deploy Logic Apps Standard / Functions ZIP to `staging` slot, run health probe, execute `az logicapp deployment slot swap`, and revert automatically on post-swap failure.
- **Cross-Platform Write-Audit-Publish (WAP)**: Apply atomic branch/staging-table validation (`audit_quality_gate` -> `system.fast_forward` in Apache Iceberg, or Unity Catalog `SHALLOW CLONE`/`SWAP` + DLT expectations in Databricks) before exposing tables to downstream consumers.

---

## 7. Official Documentation References

- [Microsoft Learn: Define Approvals and Checks in Azure Pipelines](https://learn.microsoft.com/azure/devops/pipelines/process/approvals?view=azure-devops)
- [Microsoft Learn: Pipeline Security & Protected Resources](https://learn.microsoft.com/azure/devops/pipelines/security/resources?view=azure-devops)
- [Microsoft Learn: Deployment Jobs & Environments](https://learn.microsoft.com/azure/devops/pipelines/process/deployment-jobs?view=azure-devops)
- [Microsoft Learn: ServiceNow Change Management Integration](https://learn.microsoft.com/azure/devops/pipelines/release/approvals/servicenow?view=azure-devops)
- [Apache Iceberg Documentation: Branching and Tagging (WAP)](https://iceberg.apache.org/docs/latest/branching/)
