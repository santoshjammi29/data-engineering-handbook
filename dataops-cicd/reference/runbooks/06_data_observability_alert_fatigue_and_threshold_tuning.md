# 🚨 Production Runbook 06: Data Observability Alert Fatigue & Dynamic Threshold Tuning

> **Incident Severity**: `SEV-2`  
> **Domain**: Data Observability, SRE & Telemetry Tuning  
> **Target Systems**: Azure Monitor, Log Analytics (KQL), Databricks Lakehouse Monitoring, Datadog, Prometheus, Elementary  
> **Objective**: Eliminate noisy false-positive alert storms by auditing firing rules, implementing schedule-aware SLA windows, and replacing static thresholds with 14-day IQR / 3-sigma statistical anomaly detection.

---

## Emergency Decision Tree

```mermaid
flowchart TD
    Alert["SEV-2 Alert: On-Call Alert Fatigue<br/>Over 20 False Positives per Day"] --> QueryTop["Step 1: Rank Top Noisy Rules in<br/>Azure Monitor / Datadog"]
    QueryTop --> RuleType{"Failing Alert<br/>Pattern?"}

    RuleType -->|"Static Row Count Fails<br/>Weekends / Holidays"| DynamicIQR["Switch to 14-Day Moving IQR or<br/>3-Sigma Baseline"]
    RuleType -->|"Static Freshness Fires<br/>Before Batch Window"| ScheduleSLA["Align Alert Window to<br/>Expected Cron / ADF<br/>Trigger SLA"]
    RuleType -->|"Duplicate Alerts for<br/>Same Upstream Failure"| CorrelateParent["Mute Child Alerts and Alert Only on<br/>Root-Cause Upstream Gate"]

    DynamicIQR --> ShadowTest["Run 7-Day Silent Shadow Validation"]
    ScheduleSLA --> ShadowTest
    CorrelateParent --> ShadowTest
    ShadowTest --> DeployRule["Promote Tuned Rule via<br/>Terraform / Bicep PR"]
```

---

## 1. Incident Description

When data observability rules rely on rigid static thresholds (e.g., `daily_row_count < 1,000,000` or `freshness_lag_minutes > 60`), normal business seasonality—weekends, public holidays, month-end close spikes, or scheduled maintenance windows—triggers dozens of false-positive pages per day.

Alert fatigue directly degrades production reliability: engineers begin ignoring or auto-acknowledging PagerDuty/Teams alerts, causing genuine `SEV-1` data corruption or silent pipeline stalls to be missed.

---

## 2. Severity Classification

| Severity | Criteria | Response SLA | Notification Channel |
| :--- | :--- | :--- | :--- |
| **`SEV-1` (Critical)** | Alert storm saturated incident webhook / Action Group throttling, causing real `SEV-1` outages to be dropped or delayed. | 15 minutes | PagerDuty + SRE On-Call |
| **`SEV-2` (High)** | On-call engineer receiving > 15 non-actionable alerts per shift, or a single broken rule paging every 5 minutes. | 30 minutes | `#dataops-sre` + Alert Rule Owner |
| **`SEV-3` (Medium)** | Low-urgency email/Teams warning rules exhibiting > 30% false-positive rate over 14 days. | 4 hours | Observability backlog |

---

## 3. Symptoms

- PagerDuty / MS Teams `#dataops-alerts` receives repetitive pages every Saturday/Sunday morning for `Silver/Gold Volume Below Threshold`.
- Azure Monitor Action Group logs show `Notification throttled` or repeated `Fired` -> `Resolved` flapping cycles (`flapping alerts`).
- Engineers mute Slack/Teams alert channels manually to focus on daily work.

---

## 4. Immediate Containment

1. **Silence Flapping Rule Safely**: Put a time-boxed **Alert Processing Rule (Suppression)** in Azure Monitor (e.g., 24 hours) on the confirmed noisy rule—never delete production alerting without logging a tracking ticket.
2. **Verify Real Pipeline Health First**: Before suppressing any alert, confirm the underlying ADF pipeline, Databricks job, and Gold tables actually succeeded for the current business date.
3. **Deduplicate Symptom Alerts**: Route downstream consumer table freshness alerts to a lower-priority digest channel while keeping the root ingestion gate as the paging alert.

---

## 5. Diagnostic Commands

### Azure CLI (Audit Firing Azure Monitor Alerts & Action Groups)
```bash
# 1. List top firing Azure Monitor alerts in the last 7 days
az monitor alert list --resource-group "<RG_NAME>" -o table

# 2. Query fired alert history via Azure Resource Graph / Monitor REST
az rest --method get \
  --url "https://management.azure.com/subscriptions/<SUBSCRIPTION_ID>/providers/Microsoft.AlertsManagement/alerts?timeRange=7d&api-version=2019-05-05" \
  --query "value[].{Name:name, Severity:properties.essentials.severity, State:properties.essentials.alertState, MonitorCondition:properties.essentials.monitorCondition, Target:properties.essentials.targetResourceName}" \
  -o table
```

### Azure Monitor KQL (Log Analytics Noise & Flapping Audit)
```kusto
// Identify the noisiest Azure Monitor / ADF alerts over the past 14 days
Alert
| where TimeGenerated > ago(14d)
| summarize FireCount = count(), ResolvedCount = countif(AlertState == "Closed") by AlertName, AlertSeverity
| order by FireCount desc
| take 20
```

### Bash (Cross-Cloud Datadog / Prometheus Alert Audit)
```bash
# Inspect top Datadog monitor definitions
curl -s -H "DD-API-KEY: $DD_API_KEY" -H "DD-APPLICATION-KEY: $DD_APP_KEY" \
  "https://api.datadoghq.com/api/v1/monitor" | jq '.[] | {id: .id, name: .name, state: .overall_state}'
```

### PowerShell (Create Time-Boxed Azure Monitor Alert Suppression Rule)
```powershell
# Suppress non-actionable flapping alert for 24h while tuning threshold
New-AzAlertProcessingRule `
  -Name "suppress-weekend-volume-noise-24h" `
  -ResourceGroupName "<RG_NAME>" `
  -Scope "/subscriptions/<SUBSCRIPTION_ID>/resourceGroups/<RG_NAME>" `
  -ScheduleStartDateTime (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ss") `
  -ScheduleEndDateTime (Get-Date).AddHours(24).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ss") `
  -ConditionAlertRuleIdContains "orders-static-rowcount" `
  -RuleType RemoveAllActionGroups
```

---

## 6. Logs and Telemetry to Inspect

- **Log Analytics `Alert` & `ADFActivityRun` Tables**: Compare alert trigger timestamps against actual ADF pipeline start/finish schedules to spot misaligned evaluation windows.
- **Databricks `system.lakehouse_monitoring` Drift Metrics**: Review `rolling_mean`, `stddev`, and day-of-week distribution metrics to differentiate normal cyclical dips from genuine anomalies.
- **Incident Tracker Metrics**: Calculate **Actionability Ratio** (`Actionable Alerts / Total Pages`) per rule over the past 30 days.

---

## 7. Root Cause Possibilities

1. **Static Threshold on Seasonal Data**: Financial payment volume drops 70–90% on weekends and bank holidays; a flat threshold triggers false alarms every weekend.
2. **Short Evaluation Window on Long Batch Jobs**: A `5`-minute evaluation frequency with `lookback = 15m` alerts repeatedly while a normal `45`-minute Databricks Spark batch is still running.
3. **Alerting on Transient Retries**: Firing `SEV-1` on the first ADF activity failure even when `retry: 3` succeeds cleanly 90 seconds later.
4. **Cascade Alert Amplification**: One upstream Event Hub lag fires 25 separate downstream Gold table freshness alerts simultaneously.

---

## 8. Recovery Steps

### Step 1: Replace Static KQL Threshold with Statistical Z-Score / Dynamic Baseline
```kusto
// Azure Monitor Log Analytics KQL: 14-day same-weekday volume anomaly check
let lookback = 14d;
let currentDayOfWeek = dayofweek(now());
let historical = ADFActivityRun
| where TimeGenerated between (ago(lookback) .. ago(1d))
| where dayofweek(TimeGenerated) == currentDayOfWeek
| where PipelineName == "pl_ingest_payments" and Status == "Succeeded"
| summarize DailyRows = sum(todouble(Output.rowsCopied)) by bin(TimeGenerated, 1d);
let stats = historical | summarize AvgRows = avg(DailyRows), StdRows = stdev(DailyRows);
let today = ADFActivityRun
| where TimeGenerated > ago(1d) and PipelineName == "pl_ingest_payments" and Status == "Succeeded"
| summarize TodayRows = sum(todouble(Output.rowsCopied));
today
| extend AvgRows = toscalar(stats | project AvgRows), StdRows = toscalar(stats | project StdRows)
| where TodayRows < (AvgRows - 3.0 * StdRows)
```

### Step 2: Python IQR Anomaly Detector (Seasonality-Safe)
```python
import numpy as np

def detect_volume_anomaly(
    same_weekday_history: list[int], current_count: int
) -> tuple[bool, float, float]:
    """Compute 1.5x IQR bounds using same-day-of-week historical counts."""
    q75, q25 = np.percentile(same_weekday_history, [75, 25])
    iqr = q75 - q25
    lower_bound = max(0.0, q25 - (1.5 * iqr))
    upper_bound = q75 + (1.5 * iqr)
    is_anomaly = current_count < lower_bound or current_count > upper_bound
    return is_anomaly, lower_bound, upper_bound
```

### Step 3: Alert Only After Final Retry Exhaustion
Configure Azure Monitor scheduled query alerts (`azurerm_monitor_scheduled_query_rules_alert_v2`) to alert on **pipeline run failure** (after retries exhaust) rather than individual intermediate activity transient retries.

---

## 9. Validation Steps

- [ ] Run the new KQL / IQR rule in **7-day shadow mode** (log-only / low-severity Teams channel) before enabling PagerDuty paging.
- [ ] Verify false-positive rate drops by at least 80% over two consecutive weekends.
- [ ] Inject a synthetic zero-row or delayed-batch test in Staging to confirm true anomalies still fire within SLA.

---

## 10. Prevention Measures

- **Alert-as-Code Reviews**: Store all `azurerm_monitor_scheduled_query_rules_alert_v2` definitions in Terraform/Bicep and require an **Actionability & Runbook Link** before merging.
- **Monthly Alert Hygiene Review**: Automatically retire or tune any alert rule with `< 50%` actionability over 30 days.
- **Topology-Aware Routing**: Suppress child downstream freshness alerts automatically when an upstream root pipeline is already in `Failed` state.

---

## 11. Escalation Criteria

- Escalate to **SRE Lead & Platform Engineering Manager (`SEV-2` -> `SEV-1`)** if:
  - Action Group webhook throttling drops production `SEV-1` notifications.
  - Tuning a statistical monitor masks an actual undetected upstream data outage.

---

## 12. Post-Incident Review Template

```markdown
## Post-Incident Review: Alert Fatigue & Threshold Tuning
- **Incident ID**: INC-YYYY-XXXX
- **Noisy Alert Rule(s)**: `<rule_name>`
- **30-Day False Positive Rate**: `<percentage>%`
- **Root Cause**: [Static weekend threshold / Retry noise / Cascade alerts]
- **Remediation Applied**: [Same-weekday 3-sigma KQL / 1.5x IQR / Retry-exhaustion filter]
- **Action Items**:
  1. [ ] Commit tuned alert rule in Terraform IaC with runbook URL.
  2. [ ] Complete 7-day shadow validation before re-enabling paging.
```
