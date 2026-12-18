# Lab 07: AKS GitOps (Helm), Databricks Asset Bundles (DABs) & Microsoft Fabric Deployment Pipelines

> **Level**: `L3 / L4 (Senior Engineer to Architect)` | **Estimated Time**: 120 minutes  
> **Prerequisites**: `databricks` CLI (`>= 0.220`), `helm` / `kubectl` (optional for AKS section), `jq`  
> **Flagship Reference**: [`databricks-fabric/`](../projects/enterprise-azure-data-platform-devops/databricks-fabric/) & [`pipelines/templates/databricks-fabric-deploy.yml`](../projects/enterprise-azure-data-platform-devops/pipelines/templates/databricks-fabric-deploy.yml)

---

## Learning Objectives
1. Configure **Databricks Asset Bundles (`databricks.yml`)** with multi-environment targets (`dev`, `test`, `uat`, `prod`) and `run_as` Service Principal isolation.
2. Map **Microsoft Fabric Git Integration + Deployment Pipelines** (`F4` -> `F8` -> `F16` -> `F64`) with per-stage ADLS/SQL parameter rules.
3. Structure a containerized Spark/DataOps **Helm chart values overlay** for **AKS GitOps** (Flux/Argo CD) with Workload Identity annotations.

---

## Exercises

### Exercise 7.1 — Inspect & Validate Databricks Asset Bundles (`databricks.yml`)
Examine [`databricks-fabric/databricks.yml`](../projects/enterprise-azure-data-platform-devops/databricks-fabric/databricks.yml):
- Notice `dev` uses `mode: development` (auto-prefixes resources with `[dev <user>]` and pauses schedules).
- Notice `test`, `uat`, and `prod` use `mode: production`, with `prod` enforcing `run_as.service_principal_name` so jobs never run under an individual engineer's identity.

### Exercise 7.2 — Audit Microsoft Fabric Stage Parameter Rules
Inspect [`databricks-fabric/fabric-workspace-config.json`](../projects/enterprise-azure-data-platform-devops/databricks-fabric/fabric-workspace-config.json) using `jq` to confirm each stage (`dev`, `test`, `uat`, `prod`) binds to its matching ADLS Gen2 Gold container and Azure SQL endpoint.

### Exercise 7.3 — Create an AKS GitOps Helm Values Overlay (Dry-Run)
Create a sample Helm values file for a DataOps ingestion worker deployed to AKS via Flux/Argo CD using Azure Workload Identity (`azure.workload.identity/client-id`) instead of mounted secrets:

```bash
mkdir -p /tmp/lab07-aks-gitops
cat <<'EOF' > /tmp/lab07-aks-gitops/values-prod.yaml
replicaCount: 3
image:
  repository: acrebdpprod01.azurecr.io/ebdp-ledger-ingestor
  tag: "1.4.2"
  pullPolicy: IfNotPresent

serviceAccount:
  create: true
  name: sa-ebdp-ledger-ingestor
  annotations:
    azure.workload.identity/client-id: "00000000-0000-0000-0000-000000000099"

podLabels:
  azure.workload.identity/use: "true"

resources:
  requests:
    cpu: "500m"
    memory: "1Gi"
  limits:
    cpu: "2000m"
    memory: "4Gi"
EOF
```

---

## Verification Commands

```bash
# 1. Validate databricks.yml YAML syntax and target count
python3 -c "
import yaml, pathlib
d = yaml.safe_load(pathlib.Path('projects/enterprise-azure-data-platform-devops/databricks-fabric/databricks.yml').read_text())
print('Bundle:', d['bundle']['name'], '| Targets:', list(d['targets'].keys()))
assert set(d['targets'].keys()) == {'dev', 'test', 'uat', 'prod'}
"

# 2. Verify Fabric stage parameter rules with jq
jq '.stages | to_entries[] | {stage: .key, ws: .value.workspaceName, sku: .value.capacitySku, adls: .value.parameterRules.adlsShortcutUrl}' \
  projects/enterprise-azure-data-platform-devops/databricks-fabric/fabric-workspace-config.json

# 3. Validate AKS GitOps Helm values YAML
python3 -c "import yaml, pathlib; v = yaml.safe_load(pathlib.Path('/tmp/lab07-aks-gitops/values-prod.yaml').read_text()); print('AKS Replicas:', v['replicaCount'], 'Image:', v['image']['repository'])"
```

---

## Deliverables
- [ ] Validated `databricks.yml` targets (`dev`/`test`/`uat`/`prod`) and `run_as` Service Principal isolation in `prod`.
- [ ] Verified `fabric-workspace-config.json` stage parameter bindings via `jq`.
- [ ] Created and validated `/tmp/lab07-aks-gitops/values-prod.yaml` with Workload Identity labels and explicit CPU/memory limits.
