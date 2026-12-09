# 🚨 Production Runbook 16: Azure Monitor Alert Failures & Azure Platform Regional Incidents

> **Incident Severity**: `SEV-1`  
> **Domain**: Cloud Reliability Engineering, SRE & BCDR  
> **Target Systems**: Azure Monitor (Scheduled Query Rules, Metric Alerts, Action Groups), Log Analytics Workspace, Azure Service Health, Azure Resource Health, Paired Region Failover  
> **Objective**: Distinguish localized pipeline/app failures from Azure regional platform incidents, diagnose silent Action Group / alert rule failures, and execute Service Health triage and BCDR failover decisions.

---

## Emergency Decision Tree

```mermaid
flowchart TD
    Alert["SEV-1 Alert: Widespread<br/>Pipeline Failures<br/>or Missing Azure Monitor<br/>Alerts"] --> ScopeCheck{"Check Azure Service<br/>Health<br/>and Resource Health"}

    ScopeCheck -->|"Active Azure<br/>Platform Outage in<br/>Region"| PlatformIncident["Step 1: Confirm Impacted<br/>Services in<br/>Service Health and Open<br/>Sev-A Case"]
    ScopeCheck -->|"Platform Healthy:<br/>Telemetry / Alerting<br/>Broken"| AlertPipeline["Step 1: Inspect Log<br/>Analytics Ingestion,<br/>Alert Rule Status, and<br/>Action Group"]

    PlatformIncident --> BlastRadius{"Impact Exceeds RTO /<br/>Region Down?"}
    BlastRadius -->|"Yes: Regional Data<br/>Service Down"| FailoverPlan["Activate BCDR Runbook:<br/>SQL Failover Group /<br/>RA-GRS Storage /<br/>Secondary Region Pool"]
    BlastRadius -->|"No: Transient<br/>Degradation"| HoldTraffic["Pause Non-Critical<br/>Batches and Monitor<br/>Azure Status Updates"]

    AlertPipeline --> RuleErr{"Telemetry Gap?"}
    RuleErr -->|"Alert Rule Disabled<br/>/ Query Error"| FixRule["Fix KQL Query / Managed<br/>Identity Auth<br/>on Scheduled Query Rule"]
    RuleErr -->|"Action Group Webhook<br/>/ Teams Failed"| FixActionGroup["Verify Action Group<br/>Webhook URL /<br/>TLS / Rate Limits"]
```

---

## 1. Incident Description

Two critical observability and platform failure modes threaten production reliability:
1. **Silent Observability Blind Spots**: An Azure Monitor Scheduled Query Rule (`azurerm_monitor_scheduled_query_rules_alert_v2`) stops firing because its Managed Identity lost `Log Analytics Reader` permission, a Log Analytics daily ingestion cap was hit, or a Logic App / Teams webhook inside an Action Group expired (`401`/`410`/`429`).
2. **Azure Platform / Regional Control-Plane or Data-Plane Incidents**: Underlying Azure services (Azure SQL, ADLS Gen2, ADF, Azure DevOps, Entra ID, or regional networking) experience elevated latency, `503 ServiceUnavailable`, or regional availability zone degradation.

---

## 2. Severity Classification

| Severity | Criteria | Response SLA | Notification Channel |
| :--- | :--- | :--- | :--- |
| **`SEV-1` (Critical)** | Active Azure regional outage impacting production data workloads, OR 100% of production `SEV-1` Action Group notifications failing to page on-call. | 15 minutes | PagerDuty + Incident Commander + Microsoft Support |
| **`SEV-2` (High)** | Single Azure Resource Health `Degraded` / `Unavailable` warning or Log Analytics workspace nearing daily ingestion cap. | 30 minutes | `#platform-incidents` + SRE On-Call |
| **`SEV-3` (Medium)** | Non-production alert rule failing evaluation due to renamed KQL table/column. | 4 hours | SRE backlog |

---

## 3. Symptoms

- Multiple unrelated pipelines (ADF, Databricks, Azure SQL, Azure DevOps) fail simultaneously with `503 Service Unavailable`, `TransientFault`, or ARM `GatewayTimeout` across a single Azure region (e.g., `westeurope` / `eastus2`).
- PagerDuty / MS Teams receives **zero** alerts despite engineers observing pipeline failures manually in Azure Portal (**Silent Alert Failure**).
- Azure Monitor Alert Rule status shows `Disabled` or `Evaluation failed (InsufficientAccessPermissions)` in Activity Log.
- Log Analytics queries return truncated results or `Data ingestion stopped due to daily cap reached`.

---

## 4. Immediate Containment

1. **Check Azure Service Health Immediately**: Before debugging application code during a multi-service spike, verify **Azure Service Health** (`az rest` or Portal) to avoid wasting critical minutes debugging a Microsoft-side regional outage.
2. **Verify Secondary Paging Path**: If MS Teams / Slack webhook inside an Action Group is failing, verify **PagerDuty / SMS / Voice** backup receiver in the Action Group is firing cleanly.
3. **Lift Log Analytics Daily Cap (If Hit)**: Temporarily raise or remove the Log Analytics workspace daily GB cap if an incident log surge dropped critical diagnostic telemetry.

---

## 5. Diagnostic Commands

### Azure CLI (Check Service Health, Resource Health, Alert Rules & Log Analytics Cap)
```bash
# 1. Query active Azure Service Health events affecting your subscription
az rest --method get \
  --uri "https://management.azure.com/subscriptions/<SUBSCRIPTION_ID>/providers/Microsoft.ResourceHealth/events?api-version=2022-10-01&%24filter=Properties/EventType eq 'ServiceIssue'" \
  --query "value[].{Title:properties.title, Status:properties.status, Level:properties.level, ImpactedServices:properties.impact[].impactedService}" \
  -o table

# 2. Check Resource Health availability state of critical resources (SQL / ADF / Key Vault)
az rest --method get \
  --uri "https://management.azure.com/subscriptions/<SUBSCRIPTION_ID>/providers/Microsoft.ResourceHealth/availabilityStatuses?api-version=2022-10-01" \
  --query "value[?properties.availabilityState!='Available'].{ResourceId:id, State:properties.availabilityState, Summary:properties.summary}" \
  -o table

# 3. Inspect Scheduled Query Alert Rules for disabled state or evaluation issues
az monitor scheduled-query list \
  --resource-group "<MONITOR_RG>" \
  --query "[].{Name:name, Enabled:enabled, Severity:severity, EvalFreq:evaluationFrequency, Window:windowSize}" \
  -o table

# 4. Check Log Analytics Workspace daily ingestion cap and retention
az monitor log-analytics workspace show \
  --resource-group "<MONITOR_RG>" \
  --workspace-name "<LAW_NAME>" \
  --query "{name:name, dailyQuotaGb:workspaceCapping.dailyQuotaGb, quotaNextReset:workspaceCapping.quotaNextResetTime, status:workspaceCapping.dataIngestionStatus}" \
  -o json
```

### Azure Monitor KQL (Audit Alert Evaluation Failures & Diagnostic Ingestion Spikes)
```kusto
// 1. Check Azure Activity Log for failing Alert Rule evaluations or Action Group errors
AzureActivity
| where TimeGenerated > ago(6h)
| where OperationNameValue has_any ("Microsoft.Insights/scheduledQueryRules", "Microsoft.Insights/actionGroups")
| where ActivityStatusValue == "Failed"
| project TimeGenerated, OperationNameValue, Properties, Caller
| order by TimeGenerated desc

// 2. Identify top Log Analytics tables driving unexpected ingestion cap consumption
Usage
| where TimeGenerated > ago(24h)
| summarize TotalGB = sum(Quantity) / 1000.0 by DataType, IsBillable
| order by TotalGB desc
```

### PowerShell (Test Action Group Notification Delivery)
```powershell
# Trigger a synthetic Action Group test notification to verify PagerDuty / Email / Webhook delivery
Test-AzActionGroup `
  -ResourceGroupName "<MONITOR_RG>" `
  -ActionGroupName "<ACTION_GROUP_NAME>" `
  -AlertType "servicehealth" `
  -Receiver @(
    @{ Name = "PagerDutyReceiver"; ReceiverType = "Webhook" }
  )
```

### Bash (Check Azure Status RSS / Azure DevOps Status API)
```bash
# Check Azure DevOps global service status API cleanly from terminal
curl -s "https://status.dev.azure.com/_apis/status/health?api-version=7.1-preview.1" | jq '{status: .status.health, message: .status.message, affectedGeographies: [.services[].geographies[] | select(.health != "healthy")]}'
```

---

## 6. Logs and Telemetry to Inspect

- **Azure Service Health (`ServiceIssues`, `PlannedMaintenance`, `HealthAdvisories`)**: Provides official Microsoft incident tracking ID (`TrackingId`), impacted regions, and ETA updates.
- **Azure Monitor `AzureActivity` Table**: Captures scheduled query rule execution failures (`Query execution failed`, `Unauthorized`) and Action Group webhook HTTP errors.
- **Log Analytics `Usage` & `Operation` Tables**: Reveals `Daily data cap reached` warnings or noisy debug logging loops saturating workspace quotas.

---

## 7. Root Cause Possibilities

1. **Azure Regional / Service Outage**: Upstream Azure control-plane (ARM, Entra ID, AzDO) or data-plane (SQL, Storage, ADF) regional degradation outside customer control.
2. **Broken Alert Rule Identity / Query Syntax**: Scheduled query rule's Managed Identity lacks `Log Analytics Reader` on the target workspace, or a referenced table/column changed.
3. **Action Group Webhook Deprecation / Throttling**: Legacy Office 365 Connectors retired or MS Teams incoming webhook URL expired, silently dropping alert payloads (`410 Gone`).
4. **Log Analytics Daily Cap Tripped**: Runaway container debug logging exhausted `dailyQuotaGb`, halting ingestion of `ADFActivityRun` and `SQLSecurityAuditEvents` so alerts never match.

---

## 8. Recovery Steps

### Path A: Azure Monitor Alert / Action Group Repair
1. **Fix Daily Cap Emergency**:
   ```bash
   az monitor log-analytics workspace update \
     --resource-group "<MONITOR_RG>" \
     --workspace-name "<LAW_NAME>" \
     --quota -1   # Remove hard cap temporarily during incident, or raise safely
   ```
2. **Repair Scheduled Query Rule Identity**: Grant the rule's Managed Identity `Log Analytics Reader` on `<LAW_NAME>` and re-enable the rule (`--disabled false`).
3. **Replace Deprecated Webhook**: Migrate legacy Office 365 webhook connectors in Action Groups to **Microsoft Teams Workflows / Logic App Action** or PagerDuty Events v2 integration, then verify via `Test-AzActionGroup`.

### Path B: Azure Platform Incident Triage & BCDR Failover
1. **Open Priority Support Ticket**: Capture the exact Service Health `TrackingId`, affected `SubscriptionId`, `CorrelationId`, and UTC timestamps; open a **Sev-A** Azure Support case referencing the Tracking ID.
2. **Evaluate Failover Threshold**: Do **not** trigger hasty cross-region failover for a 10-minute transient blip; activate BCDR failover only when Incident Commander confirms outage duration approaches SLA/RTO breach:
   - **Azure SQL Failover Group**: Execute planned/forced failover to paired secondary region only after verifying RPO lag.
   - **ADLS Gen2 (RA-GRS / GZRS)**: Switch read-only workloads to `-secondary` endpoint or execute Microsoft-managed storage failover only for prolonged total region loss.
   - **Azure DevOps Agents**: Redirect pipelines to secondary-region agent pool.

---

## 9. Validation Steps

- [ ] `Test-AzActionGroup` delivers synthetic test alert to PagerDuty and Teams within 60 seconds.
- [ ] `az monitor log-analytics workspace show` confirms `dataIngestionStatus == "RespectQuota"` (normal ingestion active, not `OverQuota`).
- [ ] Synthetic canary alert rule fires and auto-resolves cleanly.
- [ ] During platform recovery, verify backlog catch-up jobs (ADF/Databricks) run idempotently with zero duplicate records.

---

## 10. Prevention Measures

- **Azure Service Health Alerts in IaC**: Provision automated Service Health + Resource Health alerts (`azurerm_monitor_activity_log_alert`) routing `ServiceIssue` events directly to `#platform-incidents` and PagerDuty.
- **Dead-Man's Switch / Heartbeat Alert**: Configure a periodic synthetic heartbeat (or Logic App canary) verifying that Log Analytics ingestion and Action Group delivery work end-to-end daily.
- **Multi-Channel Action Groups**: Always pair chat webhooks (Teams/Slack) with resilient paging (PagerDuty/Email/SMS) in every `SEV-1` Action Group.
- **Separate Workspace Capping or Alerting at 75% Quota**: Alert on `Usage` exceeding 75% of daily GB budget before ingestion stops.

---

## 11. Escalation Criteria

- Escalate to **VP Engineering, Incident Commander & Microsoft Premier TAM (`SEV-1`)** immediately if:
  - Azure Service Health confirms a prolonged multi-hour regional outage affecting primary SQL/ADLS/ADF services.
  - Cross-region BCDR failover decision is required (risk of RPO data loss on async replication).

---

## 12. Post-Incident Review Template

```markdown
## Post-Incident Review: Alerting Failure / Azure Platform Incident
- **Incident ID**: INC-YYYY-XXXX
- **Azure Service Health Tracking ID (if applicable)**: `<tracking_id or N/A>`
- **Affected Region / Services**: `<region / services>`
- **Root Cause**: [Platform regional incident / Alert rule RBAC / Action Group webhook / LAW daily cap]
- **Detection Delay**: `XX minutes`
- **Action Items**:
  1. [ ] Add Service Health + Resource Health activity log alerts to Landing Zone IaC.
  2. [ ] Configure 75% Log Analytics daily ingestion warning alert.
  3. [ ] Validate backup PagerDuty receiver on all SEV-1 Action Groups.
```
