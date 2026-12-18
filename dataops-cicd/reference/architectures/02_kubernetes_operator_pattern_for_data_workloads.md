# 🏛️ Architecture 02: Kubernetes Operator Pattern for Data Workloads (AKS & GitOps)

![Apache Airflow Distributed Production Architecture](../../../assets/whiteboards/apache_airflow_architecture.webp)
> *Architectural Blueprint: [Apache Airflow Distributed Production Architecture](../../docs/whiteboard_diagrams/README.md#apache-airflow-distributed-production-architecture).*

![Pipeline Orchestration Lifecycle, State Machine & Catchup Backfill](../../../assets/whiteboards/orchestration_backfill_lifecycle_architecture.webp)
> *Architectural Blueprint: [Pipeline Orchestration Lifecycle, State Machine & Catchup Backfill](../../docs/whiteboard_diagrams/README.md#pipeline-orchestration-lifecycle-state-machine--catchup-backfill).*

![Platform Engineering IDP & Azure Landing Zones](../../assets/azure-devops-diagrams/platform_engineering_idp_landing_zones.webp)
> *Visual Diagram: Self-service Internal Developer Platform (IDP) landing zone topology with AKS workload isolation and private networking.*

> **Domain**: Containerized Data Compute & GitOps Platform Engineering  
> **Target Audience**: AKS Platform Engineers, SREs, Senior Data Engineers  
> **Overview**: Deploying and reconciling distributed data engines (Spark-on-K8s Operator, Airflow KubernetesExecutor, Trino, and Self-Hosted Azure DevOps Agent Pods) on Azure Kubernetes Service (AKS) using Helm, Flux v2 / Argo CD GitOps, Karpenter / AKS Node Autoprovisioning, and Entra Workload Identity.

---

## 1. AKS Operator & GitOps Control Loop Architecture

Unlike static VM clusters, the **Kubernetes Operator Pattern** replaces imperative job scripts with Custom Resource Definitions (`SparkApplication`, `AirflowCluster`, `ScaledJob`) continuously reconciled by in-cluster controllers synced from Git via Flux v2 / Argo CD:

```mermaid
flowchart TD
    subgraph GitOps["1. GitOps Desired State<br/>(Azure Repos + ACR)"]
        HelmCharts["Helm Values and<br/>Kustomize Overlays<br/>(dev / staging / prod)"]
        ACR["Azure Container Registry<br/>(ACR)<br/>Signed Images via Cosign<br/>+ Trivy"]
    end

    subgraph AKSControl["2. AKS Control Plane &<br/>GitOps Reconciliation"]
        Flux["Flux v2 / Argo CD<br/>Controller<br/>(Pull-Based Sync)"]
        SparkOp["Spark-on-K8s Operator<br/>(SparkApplication CRD)"]
        KEDA["KEDA Autoscaler<br/>(Scales Workers / AzDO<br/>Agents)"]
    end

    subgraph AKSNodes["3. Isolated AKS User Node<br/>Pools"]
        SysPool["System Pool: CoreDNS,<br/>Flux,<br/>Operators, Ingress"]
        SpotPool["Memory-Optimized Spot /<br/>Ephemeral NVMe Pool<br/>(Spark Executors +<br/>Ephemeral Workers)"]
        DriverPool["Guaranteed On-Demand<br/>Pool (Spark Drivers +<br/>Airflow Scheduler)"]
    end

    subgraph IdentityData["4. Entra Workload ID &<br/>Private Data Plane"]
        WorkloadID["Entra Federated Pod<br/>Identity<br/>(OIDC Token Projection)"]
        ADLS["ADLS Gen2 + Azure Key<br/>Vault CSI<br/>(Private Link Only)"]
    end

    HelmCharts --> Flux
    ACR --> AKSNodes
    Flux --> SparkOp
    Flux --> KEDA
    SparkOp --> DriverPool
    SparkOp --> SpotPool
    KEDA --> SpotPool
    DriverPool --> WorkloadID
    SpotPool --> WorkloadID
    WorkloadID --> ADLS
```

---

## 2. Low-Level Mechanics & Operational Invariants

### Node Pool Separation & Pod Placement Invariants
1. **Control-Plane / Driver Isolation**: Never schedule noisy Spark executors or batch ETL pods onto the `system` node pool or share nodes between `SparkDriver` pods and preemptible `Spot` executor nodes. Use Kubernetes `taints` and `tolerations` (`workload=spark-executor:NoSchedule`).
2. **Container-Aware Memory & Scratch Disks**:
   - All JVM pods MUST set `JAVA_TOOL_OPTIONS="-XX:+UseContainerSupport -XX:MaxRAMPercentage=70.0 -XX:+ExitOnOutOfMemoryError"` so 30% of container memory remains reserved for off-heap Netty/Arrow/Python allocations (preventing Linux cgroup `Exit Code 137` OOMKills).
   - Spark shuffle directories (`spark.local.dir`) mount onto **ephemeral NVMe node disks** or bounded `emptyDir` (`sizeLimit`) rather than the OS root disk (`DiskPressure` prevention).
3. **Keyless Entra Workload Identity for Pods**: Replace legacy `aad-pod-identity` with **AKS Workload Identity** (`azure.workload.identity/use: "true"`), projecting short-lived OIDC service account tokens exchanged directly with Microsoft Entra ID for ADLS Gen2 and Key Vault CSI secret mounting.

### Production `SparkApplication` CRD Blueprint (AKS + Workload Identity + AQE)
```yaml
apiVersion: sparkoperator.k8s.io/v1beta2
kind: SparkApplication
metadata:
  name: silver-payments-enrichment
  namespace: data-platform-prod
spec:
  type: Python
  pythonVersion: "3"
  mode: cluster
  image: "acrdataopsprod.azurecr.io/spark-delta:3.5.2"
  imagePullPolicy: IfNotPresent
  mainApplicationFile: "local:///opt/spark/work-dir/silver_payments.py"
  sparkVersion: "3.5.2"
  restartPolicy:
    type: OnFailure
    onFailureRetries: 2
    onFailureRetryInterval: 30
  sparkConf:
    "spark.sql.adaptive.enabled": "true"
    "spark.sql.adaptive.skewJoin.enabled": "true"
    "spark.kubernetes.memoryOverheadFactor": "0.25"
    "spark.hadoop.fs.azure.account.auth.type.stlakehouseprod.dfs.core.windows.net": "OAuth"
  driver:
    cores: 2
    memory: "4g"
    serviceAccount: sa-spark-payments-prod   # Bound to Entra UAMI via Federated Identity
    labels:
      azure.workload.identity/use: "true"
    nodeSelector:
      workload: driver-ondemand
  executor:
    cores: 4
    instances: 6
    memory: "12g"
    labels:
      azure.workload.identity/use: "true"
    tolerations:
      - key: "workload"
        operator: "Equal"
        value: "spark-executor"
        effect: "NoSchedule"
    nodeSelector:
      workload: spark-spot-nvme
```

---

## 3. Trade-Offs & Production Hardening

| Architecture Dimension | Design Choice | Primary Trade-Off | Mitigating Control |
| :--- | :--- | :--- | :--- |
| **GitOps Sync Model** | Pull-based Flux v2 / Argo CD | Slight sync lag (1–3 min) vs push CI | Webhook trigger from Azure Pipelines after ACR image push |
| **Compute Economics** | Azure Spot VM user pool for Executors | Up to 70% savings vs Spot eviction risk | Keep Drivers on On-Demand pool; enable Spark Dynamic Allocation + graceful decommission |
| **Pod QoS & Eviction** | `Guaranteed` QoS (`requests == limits`) on Drivers/Schedulers | Higher baseline reservation cost | Right-size via VPA recommendations; use `Burstable` only for stateless workers |
| **Secret Injection** | Azure Key Vault Secrets Store CSI Driver | Extra CSI DaemonSet complexity | Zero secrets stored in Kubernetes `etcd` Secrets; auto-rotation enabled |

---

## 4. Verification & Observability

- **Container Insights & Prometheus Scrape**: Alert when `container_memory_working_set_bytes / kube_pod_container_resource_limits > 0.85` or when `kube_pod_container_status_terminated_reason{reason="OOMKilled"}` increments.
- **GitOps Drift Health**: Assert Flux `Kustomization` / `HelmRelease` readiness in post-deployment checks (`flux get kustomizations --namespace flux-system`) and alert on `Ready=False`.
- **Supply Chain Gate**: Enforce AKS **Azure Policy (Gatekeeper)** blocking pods from pulling unverified public Docker Hub images (`allowed-container-registries: acrdataopsprod.azurecr.io`).
