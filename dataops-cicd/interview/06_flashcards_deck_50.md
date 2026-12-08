# 🗂️ Enterprise Azure DevOps, DataOps & Platform Engineering — 50-Card Active Recall Deck

> **Coverage**: Azure DevOps YAML, SQL DACPAC (`SqlPackage`), Azure Data Factory, Logic Apps, Terraform (`azurerm`), Entra WIF, Key Vault, Private Networking, AKS, SRE, FinOps & Cross-Platform DataOps  
> **Usage**: Cover the answer, speak the concrete mechanism aloud in 20–30 seconds, and verify against the production rule.

---

## Part A: Azure DevOps YAML Pipelines & Release Governance (1–10)

### 1. What is the difference between `${{ }}`, `$( )`, and `$[ ]` in Azure Pipelines YAML?

**Answer:**  
`${{ expr }}` evaluates at **compile time** before YAML templates expand; `$(var)` expands at **macro runtime** right before each step executes; `$[ expr ]` evaluates dynamically at **runtime** (ideal for job/stage `condition:` and cross-job output variables).

---

### 2. Why should enterprise Azure Pipelines use `extends` templates instead of plain `template:` includes?

**Answer:**  
An `extends` template wraps the consumer pipeline inside a mandatory control-plane structure (security scans, artifact signing, approval environments), preventing application teams from deleting or bypassing compliance stages; enforced via **Required Template** checks on Environments and Service Connections.

---

### 3. What is the difference between a Microsoft-hosted agent and a self-hosted private VNet agent?

**Answer:**  
Microsoft-hosted agents are clean, ephemeral VMs managed by Microsoft with public internet routing; self-hosted agents run inside your private Azure VNet (VMSS or Container Apps Jobs) so pipelines can reach Private-Endpoint-protected Azure SQL, Storage, Key Vault, and ACR without exposing public IPs.

---

### 4. Why does `Build Once, Deploy Many` prohibit rebuilding `.sqlproj` or Terraform packages in UAT/PROD stages?

**Answer:**  
Rebuilding per environment introduces non-deterministic dependency drift and breaks cryptographic provenance; instead, CI publishes a single immutable Pipeline Artifact (`.dacpac`, compiled ADF ARM, `tfplan` or package zip) that CD promotes unchanged across `DEV` → `TEST` → `UAT` → `PROD`.

---

### 5. What does an `Exclusive Lock` check (`lockBehavior: sequential` vs `runLatest`) do on an Azure DevOps Environment?

**Answer:**  
It guarantees only one deployment runs against that environment at a time; `sequential` queues every run in order (critical for stateful DB/DACPAC releases), whereas `runLatest` cancels intermediate queued runs and deploys only the newest commit.

---

### 6. How do you pass an output variable from Stage A / Job A to Stage B in Azure Pipelines?

**Answer:**  
Emit `echo "##vso[task.setvariable variable=myVar;isOutput=true]val"` inside a named step, reference it across stages using `stageDependencies.StageA.JobA.outputs['StepName.myVar']`, and ensure Stage B lists `dependsOn: StageA`.

---

### 7. What is a Service Connection Branch Control check in Azure DevOps?

**Answer:**  
A security gate configured on a PROD Service Connection or Environment that permits pipeline execution **only** when the source run originates from allowed branches (e.g., `refs/heads/main`, `refs/heads/releases/*`), blocking feature branches from ever acquiring PROD tokens.

---

### 8. Why must Azure DevOps YAML pipelines pin third-party or template repositories to explicit tags or commit SHAs?

**Answer:**  
Floating branch references (`@main`) expose production pipelines to unreviewed upstream mutations or supply-chain tampering; pinning `ref: refs/tags/v2.1.0` ensures deterministic, auditable pipeline execution.

---

### 9. What happens when a YAML stage has `dependsOn: []` versus omitting `dependsOn`?

**Answer:**  
Omitting `dependsOn` makes the stage depend implicitly on the immediately preceding stage (sequential chain); setting `dependsOn: []` removes dependencies so the stage executes in **parallel** at pipeline start.

---

### 10. How do Deployment Jobs (`deployment:`) differ from standard `job:` definitions in Azure Pipelines?

**Answer:**  
`deployment:` jobs bind to an Azure DevOps **Environment** (enabling approvals, checks, deployment history traceability per commit/work item), automatically download pipeline artifacts unless `download: none` is set, and support `runOnce`, `rolling`, and `canary` strategies.

---

## Part B: SQL Server Database DevOps (`.sqlproj`, DACPAC & `SqlPackage`) (11–18)

### 11. What is inside a `.dacpac` file produced by compiling a `.sqlproj` project?

**Answer:**  
A `.dacpac` (Data-Tier Application Package) is a compressed archive containing `model.xml` (declarative representation of tables, views, stored procedures, schemas, and permissions), optional `predeploy.sql` / `postdeploy.sql` SQLCMD scripts, and `DacMetadata.xml`.

---

### 12. How does `SqlPackage /Action:Publish` apply schema changes compared to migration-based tools like Flyway?

**Answer:**  
`SqlPackage` is **state-based (declarative)**: it inspects the live target database schema, computes a diff graph against `model.xml`, and dynamically generates `ALTER`/`CREATE` T-SQL; Flyway is **migration-based (imperative)**, executing sequentially versioned SQL scripts tracked in a history table.

---

### 13. Why are DACPAC deployments NOT automatically reversible in production?

**Answer:**  
Deploying an older `.dacpac` generates a new forward diff against the current schema: if columns were dropped or data types narrowed, `BlockOnPossibleDataLoss=True` blocks the rollback, or `DropObjectsNotInSource=False` leaves newly added objects orphaned without restoring lost rows.

---

### 14. What is the Expand-and-Contract pattern for zero-downtime breaking SQL schema changes?

**Answer:**  
Split breaking changes across three releases: (1) **Expand** (add new column/table + dual-write trigger or proc), (2) **Migrate & Switch** (backfill data, deploy app/proc reading new column), (3) **Contract** (remove old column/trigger in a later release after validation).

---

### 15. Why must `Script.PreDeployment.sql` and `Script.PostDeployment.sql` always be written idempotently?

**Answer:**  
Pre- and post-deployment scripts are NOT parsed into the DACPAC model diff—they run unconditionally on **every** deployment; using `MERGE`, `IF NOT EXISTS`, or guard checks prevents duplicate seed rows or primary-key failures on re-runs.

---

### 16. What do `/p:BlockOnPossibleDataLoss=True` and `/p:DropObjectsNotInSource=False` protect against?

**Answer:**  
`BlockOnPossibleDataLoss=True` halts `SqlPackage` if a table rebuild, column drop, or narrowing cast could destroy rows; `DropObjectsNotInSource=False` prevents `SqlPackage` from deleting DBA-created indexes, users, or objects that exist in PROD but are absent from `.sqlproj`.

---

### 17. When should you generate a deployment script (`Action:Script` + `Action:DriftReport`) before running `Action:Publish`?

**Answer:**  
Before any high-risk PROD database release: `Action:Script` outputs the exact generated T-SQL DDL for DBA/automated review (checking for table rebuilds or schema locks), and `Action:DriftReport` reveals out-of-band manual changes made since the last DACPAC registration.

---

### 18. Why does `SqlPackage` fail with `SQL72014` or lock timeouts on large partitioned tables, and how do you mitigate it?

**Answer:**  
Adding a non-nullable column without a default or altering column order forces `SqlPackage` to create a temporary shadow table and copy all rows under a `SCH-M` lock; mitigate by adding nullable columns first, setting `CommandTimeout`, using `ONLINE = ON`, or deploying during maintenance windows.

---

## Part C: Azure Data Factory & Azure Logic Apps CI/CD (19–26)

### 19. How does Azure Data Factory Git mode (`collaboration` vs `adf_publish`) work in enterprise CI/CD?

**Answer:**  
Developers create feature branches and PR into the `collaboration` branch (`main`), storing atomic JSON files per pipeline/dataset; publishing compiles everything into monolithic `ARMTemplateForFactory.json` and `ARMTemplateParametersForFactory.json` artifacts for release to `TEST`/`UAT`/`PROD`.

---

### 20. Why do enterprise teams replace the portal "Publish" button with `@microsoft/azure-data-factory-utilities` in Azure Pipelines?

**Answer:**  
Running `npm run build validate` and `npm run build export` inside Azure Pipelines builds the ARM templates headlessly from `main` without requiring developers to have manual Publish permissions in DEV ADF or risking uncommitted portal drift.

---

### 21. Why must you stop active ADF triggers before ARM deployment and restart only the intended ones afterward?

**Answer:**  
ARM deployment fails with a conflict error if it attempts to update or delete an active (`Started`) trigger; the pre-deployment PowerShell script stops triggers, ARM updates definitions, and the post-deployment script restarts enabled triggers while deleting orphaned triggers absent from Git.

---

### 22. How does `arm-template-parameters-definition.json` control ADF CI/CD parameterization?

**Answer:**  
Placed in the root of the ADF Git folder, it overrides default ARM template parameter extraction—exposing custom properties (e.g., Linked Service base URLs, Key Vault secret names, Self-Hosted IR names, Global Parameters) per environment without editing generated ARM JSON manually.

---

### 23. What is the key CI/CD architectural difference between Azure Logic Apps Consumption and Logic Apps Standard?

**Answer:**  
**Consumption** runs multi-tenant serverless workflows defined inside ARM templates alongside separate `Microsoft.Web/connections` API connection resources; **Standard** runs on a single-tenant Azure Functions runtime where Terraform provisions the host and CI/CD deploys `workflow.json`, `connections.json`, and `host.json` as an app package.

---

### 24. How do you avoid hardcoding secrets or environment URLs in Logic Apps Standard `connections.json`?

**Answer:**  
Use `@appsetting('KEY_NAME')` expressions inside `connections.json` and `parameters.json`, and configure the underlying App Settings on the Logic App Standard resource to pull values via Key Vault references (`@Microsoft.KeyVault(SecretUri=...)`) or Managed Identity auth.

---

### 25. Why do Logic Apps Consumption API connections often fail with `Unauthenticated` after automated ARM deployment?

**Answer:**  
Some Consumption managed connectors (e.g., user-delegated OAuth connectors) require an interactive browser consent token that ARM cannot mint silently; fix by switching to **Service Principal / Managed Identity** authentication on supported connectors (SQL, Blob, Key Vault, Service Bus) or Logic Apps Standard.

---

### 26. What happens when an ADF ARM template exceeds Azure's 4 MB template size or 800-resource limit?

**Answer:**  
ARM deployment rejects the single `ARMTemplateForFactory.json`; remediate by switching to **Linked Templates** (`LinkedTemplates/` exported by `@microsoft/azure-data-factory-utilities`), staged into an Azure Storage SAS container during deployment, or splitting monolithic factories by domain.

---

## Part D: Terraform AzureRM & Infrastructure as Code (27–33)

### 27. How does Terraform `azurerm` remote state locking work in Azure Blob Storage?

**Answer:**  
During `terraform plan` and `apply`, Terraform acquires an **Azure Blob Storage lease** on the `.tfstate` blob (`use_azuread_auth = true` via Entra RBAC `Storage Blob Data Contributor`); concurrent runs block immediately until the lease is released, preventing state corruption.

---

### 28. Why should production Azure platforms split Terraform state by lifecycle blast radius instead of using one monolithic state?

**Answer:**  
A single state creates huge lock contention, slow `plan` refreshes, and catastrophic blast radius; splitting into `01-networking`, `02-shared-security`, and `03-data-workloads` isolates state locks, limits RBAC blast radius, and links outputs via `azurerm` data sources or `terraform_remote_state`.

---

### 29. Why are environment-specific `.tfvars` + separate state keys preferred over `terraform workspace` for PROD vs DEV?

**Answer:**  
Workspaces share identical backend config and credentials, making accidental cross-environment `apply` easier; separate backend keys (`dev/core.tfstate` vs `prod/core.tfstate`) backed by separate Entra Service Connections enforce hard subscription and RBAC isolation.

---

### 30. What does `lifecycle { prevent_destroy = true }` protect against in Terraform `azurerm`, and what is its limitation?

**Answer:**  
It causes Terraform to abort `plan`/`apply` with an error if a stateful resource (ADLS Gen2 Storage Account, Key Vault, Azure SQL Server) would be destroyed and recreated; however, it only guards Terraform runs—not someone deleting the resource file entirely or clicking Delete in the Azure Portal (which requires Azure Resource Locks).

---

### 31. How do you safely resolve a Terraform state lock stuck after a killed Azure DevOps agent?

**Answer:**  
Verify in Azure DevOps that no deployment job is actively running, inspect the Blob lease metadata in Azure Storage, and only then run `terraform force-unlock <LOCK_ID>` (or break the Blob lease via `az storage blob lease break`) followed by a `terraform plan` sanity check.

---

### 32. Compare Terraform (`azurerm`) vs Azure Bicep for enterprise Azure platform engineering.

**Answer:**  
**Bicep** is Azure-native with zero-day resource API coverage and no state file to manage (ARM stores deployment state), ideal for pure Azure teams; **Terraform** provides a unified multi-cloud/SaaS workflow (Azure + Databricks + GitHub + Azure DevOps providers) with explicit pre-apply diffing via `.tfstate`.

---

### 33. Why should `terraform plan` be saved as an immutable artifact (`-out=tfplan`) and applied in a separate gated stage?

**Answer:**  
Running `terraform apply -auto-approve` without a saved plan risks applying unexpected changes if upstream resources drifted between approval and execution; `terraform apply tfplan` guarantees **only** the exact approved diff executes.

---

## Part E: Entra ID WIF, Key Vault & Private Networking (34–40)

### 34. How does Entra Workload Identity Federation (WIF) eliminate secrets in Azure DevOps Service Connections?

**Answer:**  
Azure DevOps mints a short-lived signed OIDC JWT identifying the org, project, and service connection; Microsoft Entra ID validates the JWT against the App Registration/Managed Identity's **Federated Identity Credential** (`issuer` + `subject`) and issues a short-lived Azure AD access token—zero client secrets stored or rotated.

---

### 35. Compare Azure Key Vault **RBAC** (`Key Vault Secrets User`) versus legacy **Vault Access Policies**.

**Answer:**  
**Azure RBAC** unifies Key Vault permissions with standard Azure IAM, supports granular **per-secret/key/certificate** scope assignments and PIM/audit integration, whereas legacy Access Policies apply coarsely to the entire vault and lack scope-level inheritance.

---

### 36. Why do deployments to a Private-Endpoint-protected Key Vault or Azure SQL fail from Microsoft-hosted agents?

**Answer:**  
When `public_network_access_enabled = false`, the service rejects traffic from Microsoft-hosted public IPs and resolves via `privatelink.*` Private DNS Zones inside your VNet; deployments must route through **self-hosted agents** joined to a peered VNet with Private DNS resolution.

---

### 37. What is the difference between a System-Assigned and a User-Assigned Managed Identity for DataOps pipelines?

**Answer:**  
A **System-Assigned** identity is bound 1:1 to a single resource's lifecycle (deleted when the resource is deleted); a **User-Assigned** identity is a standalone Azure resource that can be pre-provisioned in Terraform, granted RBAC/SQL permissions *before* app deployment, and shared across blue-green slots or AKS pods.

---

### 38. How does Azure AKS Workload Identity work for pods accessing Key Vault or ADLS Gen2?

**Answer:**  
The AKS cluster exposes an OIDC Issuer URL; a Kubernetes `ServiceAccount` annotated with `azure.workload.identity/client-id` receives a projected JWT token, which the Azure Identity SDK exchanges via Entra Federated Identity Credentials for a short-lived Azure RBAC token—replacing deprecated `aad-pod-identity`.

---

### 39. Why is `Allow Azure services on the trusted services list` NOT equivalent to Private Endpoint isolation?

**Answer:**  
Enabling "Allow Azure services" permits traffic from *any* multi-tenant Azure subscription's PaaS service (e.g., another tenant's ADF or Logic App) over Microsoft's backbone unless constrained by resource-instance rules or Private Endpoints with `public_network_access_enabled = false`.

---

### 40. How do `gitleaks`, `checkov`, and `trivy` enforce Shift-Left security in Azure Pipelines PR validation?

**Answer:**  
`gitleaks` blocks commits containing leaked PATs, SAS tokens, or connection strings; `checkov` flags insecure Terraform/ARM/Bicep configurations (e.g., public storage blobs, missing TLS 1.2); `trivy` scans Dockerfiles, dependencies, and container images for CVEs before pushing to ACR.

---

## Part F: AKS, Databricks DABs, Fabric, SRE, FinOps & DataOps (41–50)

### 41. What is the difference between push-based Azure Pipelines `HelmDeploy` and pull-based GitOps (Flux v2 / ArgoCD) on AKS?

**Answer:**  
Push-based CI requires giving the pipeline cluster-admin credentials to mutate AKS directly; pull-based GitOps runs an in-cluster controller (Flux/ArgoCD) that continuously reconciles desired Helm/Kustomize manifests from Git, eliminating inbound cluster credentials and auto-healing drift.

---

### 42. How do Azure Databricks Asset Bundles (`databricks.yml`) and Microsoft Fabric Git Integration fit into Azure DevOps CI/CD?

**Answer:**  
**DABs** package Databricks notebooks, Lakeflow Jobs, DLT pipelines, and cluster specs as declarative YAML deployed via `databricks bundle deploy` using Entra Service Principal auth; **Fabric** syncs workspace items to Azure Repos Git (`main`) and promotes artifacts across Dev/Test/Prod via Fabric Deployment Pipelines REST APIs.

---

### 43. How do `PodDisruptionBudget` (PDB) and `HorizontalPodAutoscaler` (HPA) protect AKS data services during node upgrades?

**Answer:**  
`PDB` (`minAvailable` or `maxUnavailable`) blocks AKS node drains from evicting too many replicas simultaneously during patching; `HPA` scales pod replicas dynamically on CPU, memory, or custom KEDA queue depth metrics (e.g., Azure Service Bus / Event Hubs lag).

---

### 44. What causes `ExitCode 137` (`OOMKilled`) in AKS pods, and what is the first diagnostic step?

**Answer:**  
The Linux kernel OOM killer terminated the container because its memory usage exceeded the pod's `resources.limits.memory` (or node allocatable memory); run `kubectl describe pod <pod>` to confirm `Reason: OOMKilled` and inspect Azure Monitor Container Insights memory working-set trends before tuning limits/batch sizes.

---

### 45. Define SLI, SLO, and Error Budget in Platform SRE—and how do they govern release velocity?

**Answer:**  
**SLI** is the measured reliability indicator (e.g., % of Tier-1 ADF/SQL pipelines completing within SLA); **SLO** is the target threshold (e.g., `99.9%` over 28 days); **Error Budget** (`0.1%` allowed failure) governs releases—if exhausted, non-critical feature deployments pause until reliability fixes restore headroom.

---

### 46. What are the 4 DORA metrics, and how do you measure them honestly without Goodhart's Law gaming?

**Answer:**  
**Deployment Frequency**, **Lead Time for Changes**, **Change Failure Rate**, and **Time to Restore Service (MTTR)**; measure across real production merges/incidents (not trivial config commits or suppressed alerts) and pair delivery speed metrics with reliability/quality indicators.

---

### 47. What is the Write-Audit-Publish (WAP) pattern in Lakehouse & SQL platforms?

**Answer:**  
Ingest/transform data into an isolated staging branch, schema, or Delta table state (**Write**), execute automated schema, null, volume, and data-diff assertions (**Audit**), and atomically promote/swap or fast-forward the pointer to production consumers only if all checks pass (**Publish**).

---

### 48. What are the top FinOps cost levers in an Azure Data & DevOps platform?

**Answer:**  
Auto-terminating idle Databricks clusters + Serverless/Spot workers, right-sizing Azure SQL DTU/vCore tiers, tuning ADF Data Integration Units (DIUs) & Integration Runtime TTLs, choosing Consumption vs Standard Logic Apps by volume curve, capping Log Analytics verbose debug ingestion, and enforcing mandatory cost-center tags via Azure Policy.

---

### 49. How do RPO and RTO drive Azure BCDR architecture choices across SQL, ADLS Gen2, and Terraform state?

**Answer:**  
**RPO** (max tolerable data loss) dictates replication mode—e.g., Azure SQL Auto-Failover Groups and ADLS RA-GRS/GZRS for low-minute RPO; **RTO** (max tolerable downtime) dictates automated DNS/endpoint failover runbooks and pre-provisioned standby self-hosted agent pools in the paired Azure region.

---

### 50. What is the difference between Trunk-Based Development and GitFlow for enterprise Azure DevOps teams?

**Answer:**  
**Trunk-Based Development** uses short-lived feature branches merged daily into `main` behind PR validation, feature flags, and automated multi-stage releases (accelerating DORA lead time); **GitFlow** relies on long-lived `develop`/`release` branches that create merge hell and slow feedback loops in continuous delivery.

---
