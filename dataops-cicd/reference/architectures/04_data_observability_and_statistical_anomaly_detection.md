# 🏛️ Architecture 04: Data Observability & Statistical Anomaly Detection

![Enterprise Lakehouse FinOps & Cloud Cost Optimization](../../../assets/whiteboards/lakehouse_finops_cost_optimization.webp)
> *Architectural Blueprint: [Enterprise Lakehouse FinOps & Cloud Cost Optimization](../../docs/whiteboard_diagrams/README.md#enterprise-lakehouse-finops--cloud-cost-optimization).*

![Stateful Streaming Failure Recovery & Dead-Letter Queue (DLQ) Remediation](../../../assets/whiteboards/streaming_dlq_recovery_flow_architecture.webp)
> *Architectural Blueprint: [Stateful Streaming Failure Recovery & Dead-Letter Queue (DLQ) Remediation](../../docs/whiteboard_diagrams/README.md#stateful-streaming-failure-recovery--dead-letter-queue-dlq-remediation).*

> **Domain**: Data Observability, SRE & Telemetry Engineering  
> **Target Audience**: SREs, Data Platform Architects, Senior DataOps Engineers  
> **Overview**: Unified observability architecture integrating Azure Monitor, Log Analytics KQL, OpenLineage / Microsoft Purview, and seasonality-aware statistical anomaly detection (3-sigma Z-score & 1.5x IQR) across the Five Pillars of Data Observability.

---

## 1. Five-Pillar Telemetry & Statistical Anomaly Architecture

Static threshold alerts (`row_count < 100000`) generate massive weekend false-positive storms, eroding on-call trust. This architecture centralizes operational logs (`ADFActivityRun`, `AzureDiagnostics`, `DatabricksJobs`, `ContainerLogV2`) and data-plane lineage (`OpenLineage` + `Lakehouse Monitoring`) into a single **Azure Log Analytics** plane evaluated by dynamic statistical detectors:

```mermaid
flowchart TD
    subgraph Sources["1. Data & Platform<br/>Telemetry<br/>Producers"]
        direction TB
        ADF["Azure Data Factory &<br/>Logic Apps (Diagnostic<br/>Settings)"]
        DBX["Azure Databricks /<br/>Spark (OpenLineage +<br/>System Tables)"]
        SQL["Azure SQL Database<br/>(Query Store + Audit<br/>Events)"]
        AKS["AKS / Self-Hosted<br/>Agents (Container<br/>Insights + Prometheus)"]
    end

    subgraph Collection["2. Unified Observability<br/>Plane"]
        direction TB
        LAW["Azure Log Analytics<br/>Workspace (Central KQL<br/>Store + 90d Retention)"]
        Purview["Microsoft Purview /<br/>OpenLineage<br/>(Column-Level Impact<br/>Graph)"]
    end

    subgraph AnomalyEngine["3. Statistical Detection<br/>& Correlation"]
        direction TB
        Seasonal["Same-Weekday Baseline<br/>Window (14-Day Rolling<br/>IQR and 3-Sigma)"]
        Freshness["Schedule-Aware SLA<br/>Evaluator (Batch<br/>Completion Windows)"]
        RootCause["Topology Correlator<br/>(Suppress Child<br/>Cascade Noise)"]
    end

    subgraph Action["4. Alert Routing & FinOps<br/>Feedback"]
        direction TB
        AG["Azure Monitor Action<br/>Groups (PagerDuty<br/>SEV-1 / Teams SEV-2)"]
        Workbook["Azure Monitor<br/>Workbooks & FinOps<br/>Cost-Per-Pipeline View"]
    end

    ADF --> LAW
    DBX --> LAW
    DBX --> Purview
    SQL --> LAW
    AKS --> LAW
    LAW --> Seasonal --> RootCause
    LAW --> Freshness --> RootCause
    Purview --> RootCause
    RootCause --> AG
    LAW --> Workbook
    Sources ~~~ Collection ~~~ AnomalyEngine ~~~ Action
```

---

## 2. Low-Level Mechanics & Operational Invariants

### The Five Pillars of Data Observability
1. **Freshness**: End-to-end SLA latency from source commit to Gold/SQL availability, evaluated against cron/schedule windows rather than constant polling.
2. **Volume**: Row count and byte deltas evaluated using **same-day-of-week** rolling statistics (`14`-day / `8`-week weekday cohorts) so bank holidays and weekend troughs do not false-page.
3. **Schema**: Automated detection of unexpected column drops, type changes, or nullability shifts before downstream consumers break.
4. **Distribution**: Null ratio, cardinality, mean, and quantile drift (`KS-test` / `PSI` / `IQR`) tracked via Databricks Lakehouse Monitoring or Soda/GX.
5. **Lineage (OpenLineage -> Purview)**: Real-time upstream-to-downstream dependency graph enabling root-cause correlation—if an upstream Bronze ingestion fails, mute the 20 downstream Gold freshness pages automatically.

### Production Implementation: Same-Weekday IQR & Z-Score Detector (Python + KQL)

#### Azure Monitor Scheduled Query Rule (KQL)
```kusto
// Detect abnormal row-count drop or spike using 28-day same-weekday 3-sigma baseline
let targetDay = dayofweek(now());
let baseline = ADFActivityRun
| where TimeGenerated between (ago(29d) .. ago(1d))
| where dayofweek(TimeGenerated) == targetDay
| where PipelineName == "pl_gold_settlements" and Status == "Succeeded"
| summarize DailyRows = sum(todouble(Output.rowsCopied)) by bin(TimeGenerated, 1d);
let stats = baseline | summarize MeanRows = avg(DailyRows), StdRows = stdev(DailyRows);
ADFActivityRun
| where TimeGenerated > ago(1d)
| where PipelineName == "pl_gold_settlements" and Status == "Succeeded"
| summarize TodayRows = sum(todouble(Output.rowsCopied))
| extend MeanRows = toscalar(stats | project MeanRows), StdRows = toscalar(stats | project StdRows)
| extend ZScore = iif(StdRows > 0, (TodayRows - MeanRows) / StdRows, 0.0)
| where ZScore < -3.0 or ZScore > 3.0
```

#### OpenLineage Event Emission (Spark / Databricks)
```properties
# Emit OpenLineage run/dataset facets to Purview or Marquez HTTP collector
spark.extraListeners=io.openlineage.spark.agent.OpenLineageSparkListener
spark.openlineage.transport.type=http
spark.openlineage.transport.url=https://<LINEAGE_COLLECTOR_INTERNAL_URL>
spark.openlineage.namespace=prod-lakehouse-weu
```

#### Seasonality-Safe IQR Anomaly Helper (Python)
```python
import numpy as np

def evaluate_iqr_bounds(
    weekday_history: list[float], observed: float, factor: float = 1.5
) -> dict[str, float | bool]:
    """Return anomaly flag and dynamic Tukey IQR bounds for noisy batch counts."""
    q25, q75 = np.percentile(weekday_history, [25, 75])
    iqr = q75 - q25
    lower = max(0.0, float(q25 - factor * iqr))
    upper = float(q75 + factor * iqr)
    return {
        "is_anomaly": observed < lower or observed > upper,
        "lower_bound": lower,
        "upper_bound": upper,
        "observed": observed,
    }
```

---

## 3. Trade-Offs & Production Hardening

| Architecture Dimension | Design Choice | Primary Trade-Off | Mitigating Control |
| :--- | :--- | :--- | :--- |
| **Statistical Method** | Same-weekday IQR + 3-sigma Z-score | Requires 14–28 days cold-start history | Fall back to relative % bounds (`+/- 40%`) during first 14 days |
| **Telemetry Cost** | Centralized Log Analytics with Ingestion Transforms | Log Analytics GB ingestion cost on verbose Spark logs | Filter debug/info logs at DCR; keep errors, job metrics, and audits |
| **Alert Reliability** | Multi-receiver Action Groups + Service Health alerts | Extra Terraform configuration per domain | Deploy standard `azurerm_monitor_action_group` + Service Health via Landing Zone IaC |
| **Alert Noise Control** | 7-day silent shadow mode before paging | 1-week delay in enabling new paging alerts | Mandatory CI/shadow gate before promoting any rule to `Severity 1` |

---

## 4. Verification & Observability

- **Alert Hygiene KPI**: Track **Actionable Alert Ratio** (`Actionable Pages / Total Pages`) weekly; enforce threshold `>= 85%` and auto-review any rule firing `> 3` false positives in 14 days.
- **Dead-Man's Switch**: Run a daily Logic App / Azure Monitor canary verifying Log Analytics ingestion lag (`< 5 minutes`) and Action Group webhook delivery.
- **FinOps Correlation**: Join `DatabricksBilling` / `AzureConsumption` tags with `PipelineRunId` in Azure Monitor Workbooks to alert on cost-per-GB anomalies alongside latency regressions.
