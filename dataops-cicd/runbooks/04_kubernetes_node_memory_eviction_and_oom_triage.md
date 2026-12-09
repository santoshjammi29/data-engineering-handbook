# 🚨 Production Runbook 04: Kubernetes Worker OOMKilled & Pod Eviction Triage (AKS)

> **Incident Severity**: `SEV-1`  
> **Domain**: Kubernetes & Distributed Compute Infrastructure  
> **Target Systems**: Azure Kubernetes Service (AKS), Spark-on-K8s, Airflow KubernetesExecutor / CeleryExecutor, Self-Hosted Azure DevOps Agent Pods  
> **Objective**: Diagnose `OOMKilled` (`Exit Code 137`) and `Evicted` (`DiskPressure` / `MemoryPressure`) pod failures, align JVM/Python memory limits with Linux cgroup bounds, and restore cluster stability.

---

## Emergency Decision Tree

```mermaid
flowchart TD
    Alert["SEV-1 Alert: AKS Pod<br/>Terminated<br/>ExitCode 137 or<br/>Status<br/>Evicted"] --> DescribePod["Step 1: Run kubectl<br/>describe pod"]
    DescribePod --> ReasonCheck{"Termination or<br/>Eviction<br/>Reason?"}

    ReasonCheck -->|"OOMKilled (Exit Code<br/>137)"| CheckLimit{"Container vs Node<br/>Memory Limit?"}
    ReasonCheck -->|"Evicted<br/>(DiskPressure)"| EphemeralFull["Node Ephemeral OS Disk<br/>or Spark Scratch Full"]
    ReasonCheck -->|"Evicted<br/>(MemoryPressure)"| NodePressure["BestEffort / Burstable<br/>Pods Evicted by Kubelet"]

    CheckLimit -->|"JVM Heap +<br/>Off-Heap<br/>Exceeded Limit"| TuneJVM["Set<br/>-XX:MaxRAMPercentage=75.0<br/>Account for<br/>Python/PyArrow Off-Heap"]
    CheckLimit -->|"Data Skew / Driver<br/>Collect"| FixSpark["Eliminate collect() and<br/>Enable AQE Skew Join"]

    EphemeralFull --> ExpandDisk["Use NVMe Ephemeral OS<br/>Disk / PVC Scratch and<br/>Prune Dead Containers"]
    NodePressure --> SetQoS["Enforce Guaranteed QoS<br/>requests == limits"]
```

---

## 1. Incident Description

Data platform workloads on **Azure Kubernetes Service (AKS)**—including Spark executors/drivers, Airflow workers, dbt runners, and containerized Azure DevOps build agents—frequently crash with `Exit Code 137` (`SIGKILL` from Linux kernel cgroup OOM killer) or transition to `Evicted` when `kubelet` reclaims node memory or ephemeral disk.

A classic root cause in JVM/Python containers is mismatch between container memory limits and runtime allocators:
- JVMs without container-aware flags ignore cgroup limits or consume 100% of memory for heap, leaving zero headroom for Netty/PyArrow off-heap buffers and native Python `malloc` frames.
- Spark shuffle spill (`spark.local.dir`) fills the AKS node OS disk, triggering `DiskPressure` taint and mass pod eviction across unrelated workloads.

---

## 2. Severity Classification

| Severity | Criteria | Response SLA | Notification Channel |
| :--- | :--- | :--- | :--- |
| **`SEV-1` (Critical)** | Production AKS node pool experiencing cascading `Evicted` / `NotReady` states, or critical ETL / self-hosted CI agents continuously crash-looping (`CrashLoopBackOff`). | 15 minutes | PagerDuty + AKS Platform On-Call |
| **`SEV-2` (High)** | Single Spark job or Airflow DAG task repeatedly failing with `Exit Code 137` without destabilizing shared nodes. | 30 minutes | `#dataops-alerts` + Pipeline Owner |
| **`SEV-3` (Medium)** | Non-critical dev/test pods throttled or evicted during peak cluster utilization. | 4 hours | Team MS Teams / Slack channel |

---

## 3. Symptoms

- `kubectl get pods` displays `OOMKilled`, `CrashLoopBackOff`, or `Evicted`.
- `kubectl describe pod` shows:
  ```text
  Last State:     Terminated
    Reason:       OOMKilled
    Exit Code:    137
  ```
  or:
  ```text
  Status:         Failed
  Reason:         Evicted
  Message:        The node was low on resource: ephemeral-storage.
  ```
- Azure Pipelines containerized jobs abruptly disconnect with `We stopped hearing from agent...` because the underlying AKS agent pod was `OOMKilled`.

---

## 4. Immediate Containment

1. **Stop Cascading Retries**: Pause retry loops on the crashing SparkApplication or Airflow DAG so it does not repeatedly trigger node-wide `MemoryPressure`.
2. **Isolate Noisy Neighbor Nodes**: If a specific AKS node is under `DiskPressure` or `MemoryPressure`, `cordon` it immediately to stop new pods from scheduling onto it while investigating.
3. **Clean Up Evicted Pod Tombstones**: Remove failed `Evicted` pods after capturing their describe output so API server etcd and dashboard views stay clean.
4. **Scale AKS Node Pool Temporarily**: If production workloads are starved of memory, bump the target AKS user node pool count via Azure CLI.

---

## 5. Diagnostic Commands

### Bash (`kubectl` Pod & Node Inspection)
```bash
# 1. Inspect termination reason, exit code, and resource limits
kubectl describe pod <POD_NAME> -n <NAMESPACE> | grep -A 12 "Last State"

# 2. Check node conditions (MemoryPressure, DiskPressure, PIDPressure)
kubectl describe nodes | grep -E "Name:|MemoryPressure|DiskPressure|Allocated resources" -A 5

# 3. Inspect real-time pod memory/CPU consumption via metrics-server
kubectl top pods -n <NAMESPACE> --sort-by=memory

# 4. List all Evicted pods across the data namespace
kubectl get pods -n <NAMESPACE> --field-selector=status.phase=Failed -o wide
```

### Azure CLI (AKS Node Pool Health & Scale Check)
```bash
# Inspect AKS node pools, VM SKUs, OS disk type, and autoscaler bounds
az aks nodepool list \
  --resource-group "<RG_NAME>" \
  --cluster-name "<AKS_CLUSTER_NAME>" \
  --query "[].{Name:name, VMSize:vmSize, Count:count, Min:minCount, Max:maxCount, OsDiskType:osDiskType, Mode:mode}" \
  -o table

# Emergency scale-out of user node pool for memory relief
az aks nodepool scale \
  --resource-group "<RG_NAME>" \
  --cluster-name "<AKS_CLUSTER_NAME>" \
  --name "<USER_NODEPOOL>" \
  --node-count 6
```

### PowerShell (Filter OOMKilled Events Across Namespaces)
```powershell
kubectl get events --all-namespaces --field-selector reason=OOMKilling -o json |
  ConvertFrom-Json |
  Select-Object -ExpandProperty items |
  Select-Object lastTimestamp, @{n="Pod";e={$_.involvedObject.name}}, message
```

---

## 6. Logs and Telemetry to Inspect

- **Previous Container Logs**:
  ```bash
  kubectl logs <POD_NAME> -n <NAMESPACE> --previous --tail=200
  ```
- **Azure Monitor Container Insights (Log Analytics KQL)**:
  ```kusto
  Perf
  | where TimeGenerated > ago(2h)
  | where ObjectName == "K8SContainer" and CounterName == "memoryWorkingSetBytes"
  | summarize MaxMemGB = max(CounterValue) / 1073741824.0 by InstanceName, bin(TimeGenerated, 5m)
  | order by MaxMemGB desc
  ```
- **Kubernetes Events (`kube_pod_container_status_terminated_reason`)**: Query Prometheus / Azure Managed Grafana for `reason="OOMKilled"` and `container_memory_working_set_bytes / kube_pod_container_resource_limits` ratios.

---

## 7. Root Cause Possibilities

1. **Missing JVM Container Headroom**: JVM heap defaulted to an unbounded percentage or `Xmx` matched the full container limit (`8Gi`), leaving zero headroom for off-heap (`DirectByteBuffer`, Netty shuffle, Arrow) and causing cgroup OOM.
2. **PySpark / Driver `.collect()` or `.toPandas()`**: A Python job pulled gigabytes of distributed rows onto the single driver pod.
3. **Data Skew / Partition Explosion**: A skewed join key forced 90% of shuffle data onto a single Spark executor pod.
4. **Ephemeral Storage Exhaustion**: Spark shuffle spill or unrotated container logs filled `/tmp` on the node OS disk (`DiskPressure`).

---

## 8. Recovery Steps

### Step 1: Configure Container-Safe JVM + Off-Heap Headroom (Production Pod Spec)
```yaml
apiVersion: v1
kind: Pod
metadata:
  name: dataops-worker-pod
  namespace: data-platform
spec:
  containers:
    - name: worker
      image: "<ACR_NAME>.azurecr.io/dataops-worker:2.9.1"
      env:
        - name: JAVA_TOOL_OPTIONS
          value: "-XX:+UseContainerSupport -XX:MaxRAMPercentage=70.0 -XX:+ExitOnOutOfMemoryError"
        - name: SPARK_LOCAL_DIRS
          value: "/mnt/spark-scratch"
      resources:
        requests:
          memory: "8Gi"
          cpu: "2"
          ephemeral-storage: "20Gi"
        limits:
          memory: "8Gi"    # Guaranteed QoS (requests == limits) prevents kubelet eviction
          cpu: "4"
          ephemeral-storage: "40Gi"
      volumeMounts:
        - name: spark-scratch
          mountPath: /mnt/spark-scratch
  volumes:
    - name: spark-scratch
      emptyDir:
        sizeLimit: "30Gi"
```

### Step 2: Tune Spark-on-K8s Overhead & AQE
```text
--conf spark.kubernetes.memoryOverheadFactor=0.25
--conf spark.sql.adaptive.enabled=true
--conf spark.sql.adaptive.skewJoin.enabled=true
```

### Step 3: Prune Evicted Pods & Uncordon Recovered Nodes
```bash
# Clean up Evicted pods safely
kubectl delete pods -n <NAMESPACE> --field-selector=status.phase=Failed

# Uncordon node once DiskPressure / MemoryPressure clears
kubectl uncordon <NODE_NAME>
```

---

## 9. Validation Steps

- [ ] Re-run workload and observe `kubectl top pod` remaining below 80% of `limits.memory`.
- [ ] Confirm `kubectl describe pod` reports `QoS Class: Guaranteed` for critical stateful/worker pods.
- [ ] Verify AKS node conditions show `MemoryPressure=False` and `DiskPressure=False`.
- [ ] Confirm zero `OOMKilled` events in Azure Monitor Container Insights over the next batch cycle.

---

## 10. Prevention Measures

- **Use `Ephemeral` NVMe OS Disks / Dedicated Scratch Pools**: Provision AKS Spark/data user node pools with memory-optimized VM SKUs (`Standard_E8ds_v5` / `E16ds_v5`) and local NVMe temp disks for shuffle spill.
- **Enforce Resource Quotas & LimitRanges**: Require every pod in `data-platform` to define `requests` and `limits` (`Guaranteed` QoS for Spark drivers and Azure DevOps agents).
- **Pre-Emptive Alerts**: Configure Azure Monitor alert when `memoryWorkingSetBytes / memoryLimitBytes > 0.85` for 5 consecutive minutes.

---

## 11. Escalation Criteria

- Escalate to **AKS Platform Lead & Cloud Infrastructure Team (`SEV-1`)** if:
  - Multiple AKS nodes enter `NotReady` simultaneously or Cluster Autoscaler fails to provision replacement nodes (subnet IP exhaustion / vCPU quota limit).
  - Control plane API latency exceeds 5 seconds or `kube-system` CoreDNS pods are evicting.

---

## 12. Post-Incident Review Template

```markdown
## Post-Incident Review: AKS OOMKilled / Pod Eviction
- **Incident ID**: INC-YYYY-XXXX
- **AKS Cluster / Namespace / Node Pool**: `<cluster> / <namespace> / <nodepool>`
- **Exit Code / Reason**: [137 OOMKilled / Evicted DiskPressure / Evicted MemoryPressure]
- **Root Cause**: [Unbounded JVM / Off-heap Python spike / Skewed join / Shuffle disk full]
- **Action Items**:
  1. [ ] Update Helm chart memory limits and `MaxRAMPercentage=70.0`.
  2. [ ] Add dedicated `emptyDir` sizeLimit or Azure Disk PVC for scratch spill.
  3. [ ] Tune Azure Monitor container memory alert threshold.
```
