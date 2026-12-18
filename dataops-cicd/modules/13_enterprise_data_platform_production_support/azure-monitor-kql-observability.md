# Azure Monitor, Log Analytics KQL Library & SRE Observability

> **Primary Foundation**: Azure Monitor, Log Analytics Workspace, Diagnostic Settings, Application Insights, Azure Activity Log, Service Health, Resource Health & Action Groups.

---

## 1. End-to-End Traceability & Incident Correlation Model

To correlate a broken dashboard or pipeline back to an exact release in under 5 minutes, stamp and query these **9 correlation fields** across Azure DevOps, ADF, Logic Apps, SQL, and Log Analytics:

| Correlation Field | Source | Where Recorded |
|---|---|---|
| **Build ID** (`Build.BuildId`) | Azure Pipelines | `release-manifest.json`, `dbo.DeploymentAuditLog`, ServiceNow `work_notes` |
| **Release ID / Build Number** (`Build.BuildNumber`) | Azure Pipelines | `SqlPackage /v:ReleaseVersion`, ARM deployment name (`ebdp-adf-prod-<BuildId>`) |
| **Git Commit SHA** (`Build.SourceVersion`) | Git / Azure Repos | `release-manifest.json`, `ebdp-sbom.cdx.json`, container labels |
| **Artifact Version** | `step-git-metadata.yml` | `gitMeta.semanticVersion` (`1.0.<BuildId>-<shortSha>`) |
| **Environment** | `variables/environments/<env>.yml` | Resource tags, `DeploymentAuditLog.EnvironmentName`, KQL `ResourceGroup` |
| **Resource Name** | Azure ARM | `_ResourceId` / `Resource` column in Log Analytics |
| **Correlation ID** | ARM / ADF / Logic Apps / App Insights | `CorrelationId` (`x-ms-correlation-request-id`) across ARM & workflow logs |
| **Incident ID** | ServiceNow / PagerDuty | Linked to `DeploymentAuditLog` / Post-Mortem ticket |
| **Timestamp (UTC)** | All telemetry | Always query and communicate in **ISO-8601 UTC** (`2026-12-01T14:10:00Z`) |

---

## 2. Reusable KQL Query Library (9 Production Queries)

```kusto
// 1. Failed ADF Pipeline Runs (with RunId & Parameters)
ADFPipelineRun
| where TimeGenerated > ago(24h) and Status == "Failed"
| project TimeGenerated, ResourceGroup, PipelineName, RunId, FailureType, Parameters
| order by TimeGenerated desc

// 2. Failed ADF Activities (Granular Error Code & Linked Service)
ADFActivityRun
| where TimeGenerated > ago(24h) and Status == "Failed"
| project TimeGenerated, PipelineName, PipelineRunId, ActivityName, ActivityType, ErrorCode, ErrorMessage
| order by TimeGenerated desc

// 3. Azure Logic Apps Consumption & Standard Failures
AzureDiagnostics
| where TimeGenerated > ago(24h)
| where ResourceProvider == "MICROSOFT.LOGIC" and Category == "WorkflowRuntime"
| where status_s == "Failed"
| project TimeGenerated, Resource, workflowName_s, resource_runId_s, error_code_s, error_message_s
| order by TimeGenerated desc

// 4. Azure Resource Deployment Failures (ARM / Terraform / ADF / Logic Apps)
AzureActivity
| where TimeGenerated > ago(24h)
| where OperationNameValue has "deployments/write" and ActivityStatusValue == "Failed"
| project TimeGenerated, ResourceGroup, Caller, CorrelationId, HTTPRequest, Properties
| order by TimeGenerated desc

// 5. Key Vault Access Denials (403 ForbiddenByRbac / Firewall Blocks)
AzureDiagnostics
| where TimeGenerated > ago(24h) and ResourceProvider == "MICROSOFT.KEYVAULT"
| where ResultType != "Success" or toint(httpStatusCode_d) >= 400
| project TimeGenerated, Resource, OperationName, CallerIPAddress, identity_claim_oid_g, httpStatusCode_d, ResultDescription
| order by TimeGenerated desc

// 6. Azure SQL Performance & Availability Signals (when SQL Diagnostic Settings enabled)
AzureDiagnostics
| where TimeGenerated > ago(6h) and ResourceProvider == "MICROSOFT.SQL"
| where Category in ("SQLSecurityAuditEvents", "Errors", "Deadlocks", "Timeout", "DatabaseWaitStatistics")
| project TimeGenerated, Resource, Category, Message, LogicalServerName_s, DatabaseName_s
| order by TimeGenerated desc

// 7. Application Insights Exceptions (Logic Apps Standard / Data APIs)
AppExceptions
| where TimeGenerated > ago(6h)
| summarize ExceptionCount = count() by CloudRoleName, ProblemId, OuterMessage
| order by ExceptionCount desc

// 8. Authentication Failures Across Key Vault, ARM & Entra Sign-Ins
SigninLogs
| where TimeGenerated > ago(24h) and ResultType != "0"
| project TimeGenerated, AppDisplayName, ServicePrincipalId, ResultType, ResultDescription, IPAddress
| order by TimeGenerated desc

// 9. Deployment Failure Correlation (Join Failed ARM Deploys with Pipeline Failures within 15m)
let DeployEvents = AzureActivity
| where TimeGenerated > ago(24h) and OperationNameValue has "deployments/write"
| project DeployTime=TimeGenerated, ResourceGroup, Caller, CorrelationId, DeployStatus=ActivityStatusValue;
let AdfFails = ADFPipelineRun
| where TimeGenerated > ago(24h) and Status == "Failed"
| project FailTime=TimeGenerated, ResourceGroup, PipelineName, RunId;
DeployEvents
| join kind=inner AdfFails on ResourceGroup
| where FailTime between (DeployTime .. (DeployTime + 30m))
| project DeployTime, FailTime, ResourceGroup, DeployStatus, PipelineName, RunId, CorrelationId
```

---

## 3. SRE Reliability Metrics: SLI, SLO, SLA, Error Budgets, MTTR & MTBF

| Metric | Definition | EBDP Banking Example |
|---|---|---|
| **SLI (Service Level Indicator)** | Quantitative telemetry ratio (`good events / total events`). | `% of daily Gold ledger ADF + Power BI refreshes completing before 07:00 UTC`. |
| **SLO (Service Level Objective)** | Internal reliability target for an SLI over a rolling window. | `99.5% of daily refreshes complete before 07:00 UTC over 28 days`. |
| **SLA (Service Level Agreement)** | Contractual/regulatory commitment with external consequences if breached. | `99.0% availability` (always looser than internal SLO so teams catch erosion early!). |
| **Error Budget** | `100% - SLO` (e.g., `0.5%` = ~3.6 hours/month or 1 missed refresh window per 200 runs). | When error budget hits 0%, **freeze risky feature releases** and prioritize reliability debt! |
| **MTTR (Mean Time to Recover)** | Average time from incident detection to restored service (`resolve - detect`). | Target `< 30 min` for `SEV-1` via automated slot swaps, PITR, and runbooks. |
| **MTBF (Mean Time Between Failures)** | Average operational time between `SEV-1`/`SEV-2` incidents. | Increases as post-mortem CI gates eliminate repeat root causes. |

---

## 4. Non-Customer-Impacting Alert Fatigue Runbook

When an alert fires repeatedly (`SEV-3` noise) **without genuine customer/SLA impact**:
1. **Verify Real Impact First**: Confirm downstream Gold tables, Power BI SLAs, and active user queries are healthy.
2. **Silence Temporarily Only With Expiry**: Never disable an alert rule permanently! Use an Azure Monitor **Alert Processing Rule** (suppression rule) with an explicit `endTime` while tuning.
3. **Root-Cause the False Positive**:
   - *Transient Retry Masked*: ADF activity retry 1 failed, retry 2 succeeded -> query `PipelineRun` final status instead of intermediate `ActivityRun` failures, or alert only when `Status == "Failed"` at pipeline level.
   - *Static Threshold vs. Dynamic Baseline*: Replace hardcoded `row_count < 1000` (fires every Sunday/holiday!) with day-of-week dynamic percentile baselines (`percentile(..., 5)` for the same weekday over 8 weeks).
   - *Missing Maintenance Window Suppression*: Suppress non-prod / scheduled DACPAC maintenance windows cleanly via Alert Processing Rules.
4. **Track Alert Signal-to-Noise Ratio**: Review top 5 noisiest alerts monthly; every alert must map to an actionable runbook or be deleted.
