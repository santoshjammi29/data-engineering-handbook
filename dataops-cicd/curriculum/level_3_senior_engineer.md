# Level 3: Senior Engineer — Azure DevOps & Platform Engineering

> **Level**: `L3 (Senior Engineer)` | **Target Roles**: Senior Azure DevOps Engineer, Senior Cloud Platform Engineer, Senior DataOps Engineer  
> **Topics Covered**: 12 Senior-Level Topics (each strictly implementing the 11-section contract: Definition, Why It Matters, Architecture, Technical Mechanics, Practical Implementation, Production Considerations, Common Failure Scenarios, Troubleshooting, Interview Questions, Official Documentation References, Prerequisites & Related Topics)

---

## Table of Contents
1. [Enterprise CI/CD Architecture](#1-enterprise-cicd-architecture)
2. [Reusable Pipeline Frameworks](#2-reusable-pipeline-frameworks)
3. [Deployment Governance](#3-deployment-governance)
4. [Advanced Database Deployment Strategies](#4-advanced-database-deployment-strategies)
5. [Terraform Modules and Remote State](#5-terraform-modules-and-remote-state)
6. [Azure Networking](#6-azure-networking)
7. [Managed Identities and Workload Identity Federation](#7-managed-identities-and-workload-identity-federation)
8. [Key Vault Integration](#8-key-vault-integration)
9. [Deployment Security](#9-deployment-security)
10. [Monitoring and Observability](#10-monitoring-and-observability)
11. [Incident Management](#11-incident-management)
12. [Docker and AKS](#12-docker-and-aks)

---

## 1. Enterprise CI/CD Architecture

### Definition
Enterprise CI/CD architecture is the end-to-end topology of source repositories, build validation gates, private VNet-injected pipeline agents (Managed DevOps Pools / AKS self-hosted scale sets), immutable artifact registries (Azure Artifacts, Azure Container Registry), and isolated deployment rings connecting developer commits to regulated production environments.

### Why It Matters
At enterprise scale, public Microsoft-hosted agents cannot reach private-endpoint Azure SQL Databases, internal ADLS Gen2 storage, or locked-down Key Vaults. Without a well-architected private CI/CD control plane, teams either punch dangerous `0.0.0.0/0` firewall holes or fall back to manual deployments.

### Architecture
```mermaid
flowchart TB
    Repo["Azure Repos (Protected<br/>main)"] -->|"PR / Merge"| AzDO["Azure Pipelines Control<br/>Plane"]
    AzDO -->|"Public / Stateless CI"| Hosted["Microsoft-Hosted Agents<br/>Lint, Build, SAST"]
    AzDO -->|"Private VNet<br/>Deployment"| Pool["Managed DevOps Pool /<br/>VMSS Inside Spoke VNet"]
    Hosted -->|"Push Artifacts"| ACR["ACR / Azure Artifacts<br/>(Private Endpoint)"]
    Pool -->|"Pull Immutable<br/>Artifact"| ACR
    Pool -->|"WIF OIDC + Private Link"| Prod["Private Azure Data<br/>Platform (SQL, ADF, Key<br/>Vault, AKS)"]
```

### Technical Mechanics
- **Split Control vs. Execution Planes**: Run stateless compilation, YAML linting, and unit tests on ephemeral Microsoft-hosted agents; run private-network deployments (`SqlPackage`, `terraform apply`, `helm upgrade`) on VNet-injected **Managed DevOps Pools** or containerized AKS agents.
- **Artifact Immutability**: Build and sign artifacts once during CI, push to Azure Artifacts / ACR with commit-SHA tags, and enforce digest-based promotion across DEV → TEST → UAT → PROD.
- **Blast Radius Isolation**: Separate Service Connections per environment (`sc-data-dev-wif`, `sc-data-prod-wif`) scoped strictly to their respective Resource Groups or Subscriptions.

### Practical Implementation
```yaml
# Split-pool enterprise pipeline routing CI to hosted pool and CD to private VNet pool
stages:
  - stage: CI_Build_And_Scan
    pool:
      vmImage: "ubuntu-latest"
    jobs:
      - job: BuildArtifacts
        steps:
          - bash: echo "Running SAST, SQL build, and Terraform validate"
            displayName: "Stateless CI checks"

  - stage: CD_Deploy_Private_PROD
    dependsOn: CI_Build_And_Scan
    pool:
      name: "mdp-banking-private-weu" # Managed DevOps Pool injected into Azure VNet
    jobs:
      - deployment: DeployPrivateResources
        environment: "data-platform-prod"
        strategy:
          runOnce:
            deploy:
              steps:
                - task: AzureCLI@2
                  displayName: "Verify private endpoint DNS resolution"
                  inputs:
                    azureSubscription: "sc-azure-data-prod-wif"
                    scriptType: "bash"
                    scriptLocation: "inlineScript"
                    inlineScript: |
                      set -euo pipefail
                      nslookup sql-banking-prod-weu.database.windows.net
```

### Production Considerations
- Ensure private agent subnets have Private DNS Resolver / Virtual Network Links to `privatelink.database.windows.net`, `privatelink.vaultcore.azure.net`, and `privatelink.dfs.core.windows.net`.
- Enforce **ephemeral stateless agents** (destroy/reimage VM or container after every single job) so cached tokens or temporary `.tfstate` files never persist between builds.

### Common Failure Scenarios
1. **Deployment timeout against Azure SQL or Key Vault** because private agents lack Private DNS zone link and resolve public IPs blocked by firewall rules.
2. **Stateful agent disk exhaustion** on legacy long-lived VMs when `$(Pipeline.Workspace)` and Docker build caches are never pruned.

### Troubleshooting
```bash
# Diagnose private endpoint resolution and TCP connectivity from an agent step
getent hosts sql-banking-prod-weu.database.windows.net
nc -vz sql-banking-prod-weu.database.windows.net 1433
```

### Interview Questions
- **Q**: Why do enterprises adopt Azure Managed DevOps Pools or VMSS ephemeral agents over persistent self-hosted VMs?  
  **A**: Ephemeral pools reimage after every job—eliminating cross-build state contamination, secret leakage on local disk, and manual OS patching—while still providing VNet injection for private endpoint connectivity.

### Official Documentation References
- [Microsoft Managed DevOps Pools](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/overview)
- [Azure Pipelines Agents Architecture](https://learn.microsoft.com/en-us/azure/devops/pipelines/agents/agents)

### Prerequisites and Related Topics
- **Prerequisites**: [Multi-Stage Pipelines](level_2_practitioner.md#3-multi-stage-pipelines), [Azure Resource Fundamentals](level_1_foundations.md#6-azure-resource-fundamentals)
- **Related Topics**: [Azure Networking](#6-azure-networking), [Reusable Pipeline Frameworks](#2-reusable-pipeline-frameworks)

---

## 2. Reusable Pipeline Frameworks

### Definition
A reusable pipeline framework is a centrally maintained, semantically versioned library of `extends:` outer pipelines and composable stage/job/step templates that standardize build, security scanning, Terraform, DACPAC, ADF, and deployment telemetry across dozens of engineering squads.

### Why It Matters
Copying 300-line YAML files across 40 microservices or data pipelines leads to severe entropy—every team invents different naming conventions, omits security scanners, or skips `BlockOnPossibleDataLoss`. A central framework turns compliance into a one-line `extends:` consumption experience.

### Architecture
```mermaid
flowchart TD
    Core["Central Repo:<br/>platform-pipeline-templates<br/>(v3.2.0)"] --> Ext["extends/enterprise-data-platform.yml"]
    Ext --> S1["Mandatory CI: Secret<br/>Scan + Trivy + Lint"]
    Ext --> S2["Domain Hook: ${{<br/>parameters.buildSteps }}"]
    Ext --> S3["Standardized Promotion:<br/>DEV → TEST → UAT → PROD"]
    AppA["Domain A: Payments DWH"] -->|"extends @templates (v3.2.0)"| Ext
    AppB["Domain B: Fraud ADF"] -->|"extends @templates (v3.2.0)"| Ext
```

### Technical Mechanics
- **Inversion of Control (`extends:`)**: The central template owns `stages:` and injects mandatory security tasks (`CredScan` / Gitleaks, Trivy, `Checkov`) before and after domain-supplied `stepList` hooks.
- **`templateContext`**: Passes metadata cleanly without polluting user-facing parameter schemas.
- **Schema Enforcement**: Typed `parameters:` (`object`, `stepList`, `boolean`, `values:`) reject invalid caller configurations at YAML compile time before consuming agent minutes.
- **Required Template Checks**: Configured on Production Service Connections and Environments in Azure DevOps so any pipeline lacking `extends: extends/enterprise-data-platform.yml@templates` is blocked at runtime by Azure DevOps itself.

### Practical Implementation
```yaml
# Central Template: extends/standard-deploy-framework.yml
parameters:
  - name: serviceConnectionProd
    type: string
  - name: deploySteps
    type: stepList
    default: []

stages:
  - stage: Security_Compliance_Gate
    displayName: "Mandatory Security & Compliance Gate"
    jobs:
      - job: StaticChecks
        steps:
          - bash: |
              set -euo pipefail
              echo "Running mandatory secret & IaC policy scan..."
            displayName: "Mandatory Policy Scan"

  - stage: Deploy_Production
    dependsOn: Security_Compliance_Gate
    jobs:
      - deployment: ProdDeploy
        environment: "enterprise-prod"
        strategy:
          runOnce:
            deploy:
              steps:
                - ${{ parameters.deploySteps }}
                - task: AzureCLI@2
                  displayName: "Record deployment marker"
                  inputs:
                    azureSubscription: "${{ parameters.serviceConnectionProd }}"
                    scriptType: "bash"
                    scriptLocation: "inlineScript"
                    inlineScript: echo "Deployment recorded for $(Build.BuildNumber)"
```

### Production Considerations
- Maintain a formal **changelog and deprecation policy** (`v3.x` major tags for breaking parameter changes, minor tags for backward-compatible additions).
- Provide an automated **template validation CI pipeline** in the central template repo that compiles mock caller pipelines on every PR to prevent breaking downstream consumers.

### Common Failure Scenarios
1. **Caller attempts to pass `variables:` overrides inside `stepList`** to disable mandatory checks; mitigate by keeping `extends:` stages locked and enforcing Azure DevOps **Required Template** checks.
2. **Version sprawl**: Half the organization pinned to `v1.0.0` with deprecated task versions (`Node10` EOL agents) while others are on `v3.2.0`.

### Troubleshooting
- When a `Required template` check fails, verify exact repository name, branch/tag `ref`, and template file path in **Project Settings → Service Connections → Approvals and checks → Required template**.

### Interview Questions
- **Q**: How do you safely upgrade a central `extends:` pipeline template used by 50 repositories without breaking active production releases?  
  **A**: Tag releases semantically (`v3.1.0`, `v3.2.0`), run automated regression tests against reference caller pipelines in the template repo's CI, communicate migration windows, and let teams bump `ref: refs/tags/v3.2.0` via PR (or use floating minor tags `v3` only for strictly non-breaking patches).

### Official Documentation References
- [Required Template Check in Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals#required-template)
- [Template Expressions and `extends`](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/templates)

### Prerequisites and Related Topics
- **Prerequisites**: [YAML Templates](level_2_practitioner.md#2-yaml-templates)
- **Related Topics**: [Deployment Governance](#3-deployment-governance), [Centralized Pipeline Governance](level_4_architect_lead.md#4-centralized-pipeline-governance)

---

## 3. Deployment Governance

### Definition
Deployment governance is the enforceable set of automated policies, Environment Approvals and Checks, segregation-of-duties (SoD) controls, change-ticket integrations (ServiceNow/Jira), maintenance windows, and immutable audit trails that determine *who*, *what*, *when*, and *from which branch* code may enter TEST, UAT, and PROD.

### Why It Matters
In regulated industries (banking, healthcare, payments), auditors require cryptographic proof that no single engineer authored, approved, and deployed a schema or infrastructure change directly into production without peer review and change authorization.

### Architecture
```mermaid
flowchart TB
    PR["PR Peer Review (2<br/>Reviewers)"] --> Main["Protected main Branch"]
    Main --> Gate1["Check 1: Branch Control<br/>refs/heads/main only"]
    Gate1 --> Gate2["Check 2: Required<br/>Template<br/>Security Gate Present"]
    Gate2 --> Gate3["Check 3: Exclusive Lock<br/>Single Active PROD Run"]
    Gate3 --> Gate4["Check 4: Business Hours<br/>+ ServiceNow Change API<br/>Gate"]
    Gate4 --> Approver["Check 5: Independent<br/>Approver<br/>(Author Excluded)"]
    Approver --> Prod["PROD Deployment"]
```

### Technical Mechanics
- **Segregation of Duties (SoD)**: Configure Azure Repos branch policies (`Prohibit the most recent pusher from approving their own changes`) AND Environment Approvals (`Prevent approvers from approving their own runs`).
- **Automated Gate Checks**:
  - **Branch Control**: Restricts UAT/PROD deployments strictly to `refs/heads/main` or `refs/heads/release/*`.
  - **Exclusive Lock**: Serializes deployments (`Sequential` or `RunLatest`) to prevent race conditions.
  - **Invoke REST API / Azure Function**: Queries ServiceNow Change Management (`CHG0012345`) or verifies active incident freezes before proceeding.
  - **Business Hours**: Blocks routine PROD releases outside approved change windows (with emergency break-glass override path audited separately).

### Practical Implementation
```yaml
# Example: Automated Change-Ticket / Freeze-Window Validation Step + Environment Gate
parameters:
  - name: environmentName
    type: string
  - name: changeTicketId
    type: string
    default: ""

jobs:
  - deployment: GovernedProdRelease
    environment: "${{ parameters.environmentName }}"
    strategy:
      runOnce:
        deploy:
          steps:
            - bash: |
                set -euo pipefail
                if [[ "${{ parameters.environmentName }}" == "data-platform-prod" && -z "${{ parameters.changeTicketId }}" ]]; then
                  echo "##vso[task.logissue type=error]PROD deployments require a valid Change Ticket ID (e.g. CHG0012345)."
                  exit 1
                fi
                echo "Verified governance metadata for build $(Build.BuildNumber) at $(Build.SourceVersion)"
              displayName: "Validate Change Governance Metadata"
```

### Production Considerations
- Define a documented **Break-Glass Emergency Hotfix** process (e.g., `hotfix/*` branch allowed under elevated incident approval with mandatory post-incident audit trail) so teams never disable governance checks permanently during a SEV-1 outage.
- Retain pipeline logs and build artifacts for regulatory retention windows (typically 1–7 years exported via Azure DevOps Audit Streaming to Log Analytics / Sentinel).

### Common Failure Scenarios
1. **Self-hosted approval bypass**: A developer creates a new Environment without Approvals and deploys via a permissive Service Connection. Always apply checks on **both** the Environment and the Production Service Connection!
2. **Stalled release queue** when `Exclusive Lock` defaults to `RunLatest` vs `Sequential` unexpectedly cancels an intermediate database migration stage.

### Troubleshooting
- Export Azure DevOps Audit Logs (`Organization Settings → Auditing → Streams`) to trace who modified Environment checks, Service Connection permissions, or Variable Groups.

### Interview Questions
- **Q**: If an engineer edits `azure-pipelines.yml` in a feature branch to point `environment:` to an unguarded `temp-prod` environment, how do you stop them from reaching production Azure resources?  
  **A**: Place **Approvals, Branch Control, and Required Template** checks on the **Production Azure Service Connection** itself, not just the Environment. Even if a pipeline skips the Environment check, Azure DevOps blocks access to the Service Connection until all checks pass.

### Official Documentation References
- [Approvals and Checks in Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals)
- [Azure DevOps Auditing](https://learn.microsoft.com/en-us/azure/devops/organizations/audit/azure-devops-auditing)

### Prerequisites and Related Topics
- **Prerequisites**: [Multi-Stage Pipelines](level_2_practitioner.md#3-multi-stage-pipelines)
- **Related Topics**: [Deployment Security](#9-deployment-security), [Centralized Pipeline Governance](level_4_architect_lead.md#4-centralized-pipeline-governance)

---

## 4. Advanced Database Deployment Strategies

### Definition
Advanced database deployment strategies encompass zero-downtime schema evolution (**Expand-and-Contract**), large-table online indexing, pre-deployment drift auditing (`DriftReport`), schema-change gating (`DeployReport` XML parsing), and deterministic forward-fix / Point-in-Time Restore (PITR) recovery for enterprise SQL Server and Azure SQL databases.

### Why It Matters
State-based DACPAC deployments are **not automatically reversible**. A naive `ALTER TABLE ... ALTER COLUMN` or `DROP COLUMN` on a 500M-row banking ledger locks transactions, breaks live ADF/API consumers mid-rollout, and cannot be rolled back without data loss.

### Architecture
```mermaid
flowchart TB
    P1["Phase 1: Expand<br/>Add Nullable New Column<br/>+ Dual-Write<br/>Trigger/Proc"] --> P2["Phase 2: Backfill<br/>Batched Online Update<br/>(No Table Lock)"]
    P2 --> P3["Phase 3: Switch Readers<br/>Views / Procs Read New<br/>Column"]
    P3 --> P4["Phase 4: Contract (Later<br/>Release)<br/>Drop Legacy Column<br/>Safely"]
```

### Technical Mechanics
- **Expand-and-Contract Pattern**:
  1. **Expand**: Deploy `.dacpac` adding the new column as `NULL` (instant metadata-only operation in SQL Server) and updating stored procedures/views to dual-write.
  2. **Backfill**: Run chunked batch updates (`TOP (10000)` loop with `WAITFOR DELAY`) in a controlled job to avoid filling the transaction log (`tempdb` / log space exhaustion).
  3. **Switch**: Update downstream consumers to read the new column.
  4. **Contract**: After an observation window (e.g., 1–2 sprints), remove the old column in a clean release.
- **Automated `DeployReport.xml` Gate**: Parse `SqlPackage /Action:DeployReport` in CI/UAT to automatically block any release containing `Drop` operations on tables or `DataLoss` alerts unless explicitly overridden by a DBA-approved flag.
- **Rollback Strategy**: Never attempt to downgrade a schema by re-running an old `.dacpac` after destructive changes; either ship a **forward-fix `.dacpac`** or execute **Azure SQL PITR** to a new database and rename/swap.

### Practical Implementation
```sql
-- Expand-and-Contract Phase 1 & 2: Safe batched backfill pattern in Script.PostDeployment.sql
-- (Idempotent, avoids massive single-transaction log growth & table locks)
IF COL_LENGTH('dbo.Transactions', 'CurrencyIsoCode') IS NOT NULL
   AND EXISTS (SELECT 1 FROM dbo.Transactions WHERE CurrencyIsoCode IS NULL)
BEGIN
    DECLARE @RowsAffected INT = 1;
    WHILE @RowsAffected > 0
    BEGIN
        UPDATE TOP (5000) t
        SET t.CurrencyIsoCode = UPPER(LTRIM(RTRIM(t.LegacyCurrency)))
        FROM dbo.Transactions AS t
        WHERE t.CurrencyIsoCode IS NULL;

        SET @RowsAffected = @@ROWCOUNT;
        IF @RowsAffected > 0
            WAITFOR DELAY '00:00:00.200';
    END
END
```

### Production Considerations
- Always set `ONLINE = ON` (when on Azure SQL Hyperscale / Business Critical / Enterprise Edition) for large index builds so ETL reads/writes are not blocked.
- Avoid `sp_rename` surprises in SSDT by using **Refactor Logs (`.refactorlog`)** so `SqlPackage` emits `EXEC sp_rename` instead of `DROP` + `CREATE`!
- Enforce `BlockOnPossibleDataLoss=True` in UAT and PROD publish profiles at all times.

### Common Failure Scenarios
1. **Transaction log full (`Error 9002`)** during a single unbatched `UPDATE` in `Script.PostDeployment.sql` across 100M rows.
2. **Column rename treated as Drop + Create** because the engineer renamed the column directly in `.sql` without generating a `.refactorlog` entry.
3. **Lock escalation (`Sch-M` schema modification lock)** blocked behind a long-running Power BI read query, piling up a blocking chain across all app connections.

### Troubleshooting
```sql
-- Diagnose active blocking during a stalled SqlPackage deployment
SELECT
    r.session_id,
    r.blocking_session_id,
    r.wait_type,
    r.wait_time / 1000.0 AS wait_seconds,
    t.text AS sql_text
FROM sys.dm_exec_requests r
CROSS APPLY sys.dm_exec_sql_text(r.sql_handle) t
WHERE r.blocking_session_id <> 0 OR r.session_id IN (SELECT blocking_session_id FROM sys.dm_exec_requests);
```

### Interview Questions
- **Q**: Why does renaming a column in a `.sqlproj` table file sometimes cause `SqlPackage` to fail with a data-loss error instead of issuing `sp_rename`?  
  **A**: Because DACPAC is state-based, comparing old and new `model.xml` sees one column missing and a new column added unless a `.refactorlog` GUID entry explicitly records the rename intent. With `BlockOnPossibleDataLoss=True`, `SqlPackage` refuses to drop the old column.

### Official Documentation References
- [SqlPackage DriftReport and DeployReport](https://learn.microsoft.com/en-us/sql/tools/sqlpackage/sqlpackage-deploy-report)
- [Database Refactoring in SQL Projects](https://learn.microsoft.com/en-us/sql/ssdt/database-refactoring)

### Prerequisites and Related Topics
- **Prerequisites**: [DACPAC Deployment](level_2_practitioner.md#4-dacpac-deployment), [SqlPackage](level_2_practitioner.md#5-sqlpackage)
- **Related Topics**: [Module 02: SQL Server Database DevOps](../modules/02_sql_server_database_devops/README.md), [Runbook: Production Schema Migration Rollback Triage](../reference/runbooks/02_production_schema_migration_rollback_triage.md)

---

## 5. Terraform Modules and Remote State

### Definition
Enterprise Terraform architecture structures reusable Azure infrastructure into versioned, composable **Terraform Modules** (consuming `main.tf`, `variables.tf`, `outputs.tf`) backed by isolated **Azure Blob Storage remote state** per environment (`dev.tfstate`, `prod.tfstate`) with Azure Blob lease locking, soft delete, and Workload Identity Federation (OIDC) authentication.

### Why It Matters
Putting all DEV, UAT, and PROD resources inside a single flat Terraform state file creates a catastrophic blast radius where a typo in DEV can refresh or taint PROD resources, slows down `terraform plan` to 15+ minutes, and blocks parallel teams behind one state lock.

### Architecture
```mermaid
flowchart TB
    subgraph Caller["Environment Root Stack<br/>(infra/environments/prod)"]
        Root["main.tf + prod.tfvars + backend.hcl"]
    end
    Root -->|"Pinned ?ref=v1.3.0"| ModNet["Module: azure-networking"]
    Root -->|"Pinned ?ref=v2.0.1"| ModData["Module: adls-keyvault-sql"]
    Root -->|"use_oidc = true"| Blob["Azure Storage Remote<br/>Backend sttfstateprodweu<br/>/ tfstate/prod.tfstate<br/>(Blob Lease Lock +<br/>Versioning)"]
```

### Technical Mechanics
- **State Isolation Strategy**: Use separate backend state keys (or separate Storage Accounts in Non-Prod vs. Prod subscriptions) rather than Terraform CLI workspaces for PROD isolation—ensuring PROD state sits behind PROD RBAC boundaries.
- **Module Composition**: Keep child modules focused (`networking`, `data-lake`, `sql-server`, `monitoring`) and omit `provider` / `backend` blocks inside child modules.
- **Remote State Security**: Enable Storage Account **Blob Versioning**, **Soft Delete (30 days)**, **Infrastructure Encryption**, and `Storage Blob Data Contributor` RBAC scoped strictly to the pipeline's Entra Managed Identity (`use_azuread_auth = true` in backend config—no storage access keys!).

### Practical Implementation
```hcl
# backend.hcl (passed via terraform init -backend-config=environments/prod.backend.hcl)
resource_group_name  = "rg-platform-tfstate-prod-weu"
storage_account_name = "sttfstateprodweu01"
container_name       = "tfstate"
key                  = "banking-data-platform/prod.tfstate"
use_azuread_auth     = true
use_oidc             = true
```
```hcl
# Root module consuming versioned Git module
module "data_lake" {
  source = "git::https://dev.azure.com/myorg/Platform/_git/tf-modules//adls-gen2?ref=v2.1.0"

  environment         = var.environment
  resource_group_name = azurerm_resource_group.data.name
  location            = azurerm_resource_group.data.location
  enable_hns          = true
  private_subnet_id   = module.networking.private_endpoints_subnet_id
}
```

### Production Considerations
- Run **Terraform Drift Detection** on a scheduled nightly read-only pipeline (`terraform plan -detailed-exitcode`: exit `0` = clean, `1` = error, `2` = drift detected) and alert platform engineers on out-of-band Portal edits.
- Never share `terraform_remote_state` data sources excessively across teams; prefer explicit Azure data sources (`data "azurerm_subnet"`, `data "azurerm_key_vault"`) or Azure Resource IDs to decouple team blast radii.

### Common Failure Scenarios
1. **Stale Blob Lease Lock** after an agent crash or pipeline cancellation blocks all subsequent plans.
2. **State contains sensitive values in plaintext** (like SQL admin passwords or storage keys) because `azurerm` stores attributes inside `.tfstate` JSON.
3. **Destructive refactor** when moving resources into a module without adding `moved { from = ... to = ... }` blocks, causing Terraform to destroy and recreate production resources!

### Troubleshooting
```hcl
# Safe state refactoring without destroying live Azure resources (Terraform 1.1+)
moved {
  from = azurerm_storage_account.datalake
  to   = module.data_lake.azurerm_storage_account.this
}
```

### Interview Questions
- **Q**: Why do enterprise teams prefer separate backend state files (`key = "prod.tfstate"`) over Terraform Workspaces (`terraform workspace select prod`) for production isolation?  
  **A**: Workspaces share the same backend storage account and RBAC boundary; separate state configurations let you place DEV state in a Non-Prod subscription and PROD state in a hardened Prod subscription with distinct Entra ID permissions, backup policies, and approvals.

### Official Documentation References
- [Store Terraform State in Azure Storage](https://learn.microsoft.com/en-us/azure/developer/terraform/store-state-in-azure-storage)
- [Terraform `moved` Block Refactoring](https://developer.hashicorp.com/terraform/language/modules/develop/refactoring)

### Prerequisites and Related Topics
- **Prerequisites**: [Terraform Fundamentals](level_2_practitioner.md#8-terraform-fundamentals)
- **Related Topics**: [Infrastructure Lifecycle Management](level_4_architect_lead.md#5-infrastructure-lifecycle-management), [Module 05: Terraform Azure IaC](../modules/05_terraform_azure_iac/README.md)

---

## 6. Azure Networking

### Definition
Azure Networking for enterprise DevOps and data platforms covers **Hub-and-Spoke Virtual Networks (VNets)**, subnet segmentation, **Network Security Groups (NSGs)**, **Private Endpoints (Azure Private Link)**, **Private DNS Zones**, **User-Defined Routes (UDRs)** through Azure Firewall, and VNet-integrated CI/CD runners.

### Why It Matters
Enterprise security policies prohibit exposing Azure SQL Servers, ADLS Gen2, Key Vaults, or Databricks workspaces on public internet endpoints. If CI/CD engineers do not understand Private Link DNS resolution (`privatelink.*`), every deployment pipeline fails with `403 IpForbidden` or `Cannot open server requested by the login`.

### Architecture
```mermaid
flowchart TB
    Hub["Hub VNet<br/>Azure Firewall + Private<br/>DNS Resolver"] <-->|"VNet Peering"| Spoke["Spoke Data VNet<br/>(10.20.0.0/16)"]
    subgraph Spoke
        AgentSubnet["snet-devops-agents<br/>Managed DevOps Pool"]
        PESubnet["snet-private-endpoints<br/>SQL, ADLS, Key Vault,<br/>ACR"]
        VNetInt["snet-logicapp-integration<br/>Logic Apps Standard"]
    end
    AgentSubnet -->|"Private IP via<br/>Private DNS"| PESubnet
    VNetInt -->|"Private IP"| PESubnet
```

### Technical Mechanics
- **Private Endpoints & Private DNS**: Creating a Private Endpoint assigns a private IP from `snet-private-endpoints` to an Azure PaaS service and maps `privatelink.database.windows.net` (via CNAME chain from `*.database.windows.net`) to that private IP.
- **Public Network Access Disabled**: Once Private Endpoints and VNet-injected agents are active, set `public_network_access_enabled = false` on Key Vault, Storage, and Azure SQL.
- **VNet Integration vs. Private Endpoint**:
  - **Private Endpoint** = *Inbound* private traffic *to* a PaaS service (e.g., reaching Key Vault or SQL).
  - **VNet Integration** = *Outbound* private traffic *from* App Service / Logic Apps Standard / Managed DevOps Pool into your VNet.

### Practical Implementation
```hcl
# Terraform snippet: Private Endpoint + Private DNS Zone Group for Azure Key Vault
resource "azurerm_private_endpoint" "key_vault" {
  name                = "pe-kv-banking-${var.environment}-weu"
  location            = var.location
  resource_group_name = var.resource_group_name
  subnet_id           = var.private_endpoints_subnet_id

  private_service_connection {
    name                           = "psc-kv-banking"
    private_connection_resource_id = azurerm_key_vault.main.id
    subresource_names              = ["vault"]
    is_manual_connection           = false
  }

  private_dns_zone_group {
    name                 = "pdzg-keyvault"
    private_dns_zone_ids = [var.keyvault_private_dns_zone_id]
  }
}
```

### Production Considerations
- Disable `private_endpoint_network_policies` only as required by Azure (in modern `azurerm`, `private_endpoint_network_policies = "Disabled"` or `"NetworkSecurityGroupEnabled"`).
- Centralize **Private DNS Zones** in the Hub Connectivity subscription and link spoke VNets rather than letting every team create conflicting duplicate `privatelink.blob.core.windows.net` zones.
- Size subnets thoughtfully (`AzureFirewallSubnet` requires `/26`, `snet-private-endpoints` `/24` or `/25`, Databricks VNet-injected subnets `/26` or larger).

### Common Failure Scenarios
1. **Asymmetric / missing Private DNS Zone link**: Private Endpoint exists, but the CI/CD agent VNet is not linked to `privatelink.vaultcore.azure.net`, so DNS resolves the public IP and gets blocked (`403 Forbidden`).
2. **Subnet IP exhaustion** in AKS or Databricks clusters due to overly small `/27` or `/28` CIDR ranges.
3. **NSG or Firewall blocking Azure DevOps control plane egress** from self-hosted agent subnets (agents need outbound HTTPS `443` to `dev.azure.com` and Microsoft Entra endpoints).

### Troubleshooting
```bash
# Verify Private DNS resolution chain (CNAME -> privatelink -> 10.x.x.x)
dig +short kv-banking-prod-weu.vault.azure.net
# Expected:
# kv-banking-prod-weu.privatelink.vaultcore.azure.net.
# 10.20.4.12
```

### Interview Questions
- **Q**: What happens if you enable Private Endpoint on Azure Key Vault and set `publicNetworkAccess: Disabled`, but forget to link the Private DNS Zone to your pipeline agent's VNet?  
  **A**: DNS lookup inside the agent VNet resolves the Key Vault FQDN to its public Azure IP rather than the private endpoint IP. The request hits the public endpoint and fails immediately with `PublicNetworkAccess is disabled` / `403 Forbidden`.

### Official Documentation References
- [Azure Private Link and Private DNS Integration](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns)
- [Hub-Spoke Network Topology in Azure](https://learn.microsoft.com/en-us/azure/architecture/networking/architecture/hub-spoke)

### Prerequisites and Related Topics
- **Prerequisites**: [Azure Resource Fundamentals](level_1_foundations.md#6-azure-resource-fundamentals)
- **Related Topics**: [Enterprise CI/CD Architecture](#1-enterprise-cicd-architecture), [Multi-Subscription Azure Architecture](level_4_architect_lead.md#2-multi-subscription-azure-architecture)

---

## 7. Managed Identities and Workload Identity Federation

### Definition
**Managed Identities** (System-Assigned and User-Assigned) eliminate stored credentials inside Azure workloads (ADF, Logic Apps, AKS pods, VMs), while **Workload Identity Federation (WIF / OIDC)** lets external CI/CD runners (Azure DevOps Service Connections, GitHub Actions) exchange short-lived signed OIDC tokens for Microsoft Entra ID access tokens without storing any client secret or certificate.

### Why It Matters
Rotating expiring Service Principal client secrets across 50 Azure DevOps projects causes recurring production outages and high security risk if leaked. OIDC/WIF removes static secrets from CI/CD altogether.

### Architecture
```mermaid
sequenceDiagram
    participant AzDO as Azure<br/>Pipelines<br/>Job
    participant Entra as Microsoft<br/>Entra<br/>ID
    participant ARM as Azure ARM /<br/>Key<br/>Vault / SQL

    AzDO->>AzDO: Generate short-lived OIDC<br/>JWT<br/>(sub=sc://org/proj/sc-name)
    AzDO->>Entra: Exchange OIDC JWT for Entra<br/>Access<br/>Token
    Entra-->>AzDO: Verify Federated Identity<br/>Credential & issue Bearer<br/>Token
    AzDO->>ARM: Call ARM / SqlPackage /<br/>Terraform<br/>using short-lived Token
```

### Technical Mechanics
- **Workload Identity Federation (WIF)**: A User-Assigned Managed Identity (UAMI) or Entra App Registration configures a **Federated Identity Credential** trusting the OIDC issuer URL and exact subject claim.
- **Issuer Format Migration (2026–2027)**: New Azure public-cloud Azure DevOps WIF service connections use the **Microsoft Entra issuer** (`https://login.microsoftonline.com/<TENANT_ID>/v2.0`) and Entra-managed subject format (`<entra-prefix>/sc/<org-id>/<sc-id>`). The legacy Azure DevOps issuer (`https://vstoken.dev.azure.com/<AZDO_ORG_GUID>`, subject `sc://<org>/<project>/<sc-name>`) was deprecated July 1, 2026 and retires July 1, 2027—migrate existing connections in-place via Azure DevOps Project Settings.
- **Zero Secrets to Rotate**: The OIDC token expires in minutes; there is no password in Azure DevOps, Key Vault, or Git.
- **Least-Privilege Azure RBAC**: Grant the UAMI `Contributor` + `User Access Administrator` (scoped with ABAC conditions if creating role assignments) or dedicated roles (`Storage Blob Data Contributor`, `Key Vault Secrets User`) only on the target Resource Group/Subscription.

### Practical Implementation
```hcl
# Terraform: User-Assigned Managed Identity + Federated Identity Credential for Azure DevOps WIF
resource "azurerm_user_assigned_identity" "azdo_deploy" {
  name                = "uami-azdo-data-prod-weu"
  location            = var.location
  resource_group_name = var.resource_group_name
}

resource "azurerm_federated_identity_credential" "azdo_wif" {
  name                = "fic-azdo-data-prod"
  resource_group_name = var.resource_group_name
  parent_id           = azurerm_user_assigned_identity.azdo_deploy.id
  audience            = ["api://AzureADTokenExchange"]
  # Current Microsoft Entra issuer (use exact values shown in Azure DevOps Service Connection wizard)
  issuer              = "https://login.microsoftonline.com/<TENANT_ID>/v2.0"
  subject             = "<ENTRA_PREFIX>/sc/<AZDO_ORG_ID>/<SERVICE_CONNECTION_ID>"
  # Legacy issuer (deprecated Jul 2026, retires Jul 2027):
  # issuer            = "https://vstoken.dev.azure.com/<AZDO_ORG_GUID>"
  # subject           = "sc://<AZDO_ORG_NAME>/<PROJECT_NAME>/sc-azure-data-prod-wif"
}
```
```yaml
# Azure Pipelines: Terraform using OIDC WIF via AzureCLI@2 (addSpnToEnvironment: true)
- task: AzureCLI@2
  displayName: "Terraform Plan via OIDC WIF"
  inputs:
    azureSubscription: "sc-azure-data-prod-wif"
    scriptType: "bash"
    scriptLocation: "inlineScript"
    addSpnToEnvironment: true
    inlineScript: |
      set -euo pipefail
      export ARM_USE_OIDC=true
      export ARM_CLIENT_ID="${servicePrincipalId}"
      export ARM_OIDC_TOKEN="${idToken}"
      export ARM_TENANT_ID="${tenantId}"
      terraform init -backend-config=environments/prod.backend.hcl
      terraform plan -var-file=environments/prod.tfvars -out=tfplan
```

### Production Considerations
- Migrate all legacy `Service Principal (manual/automatic)` Azure DevOps Service Connections to **Workload identity federation** (Azure DevOps provides one-click conversion in Service Connection settings).
- Prefer **User-Assigned Managed Identities (UAMI)** over App Registrations for Azure DevOps WIF because UAMIs do not consume Entra App Registration quotas or trigger enterprise app-secret expiry scanners.

### Common Failure Scenarios
1. **`AADSTS700213: No matching federated identity record found`** caused by renaming an Azure DevOps Project or Service Connection after creating the Federated Identity Credential (changing the `subject` string).
2. **`ARM_USE_OIDC=true` missing** in Terraform step, causing `azurerm` to look for `ARM_CLIENT_SECRET` and fail.

### Troubleshooting
- Compare the `Issuer` and `Subject identifier` shown inside **Azure DevOps → Project Settings → Service connections → Edit** character-for-character against `az identity federated-credential list`.

### Interview Questions
- **Q**: How does Workload Identity Federation eliminate client secret rotation in Azure DevOps pipelines?  
  **A**: Instead of storing a static secret in Azure DevOps, the pipeline requests a signed short-lived OIDC JWT from Azure DevOps (`vstoken.dev.azure.com`) and exchanges it with Microsoft Entra ID against a pre-configured Federated Identity Credential matching the exact Service Connection `subject`, returning a short-lived Entra access token.

### Official Documentation References
- [Workload Identity Federation for Azure DevOps](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure#workload-identity-federation)
- [Managed Identities for Azure Resources](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview)

### Prerequisites and Related Topics
- **Prerequisites**: [Azure CLI and PowerShell](level_2_practitioner.md#9-azure-cli-and-powershell)
- **Related Topics**: [Key Vault Integration](#8-key-vault-integration), [Module 06: Azure Identity and Security](../modules/06_azure_identity_and_security/README.md)

---

## 8. Key Vault Integration

### Definition
Azure Key Vault integration centralizes secrets, TLS certificates, and encryption keys inside FIPS-validated HSM/software vaults accessed via **Azure RBAC permission model** (`Key Vault Secrets User`, `Key Vault Secrets Officer`), Private Endpoints, and runtime references (`AzureKeyVault@2`, Linked Variable Groups, `@Microsoft.KeyVault(SecretUri=...)`, and ADF Key Vault Linked Services).

### Why It Matters
Never store SQL passwords, API keys, or webhook tokens in Git, `.tfvars`, `parameters.json`, or plain-text pipeline variables. Proper Key Vault integration enforces audit logging, soft-delete/purge protection, secret rotation without redeploying code, and strict least-privilege RBAC.

### Architecture
```mermaid
flowchart TB
    KV["Azure Key Vault<br/>(RBAC Mode + Purge<br/>Protection)"] -->|"Linked Var Group /<br/>AzureKeyVault@2"| AzDO["Azure Pipelines Runtime"]
    KV -->|"Managed Identity"| ADF["Azure Data Factory<br/>Key Vault Linked Service"]
    KV -->|"Key Vault Reference"| Logic["Logic Apps Standard<br/>@Microsoft.KeyVault(...)"]
    KV -->|"CSI Secrets Store<br/>Driver"| AKS["AKS Pods"]
```

### Technical Mechanics
- **RBAC Model vs. Legacy Access Policies**: Always deploy new Key Vaults with `enable_rbac_authorization = true` so secret access is governed via Azure RBAC (`Key Vault Secrets User` at vault or individual secret scope!) rather than coarse vault-wide Access Policies.
- **Soft Delete & Purge Protection**: Mandatory for production vaults (`purge_protection_enabled = true`, 90-day retention) to survive accidental or malicious deletion.
- **Consumption Patterns**:
  - *Pipelines*: `AzureKeyVault@2` fetches secrets at runtime and automatically marks them secret (`***`) in logs.
  - *Logic Apps / App Service*: App settings use `@Microsoft.KeyVault(SecretUri=https://kv-banking-prod-weu.vault.azure.net/secrets/WebhookToken/)` (versionless URI enables automatic 24-hour rotation pickup!).
  - *AKS*: Secrets Store CSI Driver (`secrets-store.csi.k8s.io`) mounts secrets into pods via Workload Identity.

### Practical Implementation
```hcl
# Terraform: Production Azure Key Vault with RBAC + Purge Protection + Private Endpoint readiness
resource "azurerm_key_vault" "main" {
  name                        = "kv-banking-${var.environment}-weu"
  location                    = var.location
  resource_group_name         = var.resource_group_name
  tenant_id                   = data.azurerm_client_config.current.tenant_id
  sku_name                    = "standard"
  enable_rbac_authorization   = true
  soft_delete_retention_days  = 90
  purge_protection_enabled    = true
  public_network_access_enabled = var.environment == "prod" ? false : true
}
```
```yaml
# Fetch secret safely at pipeline runtime using AzureKeyVault@2
- task: AzureKeyVault@2
  displayName: "Fetch deployment secrets from Key Vault"
  inputs:
    azureSubscription: "sc-azure-data-prod-wif"
    KeyVaultName: "kv-banking-prod-weu"
    SecretsFilter: "EtlAlertWebhookUrl,PartnerSftpPassphrase"
    RunAsPreJob: false
```

### Production Considerations
- Enable **Diagnostic Settings** on Key Vault sending `AuditEvent` logs to Log Analytics so every secret read (`SecretGet`) by any Managed Identity or engineer is traceable.
- Use **versionless secret URIs** in Logic Apps/App Service Key Vault References so rotating a secret in Key Vault does not require redeploying infrastructure.

### Common Failure Scenarios
1. **`403 Forbidden (Caller is not authorized)`** when an engineer grants `Contributor` on the Resource Group but forgets data-plane RBAC (`Key Vault Secrets User`). Control-plane `Contributor` cannot read Key Vault secrets!
2. **Terraform fails to recreate a deleted Key Vault** with the same name because `soft_delete` holds the vault name for 90 days; must `recover` or purge (if non-prod).
3. **Private-endpoint Key Vault unreachable from `AzureKeyVault@2`** when running on Microsoft-hosted agents instead of VNet-injected agents.

### Troubleshooting
```bash
# Verify RBAC role assignments on Key Vault and check soft-deleted vaults
az role assignment list --scope $(az keyvault show -n kv-banking-prod-weu --query id -o tsv) --output table
az keyvault list-deleted --output table
```

### Interview Questions
- **Q**: Why doesn't having the `Owner` or `Contributor` RBAC role on a Key Vault allow a pipeline identity to read secrets?  
  **A**: `Owner` and `Contributor` are Azure Resource Manager **control-plane** roles (managing the vault resource itself). Reading secrets is a **data-plane** action requiring `Key Vault Secrets User` (in RBAC mode) or an Access Policy permission.

### Official Documentation References
- [Azure Key Vault RBAC Guide](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide)
- [Use Key Vault References in App Service and Logic Apps](https://learn.microsoft.com/en-us/azure/app-service/app-service-key-vault-references)

### Prerequisites and Related Topics
- **Prerequisites**: [Managed Identities and Workload Identity Federation](#7-managed-identities-and-workload-identity-federation)
- **Related Topics**: [Deployment Security](#9-deployment-security), [Module 06: Azure Identity and Security](../modules/06_azure_identity_and_security/README.md)

---

## 9. Deployment Security

### Definition
Deployment security embeds **DevSecOps** controls directly into the CI/CD pipeline lifecycle—combining pre-commit and PR **secret scanning** (Gitleaks), **IaC policy-as-code scanning** (Checkov/Trivy), **SAST/dependency auditing**, **container image vulnerability scanning & signing (Cosign)**, **SBOM generation**, and hardened pipeline execution settings.

### Why It Matters
A single leaked secret in Git history or a misconfigured Terraform module (`public_network_access_enabled = true` on a storage account) turns CI/CD automation into an automated vulnerability distribution engine.

### Architecture
```mermaid
flowchart TB
    Local["Developer Pre-Commit<br/>Gitleaks + TFLint +<br/>SQLFluff"] --> PR["PR Gate<br/>SAST + Checkov/Trivy IaC<br/>+ Dependency Audit"]
    PR --> Build["Build & Sign<br/>SBOM (Syft) + Cosign<br/>Container Signature"]
    Build --> Policy["Azure Policy Enforcement<br/>Deny Non-Compliant<br/>Deployments"]
    Policy --> Prod["Hardened Production<br/>Runtime"]
```

### Technical Mechanics
- **Shift-Left Scanning Layers**:
  1. **Secrets**: Pre-commit + CI `gitleaks` / Microsoft Security DevOps (`MicrosoftSecurityDevOps@1`) blocks PATs, SAS tokens, and private keys before merge.
  2. **IaC Misconfiguration**: `trivy config` or `checkov -d infra/terraform` enforces TLS 1.2+, Private Endpoints, encryption at rest, and purge protection before `terraform apply`.
  3. **Containers & Dependencies**: `trivy image` fails builds on `CRITICAL`/`HIGH` CVEs with available fixes; `pip-audit` / `dotnet list package --vulnerable` checks OSS dependencies.
- **Pipeline Hardening**: Disable `persistCredentials` when unnecessary, set **Limit job authorization scope to current project**, and block secret variable sharing on PRs from untrusted forks.

### Practical Implementation
```yaml
# Shift-left DevSecOps stage (Secret scan + Terraform Trivy scan)
- stage: DevSecOps_Scan
  displayName: "Security Scanning (Secrets + IaC)"
  jobs:
    - job: SecurityScanners
      pool:
        vmImage: "ubuntu-latest"
      steps:
        - bash: |
            set -euo pipefail
            # Run Trivy IaC config scan against Terraform directory
            docker run --rm -v "$(System.DefaultWorkingDirectory):/src" \
              aquasec/trivy:0.57.1 config \
              --exit-code 1 \
              --severity HIGH,CRITICAL \
              /src/infra/terraform
          displayName: "Trivy IaC Security Scan"
```

### Production Considerations
- Maintain an explicit, time-bound **exception/suppression file** (`.trivyignore` or `#checkov:skip=...` with Jira ticket & expiry reason) rather than disabling scanners globally when a legitimate risk acceptance is approved by InfoSec.
- Pair pipeline scanning with **Azure Policy (`Deny` / `AuditIfNotExists`)** at Management Group level so even manual or break-glass deployments cannot disable encryption or open public blob access.

### Common Failure Scenarios
1. **Alert fatigue**: Enabling `LOW`/`INFO` severity failures on day one causes teams to bypass the scanner; gate merges on `HIGH`/`CRITICAL` with actionable remediation first.
2. **Secret committed and deleted in next commit**: Secret still remains in Git history (`git log -p`) and must be **immediately rotated/revoked**, not merely amended.

### Troubleshooting
```bash
# Audit local repository history for accidental secrets using gitleaks
gitleaks detect --source . --verbose --redact
```

### Interview Questions
- **Q**: If an engineer accidentally pushes an Azure Storage SAS token in commit A and removes it in commit B, is the repository safe?  
  **A**: No. Git history preserves commit A permanently (and remote caches/clones may already have fetched it). You must immediately revoke/rotate the SAS token or storage key in Azure, and optionally purge history only after rotation.

### Official Documentation References
- [Microsoft Security DevOps Azure Pipelines Task](https://learn.microsoft.com/en-us/azure/defender-for-cloud/azure-devops-extension)
- [Secure Azure Pipelines Best Practices](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview)

### Prerequisites and Related Topics
- **Prerequisites**: [Key Vault Integration](#8-key-vault-integration)
- **Related Topics**: [Security Governance](level_4_architect_lead.md#10-security-governance), [Module 06: Azure Identity and Security](../modules/06_azure_identity_and_security/README.md), [Module 11: Enterprise DevSecOps & Quality Gates (SonarQube, Checkmarx One, Snyk, Gitleaks)](../modules/11_enterprise_devsecops_and_security_gates/README.md)

---

## 10. Monitoring and Observability

### Definition
Monitoring and observability in Azure DevOps & DataOps combine **Azure Monitor**, **Log Analytics Workspaces**, **Application Insights**, **Diagnostic Settings**, **Kusto Query Language (KQL)**, **Azure Monitor Workbooks**, and **Alert Action Groups** to correlate CI/CD deployment events with runtime telemetry (ADF pipeline runs, Logic Apps failures, SQL DTU/blocking, AKS container metrics).

### Why It Matters
"Pipeline succeeded" only proves the deployment API returned `200 OK`—not that downstream ETL pipelines are healthy, triggers are firing, or SQL queries aren't regressing. Unified observability closes the loop between release markers and production SLOs.

### Architecture
```mermaid
flowchart TB
    ADF["Azure Data Factory"] -->|"Diagnostic Logs"| LAW["Log Analytics Workspace"]
    SQL["Azure SQL Database"] -->|"Query Store +<br/>Metrics"| LAW
    Logic["Logic Apps Standard"] -->|"App Insights<br/>Telemetry"| LAW
    AKS["AKS Container Insights"] -->|"Prometheus / Logs"| LAW
    LAW -->|"KQL Scheduled Query<br/>Rules"| Alert["Azure Monitor Alerts<br/>Action Group → Logic App<br/>/ PagerDuty"]
    LAW --> Dash["Azure Workbooks &<br/>Grafana"]
```

### Technical Mechanics
- **Three Telemetry Pillars**:
  - **Metrics**: Near-real-time numeric time series (SQL CPU/DTU %, ADF failed runs count, AKS pod restarts).
  - **Logs**: Structured JSON events queried with **KQL** (`ADFPipelineRun`, `ADFActivityRun`, `AzureDiagnostics`, `AppExceptions`).
  - **Distributed Traces**: End-to-end correlation IDs across Logic Apps, Functions, and microservices in Application Insights.
- **Deployment Annotations**: Post release annotations to Application Insights or Log Analytics custom logs at the end of every PROD stage so latency spikes can be correlated immediately to a specific `Build.BuildNumber`.

### Practical Implementation
```kusto
// Verified KQL Query: Detect failed ADF pipeline runs in the last 24 hours with error details
ADFPipelineRun
| where TimeGenerated > ago(24h)
| where Status == "Failed"
| project TimeGenerated, DataFactoryName, PipelineName, RunId, FailureType, ErrorMessage
| order by TimeGenerated desc
```
```hcl
# Terraform: Route Azure Data Factory diagnostics to centralized Log Analytics Workspace
resource "azurerm_monitor_diagnostic_setting" "adf" {
  name                       = "diag-adf-to-law"
  target_resource_id         = azurerm_data_factory.main.id
  log_analytics_workspace_id = var.log_analytics_workspace_id

  enabled_log {
    category = "PipelineRuns"
  }
  enabled_log {
    category = "TriggerRuns"
  }
  enabled_log {
    category = "ActivityRuns"
  }
  metric {
    category = "AllMetrics"
  }
}
```

### Production Considerations
- Configure **Log Analytics daily cap alerts** and archive verbose non-prod/audit logs to Azure Storage after 30–90 days to prevent runaway ingestion bills.
- Implement **Alert-as-Code** in Terraform (`azurerm_monitor_scheduled_query_rules_alert_v2`, `azurerm_monitor_metric_alert`) so every new data domain deployed via CI/CD automatically provisions standardized SLO alerts.

### Common Failure Scenarios
1. **Silent ADF failures**: Diagnostics were never enabled on a newly provisioned Data Factory, leaving `ADFPipelineRun` empty during a SEV-1 outage.
2. **Alert fatigue**: Paging on-call engineers for transient single-retry API blips rather than sustained failures or SLA breaches.

### Troubleshooting
```bash
# Verify Diagnostic Settings exist on a production Data Factory
az monitor diagnostic-settings list \
  --resource "/subscriptions/<SUBSCRIPTION_ID>/resourceGroups/rg-data-prod-weu/providers/Microsoft.DataFactory/factories/adf-banking-prod-weu" \
  --output table
```

### Interview Questions
- **Q**: How do you eliminate alert fatigue while guaranteeing critical data pipeline failures still wake the on-call engineer?  
  **A**: Tier alerts by business impact: route transient retryable failures to Teams/ticketing queues (`Sev 3`), page only on persistent SLO breaches or terminal pipeline failures (`Sev 1/2`), use dynamic evaluation windows (`count > 2 in 15m`), and store all alert rules in Terraform for peer review.

### Official Documentation References
- [Monitor Azure Data Factory with Azure Monitor](https://learn.microsoft.com/en-us/azure/data-factory/monitor-using-azure-monitor)
- [Kusto Query Language (KQL) Overview](https://learn.microsoft.com/en-us/kusto/query/)

### Prerequisites and Related Topics
- **Prerequisites**: [Multi-Stage Pipelines](level_2_practitioner.md#3-multi-stage-pipelines), [ADF CI/CD](level_2_practitioner.md#6-adf-cicd)
- **Related Topics**: [Incident Management](#11-incident-management), [SRE and Reliability Engineering](level_4_architect_lead.md#8-sre-and-reliability-engineering)

---

## 11. Incident Management

### Definition
Incident management is the structured operational lifecycle—**Detection → Triage → Mitigation → Resolution → Blameless Post-Mortem**—for responding to production CI/CD, database, infrastructure, and pipeline outages with clear Incident Commander (IC) roles, pre-tested runbooks, and measurable MTTR reduction.

### Why It Matters
When a PROD DACPAC locks a core ledger table at 02:00 UTC or an ADF trigger stops firing before regulatory reporting cut-off, improvising commands under stress causes secondary data corruption. Runbook-driven incident response minimizes Mean Time to Recover (MTTR).

### Architecture
```mermaid
flowchart TB
    Detect["Alert Fired Azure<br/>Monitor / Logic App"] --> Page["Page On-Call<br/>Severity Classification<br/>(SEV-1..3)"]
    Page --> Triage["Triage via Runbook<br/>Isolate Blast Radius &<br/>Recent Deployments"]
    Triage --> Mitigate["Mitigate First<br/>Forward Fix / Rollback /<br/>Failover"]
    Mitigate --> Resolve["Verify Data & SLA Parity"]
    Resolve --> PostMortem["Blameless Post-Mortem<br/>Preventive Action Items<br/>in Backlog"]
```

### Technical Mechanics
- **Severity Tiers**:
  - `SEV-1` (Critical): Production data loss, broken regulatory feeds, or total platform unavailability; immediate war-room + 15-min stakeholder updates.
  - `SEV-2` (High): Degraded SLA, non-critical pipeline failure, or UAT environment blocked before go-live.
  - `SEV-3` (Medium): Transient warnings or DEV/TEST tooling issues handled in business hours.
- **Role Separation**: Separate **Incident Commander (IC)** (coordinates timeline and communications), **Ops/Technical Lead** (runs runbooks/queries), and **Comms Lead** (updates stakeholders) during `SEV-1` incidents.
- **Mitigate Before Root-Cause**: Restore service (restart SHIR, kill blocking query, rollback AKS deployment, or restore SQL PITR) before spending hours debugging root cause.

### Practical Implementation
```markdown
## Blameless Post-Mortem Template (Required within 48h of SEV-1/SEV-2)
- **Incident ID & Date**: INC-2026-0412 (Duration: 34 minutes)
- **Customer / Business Impact**: Delayed daily regulatory settlement report by 22 minutes
- **Triggering Change**: Build #20260412.4 (PR #418)
- **Timeline (UTC)**: Detection -> Triage -> Mitigation -> Verification
- **5 Whys Root Cause**: Missing `Expand-and-Contract` caused `Sch-M` lock during peak read window
- **Corrective Actions (Tracked in Azure Boards with Owners & Due Dates)**:
  1. Add automated `DeployReport` lock-risk lint check in CI
  2. Enforce PROD database deployment window outside 01:00–04:00 UTC settlement batch
```

### Production Considerations
- Store runbooks inside Git (`runbooks/`) right next to infrastructure and pipelines, and link each Azure Monitor alert directly to its matching runbook URL (`runbook_url` tag).
- Practice **Game Days** quarterly (simulate a locked Terraform state, failed DACPAC, or expired certificate in UAT) to verify runbooks actually work.
- For end-to-end **cross-service failure correlation** (`ADO → SQL → ADF → Databricks/Fabric → Power BI`) and all **20 Power BI production incident playbooks**, see [Module 13: Multi-Workload Production Support](../modules/13_enterprise_data_platform_production_support/README.md) and [Module 14: Power BI & Fabric Production Support](../modules/14_powerbi_fabric_cicd_and_production_support/powerbi-production-incidents.md).

### Common Failure Scenarios
1. **Blame culture**: Engineers hide near-misses or avoid automating risky fixes if post-mortems target individuals instead of systemic guardrails.
2. **Action items never completed**: Post-mortem documents sit in Confluence/Wiki without Azure Boards work items or sprint prioritization, causing the exact same outage 3 months later.

### Troubleshooting
- Always inspect the **last 3 pipeline deployments** and **Azure Activity Log** (`az monitor activity-log list`) in the first 5 minutes of triage—most production incidents correlate directly with a recent change.

### Interview Questions
- **Q**: Why do high-performing SRE teams separate the Incident Commander role from the engineer executing terminal commands during a `SEV-1` outage?  
  **A**: Cognitive overload causes errors. If the same engineer runs SQL diagnostics, answers Slack messages from executives, and tracks timelines, mistakes happen; isolating IC coordination lets the technical responder focus cleanly on safe mitigation.

### Official Documentation References
- [Azure Well-Architected Framework: Operational Excellence — Incident Response](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/incident-response)
- [Azure Monitor Activity Log](https://learn.microsoft.com/en-us/azure/azure-monitor/essentials/activity-log)

### Prerequisites and Related Topics
- **Prerequisites**: [Monitoring and Observability](#10-monitoring-and-observability)
- **Related Topics**: [SRE and Reliability Engineering](level_4_architect_lead.md#8-sre-and-reliability-engineering), [Runbook: IaC State Lock and Drift DR](../reference/runbooks/01_iac_state_lock_and_drift_disaster_recovery.md)

---

## 12. Docker and AKS

### Definition
**Docker** packages data processing workers, custom CI/CD build agents, APIs, and Spark/Airflow workloads into immutable OCI container images stored in **Azure Container Registry (ACR)**, while **Azure Kubernetes Service (AKS)** orchestrates those containers at scale using Helm charts, GitOps (Argo CD / Flux), Workload Identity, and Horizontal Pod Autoscaling.

### Why It Matters
When enterprise data platforms outgrow PaaS limits—needing custom Python/Rust ingestion workers, self-hosted DevOps agent pools, dbt runners, or Spark-on-Kubernetes—Docker + AKS delivers portable compute, strict resource isolation, and automated zero-downtime rolling upgrades.

### Architecture
```mermaid
flowchart TB
    Code["Dockerfile + Helm Chart"] -->|"CI Build + Trivy Scan"| ACR["Azure Container Registry<br/>(Private Endpoint +<br/>Digest)"]
    ACR -->|"GitOps Sync (Argo CD<br/>/ Flux)"| AKS["Azure Kubernetes Service<br/>(AKS)"]
    subgraph AKS
        Pod["Workload Pod<br/>(Non-Root + Resource<br/>Limits)"] -->|"Entra Workload<br/>Identity"| KV["Key Vault CSI / ADLS<br/>Gen2"]
    end
```

### Technical Mechanics
- **Multi-Stage Dockerfiles**: Compile dependencies in a builder stage and copy only runtime artifacts into a minimal non-root final image (`python:3.12-slim` or distroless) to slash CVE surface and image size.
- **AKS Security & Identity**:
  - **Microsoft Entra Workload Identity** maps a Kubernetes `ServiceAccount` via OIDC directly to a User-Assigned Managed Identity (replacing legacy `aad-pod-identity`).
  - **Private AKS Cluster + ACR `AcrPull`**: Nodes pull images privately without public registry exposure.
- **Helm & GitOps**: Package Kubernetes YAML with `values-dev.yaml` / `values-prod.yaml` and deploy via `HelmDeploy@0` or declarative GitOps (`Argo CD` / Flux v2).

### Practical Implementation
```dockerfile
# Hardened multi-stage Dockerfile for a Python DataOps worker
FROM python:3.12-slim AS builder
WORKDIR /build
COPY requirements.txt .
RUN pip wheel --no-cache-dir --wheel-dir /wheels -r requirements.txt

FROM python:3.12-slim
RUN useradd --create-home --uid 10001 appuser
WORKDIR /app
COPY --from=builder /wheels /wheels
RUN pip install --no-cache-dir /wheels/* && rm -rf /wheels
COPY --chown=appuser:appuser src/ ./src/
USER 10001
ENTRYPOINT ["python", "-m", "src.worker"]
```
```yaml
# Azure Pipelines build, scan, and push to ACR by immutable commit SHA
- task: Docker@2
  displayName: "Build and push image to ACR"
  inputs:
    command: "buildAndPush"
    containerRegistry: "sc-acr-banking-prod"
    repository: "dataops/ledger-validator"
    dockerfile: "Dockerfile"
    tags: |
      $(Build.SourceVersion)
      latest
```

### Production Considerations
- Always deploy to AKS using **immutable image digests or commit SHAs** (`image.tag: $(Build.SourceVersion)`), never `:latest` in production manifests.
- Define explicit `requests` and `limits` (CPU & memory), `livenessProbe` / `readinessProbe`, and `PodDisruptionBudget` (`minAvailable: 1`) on every production deployment.

### Common Failure Scenarios
1. **`OOMKilled` (Exit Code 137)** when Python/PyArrow workers process large files without streaming chunks and exceed container `resources.limits.memory`.
2. **`ImagePullBackOff`** because AKS `kubelet` identity lacks `AcrPull` RBAC on the Azure Container Registry.
3. **Node pool exhaustion** during peak batch scaling when cluster autoscaler max nodes or subnet IP capacity is reached.

### Troubleshooting
```bash
# Inspect failing AKS pod events, logs, and resource limits
kubectl get pods -n data-platform -o wide
kubectl describe pod <pod-name> -n data-platform
kubectl logs <pod-name> -n data-platform --previous
```

### Interview Questions
- **Q**: Why is deploying `:latest` tags to production AKS clusters considered an anti-pattern?  
  **A**: `:latest` is mutable—if a node scales out and pulls the tag later, different pods in the same ReplicaSet can run different code binaries, breaking reproducibility and making `kubectl rollout undo` ineffective. Always pin immutable commit-SHA tags or SHA-256 image digests.

### Official Documentation References
- [Azure Kubernetes Service (AKS) Baseline Architecture](https://learn.microsoft.com/en-us/azure/architecture/reference-architectures/containers/aks/baseline-aks)
- [Use Microsoft Entra Workload ID with AKS](https://learn.microsoft.com/en-us/azure/aks/workload-identity-overview)

### Prerequisites and Related Topics
- **Prerequisites**: [Azure Networking](#6-azure-networking), [Managed Identities and Workload Identity Federation](#7-managed-identities-and-workload-identity-federation)
- **Related Topics**: [Module 08: Containers and Platform Engineering](../modules/08_containers_and_platform_engineering/README.md), [Runbook: Kubernetes Node Memory Eviction and OOM Triage](../reference/runbooks/04_kubernetes_node_memory_eviction_and_oom_triage.md)
