# 🎓 Tier 3: DevOps Lead / Senior Platform Engineer — Enterprise Architecture, Private Networking, Security, AKS & SRE

> **Target Role**: DevOps Lead / Senior Platform & Reliability Engineer (`L3 → L4`)  
> **Core Coverage**: Centralized Pipeline Template Ecosystems, Private Endpoints & Private DNS Troubleshooting, Layered Terraform State Boundaries, DevSecOps Supply Chain (`gitleaks`/`checkov`/`trivy`/SARIF), Zero-Downtime SQL Online DDL, Azure Monitor KQL Observability, AKS Workload Identity/HPA/PDB/OOM Triage, Flux/ArgoCD GitOps, WAP & Blue-Green, Coordinated Multi-Workload Rollback, Databricks DABs + Microsoft Fabric, Ephemeral Self-Hosted Agents, and SEV-1 Incident Leadership  
> **Question Count**: `15` Azure-first Core Questions (`Q3.1`–`Q3.15`) + `3` Cross-Platform Appendix Questions (`Q3.A1`–`Q3.A3`)

---

## Core DevOps Lead & Platform Engineering Questions (`Q3.1`–`Q3.15`)

### Q3.1 (Enterprise CI/CD Framework Design): Architect a centralized `platform-pipeline-templates` repository consumed across 40+ data squads with safe versioning and non-breaking upgrades.

**Scenario:**  
40 squads each maintain custom Azure Pipelines YAML. Whenever security requires a new Checkov rule or a new `SqlPackage` flag, you have to open 40 PRs. Design a centralized golden template framework.

**Model Answer:**
1. **Repository Structure (`platform-pipeline-templates`)**:
   - `entrypoints/azure-data-product.yml` (`extends` root entrypoint)
   - `stages/ci-quality-security.yml`, `stages/tf-plan-apply.yml`, `stages/dacpac-deploy.yml`, `stages/adf-deploy.yml`, `stages/logicapps-deploy.yml`
   - `steps/gitleaks.yml`, `steps/checkov.yml`
2. **Semantic Versioning & Pinning**:
   - Consumer pipelines declare:
     ```yaml
     resources:
       repositories:
         - repository: platformTemplates
           type: git
           name: Platform/platform-pipeline-templates
           ref: refs/tags/v2.4.0

     extends:
       template: entrypoints/azure-data-product.yml@platformTemplates
       parameters:
         enableDacpac: true
         enableAdf: true
     ```
   - Maintain floating major aliases (`v2`) only for non-breaking security patch rollouts if approved; pin critical regulated pipelines to immutable minor/patch tags (`v2.4.0`).
3. **Contract Testing Before Tagging**: The `platform-pipeline-templates` repo itself runs a matrix of canary integration pipelines against a sandbox subscription before cutting any `v2.x.y` Git tag.
4. **Governance**: Enforce **Required Template** checks (`entrypoints/azure-data-product.yml`) on all `PROD` Service Connections and Environments.

---

### Q3.2 (Private Networking & Self-Hosted Agents): Design a zero-public-access deployment topology for Azure SQL, Key Vault, ADLS Gen2, and ACR using Private Endpoints and self-hosted agents.

**Scenario:**  
InfoSec disables `public_network_access_enabled = false` across all `TEST`/`UAT`/`PROD` Azure SQL, Key Vault, Storage, and ACR resources. Explain how Azure Pipelines reaches these PaaS services without opening firewall exceptions.

**Model Answer:**
```mermaid
flowchart TB
    ADO["Azure DevOps Cloud<br/>Control Plane"] -->|"Outbound HTTPS 443 Poll"| Agents["Self-Hosted Ephemeral<br/>Agents (VNet Subnet<br/>snet-azdo-agents)"]
    Agents -->|"Private DNS:<br/>privatelink.database.windows.net"| PESQL["Private Endpoint: Azure<br/>SQL"]
    Agents -->|"Private DNS:<br/>privatelink.vaultcore.azure.net"| PEKV["Private Endpoint: Key<br/>Vault"]
    Agents -->|"Private DNS:<br/>privatelink.dfs.core.windows.net"| PEADLS["Private Endpoint: ADLS<br/>Gen2"]
    Agents -->|"Private DNS:<br/>privatelink.azurecr.io"| PEACR["Private Endpoint: ACR"]
```

**Design Invariants:**
- **Agent Inbound/Outbound Posture**: Self-hosted agents initiate **outbound-only** HTTPS (`443`) long-polling connections to `dev.azure.com` / `*.vstmr.visualstudio.com`. Zero inbound public IPs or open firewall ports are required on the VNet!
- **Private DNS Zones**: Link `privatelink.database.windows.net`, `privatelink.vaultcore.azure.net`, `privatelink.blob.core.windows.net`, `privatelink.dfs.core.windows.net`, and `privatelink.azurecr.io` to both the Hub VNet (hosting agents) and Spoke Data VNets.
- **NSG Hardening**: Restrict `snet-azdo-agents` egress strictly to Private Link subnet prefixes + required Azure DevOps / Entra / Microsoft artifact service tags (`AzureActiveDirectory`, `AzureDevOps`).

---

### Q3.3 (Private DNS Troubleshooting): A self-hosted VNet agent fails to publish a DACPAC to `sql-bank-prod.database.windows.net` with `Reason: An instance-specific error / Login timeout` or `Client with IP address '10.240.4.15' is not allowed`. Diagnose step by step.

**Scenario:**  
The pipeline runs on `pool-azdo-private-vnet`, yet `SqlPackage` either times out or receives a firewall error showing the agent's private IP (`10.240.4.15`) or a public IP (`20.x.x.x`).

**Model Answer:**
1. **Diagnostic Command on Agent**:
```bash
# 1. Verify DNS resolution returns a 10.x private IP (NOT a public 20.x/40.x IP!)
nslookup sql-bank-prod.database.windows.net
# Expected: Canonical name sql-bank-prod.privatelink.database.windows.net -> 10.240.10.25

# 2. Verify TCP 1433 reachability to the Private Endpoint IP
nc -zv sql-bank-prod.database.windows.net 1433
```
2. **Root Cause Matrix**:
   - **Resolves to Public IP (`20.x` / `40.x`)**: The `privatelink.database.windows.net` Private DNS Zone is **missing a Virtual Network Link** to the VNet containing the self-hosted agent subnet (or custom DNS forwarder isn't forwarding to `168.63.129.16`).
   - **Resolves to `10.x` Private IP, yet `Client with IP '10.240.4.15' is not allowed`**: `public_network_access_enabled` is still `true` AND Private Endpoint `A` record points to a wrong/stale endpoint, OR an NSG/UDR routed traffic via Azure Firewall SNAT back out to the public endpoint. Verify `az network private-endpoint show` connection state is `Approved`.
   - **Resolves to `10.x` and TCP 1433 Times Out**: Check NSG rules on `snet-azdo-agents` (outbound 1433) and `snet-private-endpoints` (inbound 1433), plus UDR (`0.0.0.0/0` NVA inspection) ensuring `VirtualNetwork` or `/24` PE route isn't blackholed or asymmetric.

---

### Q3.4 (Terraform Practical Challenge): Refactor a 2,000-line monolithic Terraform root into layered state boundaries (`01-network`, `02-platform-core`, `03-data-workload`) with zero secret exposure.

**Scenario:**  
Currently, changing an ADF diagnostic setting triggers a full `terraform plan` across VNet peering, Private DNS Zones, Key Vault, and Azure SQL—taking 14 minutes and locking out the entire platform team.

**Model Answer:**
1. **Layered State Architecture**:
   - `01-network` (`network/prod.tfstate`): VNet, subnets, NSGs, Private DNS Zones. Owned by Cloud Networking / Platform Lead. Changes quarterly.
   - `02-platform-core` (`core/prod.tfstate`): Key Vault, ADLS Gen2, ACR, Log Analytics Workspace, Shared Managed Identities. Changes monthly.
   - `03-data-workload` (`workloads/banking-dwh/prod.tfstate`): Azure SQL, ADF, Logic Apps Standard, Databricks workspace + Private Endpoints linked to `01` & `02`. Changes daily/weekly.
2. **Cross-Layer Binding via Read-Only `data` Sources (Preferred over `terraform_remote_state` for RBAC isolation)**:
```hcl
# In 03-data-workload/data.tf — reads outputs without needing Storage Blob Read on 01-network state!
data "azurerm_subnet" "private_endpoints" {
  name                 = "snet-private-endpoints"
  virtual_network_name = "vnet-data-prod-weu"
  resource_group_name  = "rg-network-prod"
}

data "azurerm_private_dns_zone" "sql" {
  name                = "privatelink.database.windows.net"
  resource_group_name = "rg-dns-hub-prod"
}
```
*Why `azurerm` data sources beat `terraform_remote_state`*: Workload teams do NOT need `Storage Blob Data Reader` on the core networking `.tfstate` blob (which can contain sensitive metadata), minimizing state access blast radius.

---

### Q3.5 (Supply Chain & Pipeline Security): Design a DevSecOps security gate for Terraform, Docker/AKS, and Azure Pipelines artifacts with SARIF reporting.

**Scenario:**  
Your organization must meet strict financial compliance requiring automated secret scanning, IaC misconfiguration blocking, container CVE gating, and cryptographic image provenance before `PROD` deployment.

**Model Answer:**
1. **PR Stage (`Shift-Left` Gates)**:
   - **Secrets**: `gitleaks detect --source . --redact --exit-code 1` (fails PR on any PAT, SAS token, or private key).
   - **IaC Policy**: `checkov -d infra/terraform --framework terraform --compact --output sarif --output-file-path $(Build.ArtifactStagingDirectory)/checkov.sarif` (enforces `CKV_AZURE_*` rules: TLS 1.2, Private Endpoints, Key Vault purge protection).
2. **Container Build Stage**:
   - Build multi-stage non-root Docker image (pinned base digest `@sha256:...`).
   - Run **Trivy**: `trivy image --exit-code 1 --severity CRITICAL,HIGH --ignore-unfixed --format sarif -o trivy.sarif <acr_image>`.
   - Publish SARIF results (`PublishBuildArtifacts` / Azure DevOps Advanced Security tab).
3. **Artifact Signing & Admission**:
   - Sign pushed ACR image using **Notation / Cosign** with Entra/Key Vault signing key (`notation sign <acr>.azurecr.io/ingest@sha256:...`).
   - Enforce Azure Policy for AKS / Kyverno admission webhook rejecting unsigned images or `:latest` tags in `PROD`.

---

### Q3.6 (Advanced SQL Deployment): Deploy a nonclustered index and columnstore rebuild on a 2 TB Azure SQL table during business hours without stalling OLTP/ADF writes.

**Scenario:**  
A standard `CREATE INDEX` in `.sqlproj` causes blocking chains that time out live ingestion and Logic Apps API calls.

**Model Answer:**
1. **Online DDL + Low-Priority Lock Wait**: Configure index options directly inside the `.sqlproj` table/index definition or explicit `ONLINE = ON` migration wrapper:
```sql
CREATE NONCLUSTERED INDEX [IX_Transactions_SettlementDate_Status]
ON [dbo].[Transactions] ([SettlementDate], [Status])
INCLUDE ([Amount], [CurrencyCode])
WITH (
    ONLINE = ON (WAIT_AT_LOW_PRIORITY (MAX_DURATION = 5 MINUTES, ABORT_AFTER_WAIT = SELF)),
    RESUMABLE = ON,
    MAXDOP = 4
);
```
2. **Why `ABORT_AFTER_WAIT = SELF` Is Critical**: If `SCH-M` lock acquisition queues behind a long-running reader, `SELF` cancels the DDL statement cleanly after 5 minutes instead of killing active customer/ADF transactions (`BLOCKERS`).
3. **`SqlPackage` Safety Flags**: Set `/p:CommandTimeout=1800` and `/p:LockTimeout=15000` (15s lock wait cap) in `prod.publish.xml`, and always inspect `Action:Script` output in `UAT` to verify zero unexpected `tmp_ms_xx_` table rebuilds before `PROD` approval.

---

### Q3.7 (Azure Monitor KQL Challenge): Write a KQL query in Log Analytics detecting ADF pipeline failure spikes and p95 runtime regressions against a 7-day baseline.

**Scenario:**  
Static threshold alerts (`Failures > 0`) caused severe alert fatigue when transient upstream API retries self-healed. You need actionable anomaly detection across ADF and Logic Apps telemetry sent to Log Analytics.

**Model Answer:**
```kusto
// Detect ADF pipelines whose last-hour p95 duration exceeds 2x their 7-day baseline p95 OR failure rate > 5%
let Baseline =
    ADFPipelineRun
    | where TimeGenerated between (ago(7d) .. ago(1h))
    | where Status in ("Succeeded", "Failed")
    | summarize
        BaselineP95Sec = percentile(todouble(Duration) / 1000.0, 95),
        BaselineRuns = count()
      by PipelineName;
let CurrentWindow =
    ADFPipelineRun
    | where TimeGenerated >= ago(1h)
    | where Status in ("Succeeded", "Failed")
    | summarize
        TotalRuns = count(),
        FailedRuns = countif(Status == "Failed"),
        CurrentP95Sec = percentile(todouble(Duration) / 1000.0, 95)
      by PipelineName
    | extend FailureRatePct = round(100.0 * FailedRuns / TotalRuns, 2);
CurrentWindow
| join kind=leftouter Baseline on PipelineName
| where FailedRuns >= 2 and FailureRatePct > 5.0
     or (isnotempty(BaselineP95Sec) and CurrentP95Sec > BaselineP95Sec * 2.0 and CurrentP95Sec > 120)
| project PipelineName, TotalRuns, FailedRuns, FailureRatePct, CurrentP95Sec, BaselineP95Sec
| order by FailureRatePct desc, CurrentP95Sec desc
```

---

### Q3.8 (AKS Reliability & Triage): Configure an AKS data-worker deployment with Workload Identity, `PodDisruptionBudget`, and `HorizontalPodAutoscaler`, and diagnose `ExitCode 137` (`OOMKilled`).

**Scenario:**  
During an AKS node pool upgrade, all 3 replicas of a Python streaming ingestion service were evicted simultaneously, and afterward pods restart cyclically with `ExitCode 137`.

**Model Answer:**
1. **AKS Workload Identity + PDB Manifest**:
```yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: sa-ledger-ingestor
  namespace: data-prod
  annotations:
    azure.workload.identity/client-id: "<UAMI_CLIENT_ID>"
---
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: pdb-ledger-ingestor
  namespace: data-prod
spec:
  minAvailable: 2
  selector:
    matchLabels:
      app: ledger-ingestor
```
Add `labels: { azure.workload.identity/use: "true" }` and `serviceAccountName: sa-ledger-ingestor` on the Pod template, plus `topologySpreadConstraints` across availability zones (`topology.kubernetes.io/zone`).
2. **Diagnosing `ExitCode 137` (`OOMKilled`)**:
```bash
kubectl describe pod -n data-prod -l app=ledger-ingestor | grep -A 8 "Last State"
kubectl top pods -n data-prod
kubectl get events -n data-prod --sort-by='.lastTimestamp' | grep -iE "oom|evict"
```
**Root Cause & Fix**: `137 = 128 + 9 (SIGKILL)` from the Linux cgroup OOM killer when container RSS exceeds `resources.limits.memory` (or node `memoryPressure` eviction when `requests` were under-declared). Fix by aligning `requests.memory == limits.memory` (`Guaranteed` QoS for critical workers), streaming chunks with bounded Arrow/PyArrow batch sizes instead of loading full payloads into RAM, and scaling replicas via HPA/KEDA on queue lag.

---

### Q3.9 (GitOps on AKS): Compare push-based `HelmDeploy@0` from Azure Pipelines vs pull-based GitOps (Flux v2 / ArgoCD), and design the promotion flow.

**Scenario:**  
Currently, Azure Pipelines holds `clusterAdmin` kubeconfig access over a private AKS cluster to run `helm upgrade`. Security wants to eliminate inbound cluster admin permissions from CI runners.

**Model Answer:**
- **Push (`HelmDeploy@0`) Risks**: Requires granting Azure Pipelines broad RBAC (`Azure Kubernetes Service RBAC Cluster Admin`) and private network routing into the AKS API server; manual `kubectl edit` drift goes undetected.
- **Pull-Based GitOps (Flux v2 AKS Extension or ArgoCD)**:
  1. **CI Pipeline (`app-repo`)**: Builds container image, runs Trivy scan, signs & pushes `<acr>.azurecr.io/ingestor:v1.14.2` (immutable tag + digest).
  2. **GitOps Promotion (`gitops-fleet-repo`)**: CI opens an automated PR (or updates `apps/prod/kustomization.yaml` / Helm `values-prod.yaml` image tag) in the `gitops-fleet-repo`.
  3. **In-Cluster Reconciliation**: Flux `ImageUpdateAutomation` / `HelmRelease` controller inside AKS polls the Git repo over outbound HTTPS, verifies commit GPG signature, and applies the Helm upgrade locally—zero inbound cluster credentials exposed to CI!

---

### Q3.10 (WAP & Blue-Green for Data Platforms): Implement Write-Audit-Publish (WAP) in Azure Databricks Delta Lake alongside Blue-Green deployment slots for Logic Apps Standard.

**Scenario:**  
A broken SQL/PySpark transformation recently published duplicate settlement rows to downstream Power BI consumers, while a Logic App Standard restart dropped inflight HTTP webhooks during release.

**Model Answer:**
1. **Lakehouse WAP Pattern (Azure Databricks)**:
   - **Write**: Pipeline writes daily batch into a staging schema/branch or isolated Delta table `silver_staging.settlements_20261201`.
   - **Audit**: Automated quality gate validates `row_count > 0`, `COUNT(*) == COUNT(DISTINCT txn_id)`, non-null keys, and 3-sigma volume bounds.
   - **Publish**: Only upon 100% pass, `MERGE` / `CLONE` / atomic Unity Catalog view swap promotes data to `gold.settlements`. On failure, `gold` remains untouched and an alert fires; if bad data slipped past, execute `RESTORE TABLE gold.settlements TO VERSION AS OF <prev_version>`.
2. **Logic Apps Standard Zero-Downtime Blue-Green Slots**:
   - Deploy the new workflow zip to the **`staging` deployment slot** (`AzureFunctionApp@2` with `deployToSlotOrASE: true`, `slotName: 'staging'`).
   - Run automated synthetic HTTP/Service Bus smoke verification against the staging slot URL.
   - Execute `az logicapp deployment slot swap` (`staging` → `production`) so the warm worker swaps VIP seamlessly; swap back in <30s if error rates spike.

---

### Q3.11 (Coordinated Multi-Workload Rollback): Ten minutes after a `PROD` release (Terraform + DACPAC + ADF + Logic Apps), smoke tests detect broken downstream reconciliation. Execute the exact rollback order and explain why Terraform/DACPAC differ from ADF/Logic Apps.

**Scenario:**  
Release `2026.12.01.4` ran all 4 workloads cleanly, yet business reconciliation fails due to a logic bug across stored procedures and ADF pipeline mappings.

**Model Answer:**
1. **Immediate Containment**: Pause active ADF triggers (`Stop-AzDataFactoryV2Trigger`) and disable Logic App HTTP/timer entrypoints to halt corrupt writes.
2. **Workload-Specific Rollback Rules**:
   - **Logic Apps Standard**: Instant **slot swap back** (`production` ↔ `staging`) OR re-deploy previous immutable zip artifact (`2026.12.01.3`). *Time: ~1 min.*
   - **ADF**: Re-deploy the previous known-good `ARMTemplateForFactory.json` artifact (`2026.12.01.3`) via `AzureResourceManagerTemplateDeployment@3` (remembering stop → deploy → start triggers). *Time: ~3 min.*
   - **SQL DACPAC**: **NEVER blindly re-run `v(N-1).dacpac`** without inspecting `Action:Script`! If `vN` was purely additive (Expand phase), re-deploying stored procedures via `Action:Script` or hotfix forward PR restores old logic safely. If `vN` mutated data, execute a tested **forward-fix SQL script** or Point-in-Time Restore (PITR) to pre-release timestamp into a recovery DB and swap/reconcile.
   - **Terraform**: **Do NOT run `terraform destroy` or blindly revert state!** If infra changes were additive (e.g., new App Setting or subnet), leave infra in place and roll back code first; only revert non-destructive config attributes via a targeted Git revert PR (`git revert <sha>` → `terraform plan` review → `apply`).

---

### Q3.12 (Databricks DABs & Microsoft Fabric CI/CD): Integrate Azure Databricks Asset Bundles (`databricks.yml`) and Microsoft Fabric Deployment Pipelines into one Azure DevOps release workflow.

**Scenario:**  
Your data platform transforms raw events in Databricks (notebooks + Lakeflow DLT) and serves Direct Lake semantic models in Microsoft Fabric. Both must promote cleanly from `DEV` to `PROD`.

**Model Answer:**
- **Databricks Asset Bundles (`databricks.yml`)**:
  - Define parameterized `targets: dev / uat / prod` with `run_as: service_principal_name: <ENTRA_SP_APP_ID>` and `mode: production`.
  - Azure Pipeline acquires an Entra token (`az account get-access-token --resource 2ff814a6-3304-4ab8-85cb-cd0e6f879c1d`) via WIF (`AzureCLI@2`—zero Databricks PATs!), runs `databricks bundle validate -t prod` in PR/build, and `databricks bundle deploy -t prod` in the gated `PROD` stage.
- **Microsoft Fabric CI/CD**:
  - Enable **Fabric Git Integration** on the `DEV` Fabric Workspace pointing to Azure Repos `main` (`/fabric` subfolder).
  - Promote across `DEV → TEST → PROD` workspaces using **Fabric Deployment Pipelines** triggered via Fabric REST API (`POST /v1/deploymentPipelines/{id}/deploy`) authenticated via Entra Service Principal WIF, applying **Deployment Rules** to rebind Lakehouse/SQL Endpoint parameters per environment.

---

### Q3.13 (Ephemeral Self-Hosted Agents): Compare persistent VM self-hosted agents vs ephemeral Azure Container Apps Jobs / VMSS agents for enterprise security and scaling.

**Scenario:**  
Teams complain about 20-minute agent queues on Monday mornings, and an audit found leftover `.tfstate` cache files and old `/tmp` build artifacts on persistent VM build agents.

**Model Answer:**
- **Persistent VM Risks**: Shared filesystem leaks temporary credentials/artifacts between pipelines, OS packages drift over months ("snowflake agents"), and idle VMs waste 24/7 compute.
- **Ephemeral Auto-Scaling Solution**:
  - **Azure Container Apps Jobs (Event-Driven KEDA Scaler for Azure Pipelines)** or **Azure Virtual Machine Scale Set (VMSS) Agents** with `Recycle` mode enabled.
  - Each pipeline job spins up a fresh container/VM from a Golden Packer/Docker image stored in private ACR, executes **exactly one job** inside the private VNet, and self-destructs immediately on completion.
  - **Result**: Zero cross-job state leakage, automatic scale-to-zero off-hours, and burst capacity to 50+ concurrent agents during release windows.

---

### Q3.14 (SEV-1 Incident Leadership): A Terraform apply accidentally removed an ADF Managed Private Endpoint approval or modified a Key Vault network ACL, breaking all `PROD` ETL. Walk through your incident response and blameless post-mortem.

**Scenario:**  
At 02:15 UTC, PagerDuty triggers a SEV-1: 42 production ADF pipelines fail with `KeyVaultAccessForbidden` / `PrivateEndpointConnectionDisconnected`.

**Model Answer:**
1. **Minutes 0–5 (Triage & Containment)**:
   - Declare SEV-1, assign Incident Commander (IC) and Comms Lead, freeze all non-emergency `PROD` pipeline runs.
   - Inspect Azure Activity Log (`az monitor activity-log list --status Succeeded --start-time ...`) and recent Azure DevOps `terraform apply` runs to identify the exact mutation.
2. **Minutes 5–20 (Mitigation / Recovery)**:
   - Revert the offending Terraform PR commit on `main` (or approve the orphaned Managed Private Endpoint via `az network private-endpoint-connection approve` if immediate restoration is faster, followed by reconciling `.tfstate`).
   - Trigger high-priority ADF retry batch for missed SLA windows; verify Key Vault access via synthetic smoke test.
3. **Post-Incident Review (Blameless RCA within 48h)**:
   - Focus on *systemic missing guardrails*, never individual blame:
     - **Action 1**: Add `conftest` / OPA policy in PR CI blocking any `terraform plan` showing `destroy`/`replace` on `azurerm_key_vault`, `azurerm_data_factory_managed_private_endpoint`, or Private Endpoints unless tagged with an explicit `break-glass-approved` label.
     - **Action 2**: Enable Azure `CanNotDelete` resource locks and mandatory Plan-Review approvals on `02-platform-core` state.

---

### Q3.15 (Whiteboard Scenario): Draw and defend a complete Enterprise Hub-Spoke Private Azure Data & DevOps Topology supporting SQL DACPAC, ADF, Logic Apps, AKS, and Databricks.

**Model Answer:**
```mermaid
flowchart TB
    subgraph Hub["Hub VNet (Connectivity &<br/>DevOps)"]
        direction TB
        FW["Azure Firewall / DNS<br/>Resolver"]
        Agents["Ephemeral Private ADO<br/>Agents"]
        DNS["Private DNS Zones<br/>(privatelink.*)"]
    end

    subgraph Spoke["Data Landing Zone Spoke<br/>VNet"]
        direction TB
        PESubnet["snet-private-endpoints:<br/>SQL, KV, ADLS, ACR"]
        AKSSubnet["snet-aks: Flux GitOps<br/>+ Workload Identity"]
        LASubnet["snet-logicapps-std:<br/>VNet Integrated"]
        ADBSubnet["snet-databricks: VNet<br/>Injection"]
    end

    ADO["Azure DevOps Cloud +<br/>Entra WIF"] -->|"OIDC + Outbound Poll"| Agents
    Agents -->|"VNet Peering +<br/>Private DNS"| PESubnet
    Agents -->|"Private Deploy"| AKSSubnet
    LASubnet -->|"Managed Identity + PE"| PESubnet
    ADBSubnet -->|"DABs + PE"| PESubnet
    Hub ~~~ Spoke
```

**Defense Talking Points:**
- **Zero Public Endpoints**: Every data PaaS service sets `public_network_access_enabled = false`.
- **Zero Long-Lived Secrets**: Pipelines use Entra WIF; runtime workloads use Managed Identities (`Key Vault Secrets User`, `Storage Blob Data Contributor`, SQL `EXTERNAL PROVIDER`).
- **Egress Control**: Spoke subnets route `0.0.0.0/0` through Hub Azure Firewall with FQDN allowlists preventing data exfiltration.

---

## Cross-Platform Appendix (`Q3.A1`–`Q3.A3`)

### Q3.A1 (Spark-on-K8s Operator & Airflow `KubernetesExecutor`): How do you prevent runaway Spark or Airflow pods from triggering node-level `Evicted` storms on shared Kubernetes clusters?

**Model Answer:**  
Isolate data workloads onto dedicated tainted node pools (`nodeSelector` + `tolerations`), enforce Kubernetes `ResourceQuota` + `LimitRange` per namespace, configure explicit Spark driver/executor `memoryOverhead` (10–15% buffer above JVM heap for PyArrow/off-heap allocations), and set `requests.memory == limits.memory` on critical driver pods so kubelet never overcommits node RAM.

### Q3.A2 (OpenLineage & Statistical Anomaly Detection): How do you move beyond static row-count thresholds (`rows > 0`) for pipeline observability?

**Model Answer:**  
Instrument Spark, dbt, and Airflow/ADF runs to emit **OpenLineage** `RunEvent` metadata (input/output dataset facets, row counts, byte sizes, schema fingerprints) into a telemetry store. Evaluate incoming batch counts against a rolling 30-day day-of-week **3-sigma ($z$-score) or IQR** control band in Azure Monitor / Python quality gates so Monday spikes aren't flagged as anomalies while subtle 40% silent drops trigger circuit breakers immediately.

### Q3.A3 (Zero-Downtime Metadata DB Upgrade): How do you upgrade a 10 TB PostgreSQL Airflow metadata DB (v11 → v16) with near-zero downtime?

**Model Answer:**  
First archive and purge historical `task_instance`/`log`/`xcom` rows older than 90 days to ADLS/S3 Parquet (shrinking active state from 10 TB to <50 GB), replicate live changes to the target PostgreSQL 16 cluster via logical replication (`pglogical` / Azure DMS), test Alembic schema migrations on a clone, pause scheduler triggers briefly while cutting over the PgBouncer endpoint, and maintain reverse replication for 48h failback safety.
