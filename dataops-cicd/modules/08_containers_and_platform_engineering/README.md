# Module 08 (Module H): Containers, AKS, Helm, GitOps & Internal Developer Platforms

> **Mastery Level**: `L3`–`L4` Senior Engineer / Platform Architect | **Domain**: Docker, Azure Container Registry (ACR), Azure Kubernetes Service (AKS), Helm, Argo CD / Flux GitOps, IDPs & Spark-on-K8s  
> **Primary Track**: AKS + ACR + Helm + GitOps + Azure Deployment Environments | **Secondary Track**: Spark-on-Kubernetes Operator & Airflow `KubernetesPodOperator`

![Platform Engineering Internal Developer Platform & Azure Landing Zones](../../assets/azure-devops-diagrams/platform_engineering_idp_landing_zones.webp)

![Apache Airflow Distributed Production Architecture](../../../assets/whiteboards/apache_airflow_architecture.webp)
> *Architectural Blueprint: [Apache Airflow Distributed Production Architecture](../../docs/whiteboard_diagrams/README.md#apache-airflow-distributed-architecture). View full multi-persona breakdown and engine mechanisms in the master index.*

---

## 1. Containerized Data & Platform Engineering Architecture

Modern enterprise data platforms rely on containers for deterministic dependency isolation across custom ingestion workers, dbt runners, self-hosted Azure DevOps agents, and distributed Spark/Airflow workloads on **Azure Kubernetes Service (AKS)**:

```mermaid
flowchart TB
    Dev["Platform / Data Engineer"] -->|"1. Push Code + Helm<br/>Values"| Repo["Azure Repos / GitHub"]
    Repo -->|"2. CI Pipeline<br/>(Build & Trivy Scan)"| ACR["Azure Container Registry<br/>(Private Endpoint +<br/>Immutable Tags)"]
    Repo -->|"3. Update Image Digest<br/>in GitOps Repo"| GitOpsRepo["GitOps Config Repo<br/>(helm/values-aks.yaml)"]
    Argo["Argo CD / Flux v2<br/>(Inside Private AKS<br/>Cluster)"] -->|"4. Pull & Reconcile<br/>State"| GitOpsRepo
    Argo -->|"5. Sync Deployment +<br/>HPA + PDB"| AKS["Private AKS Cluster<br/>(Entra Workload Identity<br/>+ AcrPull)"]
    AKS -->|"6. Pull Signed Image"| ACR
```

### Why Pull-Based GitOps (Argo CD / Flux) Beats Push-Based `kubectl apply`
- **No Cluster Admin Credentials in CI**: Azure DevOps CI only pushes container images to ACR and commits the new SHA256 digest to the GitOps config repository; the in-cluster GitOps controller reconciles state using local cluster RBAC.
- **Continuous Drift Detection**: If someone manually mutates a Kubernetes Deployment with `kubectl edit`, Argo CD (`selfHeal: true`) detects drift and restores the declared Git state automatically.

---

## 2. Anti-Pattern vs Production Standard

| Dimension | ❌ Anti-Pattern / Bad Practice | ✅ Production Standard / Good Practice | Operational Blast Radius |
|---|---|---|---|
| **Container Privileges** | Running containers as `root` (`UID 0`) using `python:3.11` full image (`1GB+`) | **Multi-stage build** on `slim` base + non-root `USER appuser` (`UID 10001`) + `readOnlyRootFilesystem` | Eliminates container-escape privilege escalation and shrinks CVE surface |
| **Image Tagging** | Deploying `:latest` tags into AKS production manifests | Immutable **`$(Build.BuildId)` + `@sha256:...` digest** verified by Trivy vulnerability gate | Prevents non-deterministic rollbacks and unverified image pulls |
| **ACR Authentication** | Creating Kubernetes `imagePullSecrets` with ACR Admin user credentials | Enable **Managed Identity `AcrPull`** on AKS kubelet identity + disable ACR Admin account | Zero static registry credentials inside cluster secrets |
| **AKS Pod Auth to Azure** | Mounting Service Principal JSON keys into Kubernetes `Secret` objects | **AKS Entra Workload Identity** (`azure.workload.identity/use: "true"`) federated with Pod ServiceAccount | Short-lived OIDC tokens scoped per namespace/ServiceAccount |
| **Resilience** | Single pod replica without resource limits or `PodDisruptionBudget` | Explicit `requests`/`limits`, **HPA**, and **`PodDisruptionBudget` (`minAvailable: 1`)** | Prevents AKS node-pool upgrades from causing service downtime |

---

## 3. Deliverables in This Module

1. **[`aks-worker.dockerfile`](./aks-worker.dockerfile)**: Hardened multi-stage Python DataOps / worker container image (`python:3.11-slim`, virtual environment copy, non-root `UID 10001`, `HEALTHCHECK`).
2. **[`helm/values-aks.yaml`](./helm/values-aks.yaml)**: Production Helm values configuring ACR image pinning, Entra Workload Identity ServiceAccount annotations, securityContext (`runAsNonRoot: true`), PodDisruptionBudget, HPA autoscaling, and spot nodepool tolerations.
3. **[`argocd/gitops-app.yaml`](./argocd/gitops-app.yaml)**: Argo CD `Application` CR reconciling the Helm release continuously into a private AKS cluster with `prune: true`, `selfHeal: true`, and automated retry backoff.

---

## 4. Internal Developer Platforms (IDPs) & Golden Paths

At `L4` Platform Engineering maturity, teams stop writing raw Terraform, Helm charts, and YAML pipelines from scratch for every new data domain. Instead, the Platform Engineering team provides **Golden Paths** via an **Internal Developer Platform (IDP)** (e.g., **Azure Deployment Environments**, **Backstage**, or curated Azure DevOps YAML Templates):
- **Self-Service Scaffolding**: A data engineer selects *"New Medallion Ingestion Pipeline"* in the IDP portal, which provisions a repo pre-wired with `.pre-commit-config.yaml`, `azure-pipelines.yml` (extending central governance templates), `Dockerfile`, and `helm/values-aks.yaml`.
- **Guardrails by Default**: Workload Identity Federation, Private Endpoints, Azure Policy tags (`CostCenter`, `Owner`, `Environment`), and OpenTelemetry / Azure Monitor logging are baked into the template—compliance becomes automatic rather than a manual ticket queue.

---

## 5. Cross-Platform Track: Spark-on-Kubernetes Operator & Airflow `KubernetesPodOperator`

For teams operating open-source Apache Spark or Apache Airflow on AKS/EKS/GKE alongside Azure Databricks:

### 5.1 Spark on Kubernetes Operator
The **Spark on Kubernetes Operator** eliminates dedicated long-lived standalone Spark clusters:
- **Dynamic Pod Scheduling**: Driver and Executor pods are scheduled dynamically on demand per `SparkApplication` CR and terminated immediately upon completion.
- **Spot Node Tolerance & Graceful Decommissioning**: Executors run on cost-optimized **Azure Spot VM node pools** (`kubernetes.azure.com/scalesetpriority: spot`). Enabling `spark.decommission.enabled=true` and `spark.storage.decommission.shuffleBlocks.enabled=true` migrates shuffle blocks off evicted Spot nodes before SIGTERM completes, preventing stage recomputation failures.

```yaml
# Excerpt: SparkApplication Spot Decommissioning Settings
sparkConf:
  "spark.decommission.enabled": "true"
  "spark.storage.decommission.enabled": "true"
  "spark.storage.decommission.rddBlocks.enabled": "true"
  "spark.storage.decommission.shuffleBlocks.enabled": "true"
  "spark.kubernetes.executor.podTemplateFile": "/opt/spark/conf/executor-spot-template.yaml"
```

### 5.2 Airflow `KubernetesPodOperator`
Pairs Airflow orchestration with isolated container execution (e.g., running dbt Core or custom PySpark/Polars transformations in ephemeral AKS pods without polluting the Airflow worker Python environment).

---

## 6. Verification & Troubleshooting Commands

```bash
# 1. Build and scan container locally with Trivy
docker build -t acrdataopsprod.azurecr.io/dataops-worker:1.0.0 -f modules/08_containers_and_platform_engineering/aks-worker.dockerfile .
trivy image --severity HIGH,CRITICAL --exit-code 1 acrdataopsprod.azurecr.io/dataops-worker:1.0.0

# 2. Lint Helm values cleanly
helm lint ./charts/dataops-worker -f modules/08_containers_and_platform_engineering/helm/values-aks.yaml

# 3. Verify AKS Workload Identity & ACR Pull integration
az aks check-acr \
  --resource-group rg-aks-prod-eus2 \
  --name aks-dataops-prod-01 \
  --acr acrdataopsprod.azurecr.io

# 4. Inspect Argo CD sync status
argocd app get dataops-worker-prod
```

---

## 7. Official Documentation References

- [Microsoft Learn: Azure Kubernetes Service (AKS) Baseline Architecture](https://learn.microsoft.com/azure/architecture/reference-architectures/containers/aks/baseline-aks)
- [Microsoft Learn: Microsoft Entra Workload ID on AKS](https://learn.microsoft.com/azure/aks/workload-identity-overview)
- [Microsoft Learn: GitOps with Flux v2 in AKS](https://learn.microsoft.com/azure/azure-arc/kubernetes/conceptual-gitops-flux2)
- [Argo CD Declarative Setup](https://argo-cd.readthedocs.io/en/stable/operator-manual/declarative-setup/)
- [Kubeflow Spark Operator Documentation](https://www.kubeflow.org/docs/components/spark-operator/overview/)
