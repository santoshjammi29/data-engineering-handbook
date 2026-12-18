# Module 13 (Module M): Enterprise Data Platform Production Support & SRE Operations

> **Mastery Level**: `L3`–`L4` Senior Engineer / SRE Lead / Production Support Lead | **Domain**: Cross-Service Incident Triage, Deep Workload Runbooks, Cross-Service Failure Correlation & Azure Monitor KQL Observability  
> **Primary Stack**: Azure Data Factory • Azure SQL / SQL Server DACPAC • Azure Logic Apps (Consumption & Standard) • Power BI • Microsoft Fabric • Azure Databricks • Azure DevOps • Azure Monitor / Log Analytics  
> **Canonical Incident Runbooks**: Individual 12-section `SEV-1`/`SEV-2` emergency recovery guides live in [`runbooks/`](../../reference/runbooks/README.md); this module provides cross-service simulations and KQL correlation methodologies.

![Cross-Service Data Platform Incident Propagation](../../assets/azure-devops-diagrams/cross_service_incident_propagation.webp)

---

## 1. Shared Production Incident Methodology (12-Step Standard)

```mermaid
flowchart TD
    S1["1. Incident Detected<br/>(Azure Monitor / Logic<br/>App / PagerDuty)"] --> S2["2. Determine Severity &<br/>Business Impact (SEV-1 /<br/>SEV-2 / SEV-3)"]
    S2 --> S3["3. Identify Affected<br/>Workload & Environment<br/>(DEV / TEST / SIT / UAT<br/>/ PROD)"]
    S3 --> S4["4. Check Recent Changes<br/>& Releases (ADO Builds,<br/>Activity Log,<br/>DeploymentAuditLog)"]
    S4 --> S5["5. Identify Failed<br/>Dependency (Auth,<br/>Network, Schema, Quota,<br/>Upstream)"]
    S5 --> S6["6. Collect Logs, IDs &<br/>Timestamps (RunId,<br/>CorrelationId, Commit<br/>SHA, UTC)"]
    S6 --> S7["7. Contain the Incident<br/>(Pause Triggers, Isolate<br/>Slot, Halt Batch)"]
    S7 --> S8["8. Diagnose Root Cause<br/>(Separate Symptom from<br/>Primary Failure)"]
    S8 --> S9["9. Recover or Roll Back<br/>(Forward-Fix, PITR, Slot<br/>Swap, Re-Run)"]
    S9 --> S10["10. Validate End-to-End<br/>Processing (Row Counts,<br/>Smoke Checks, PBI<br/>Refresh)"]
    S10 --> S11["11. Monitor for Recurrence<br/>(KQL Watchdog + Capacity Metrics)"]
    S11 --> S12["12. Root Cause Analysis<br/>& Prevention (48h<br/>Blameless Post-Mortem +<br/>CI Guardrail)"]
```

---

## 2. Diagnostic Safety Standard: Read-Only vs. State-Changing Commands

> [!CAUTION]
> **Mandatory Production Safety Rule**:  
> - Every command labeled **`[READ-ONLY]`** inspects live telemetry safely without altering state.  
> - Every command labeled **`[MUTATING]`** changes production state (stopping triggers, failing over SQL, restoring backups, swapping slots, updating Key Vault RBAC). **NEVER execute a `[MUTATING]` command in `PROD` without:** (1) confirming exact `ResourceGroup`, `Subscription`, and `Environment`, (2) taking/verifying a backup or snapshot where applicable, and (3) obtaining Incident Commander / Change approval.

---

## 3. Multi-Workload Operational Support Matrix

| Workload | Primary Entry Telemetry | Deep Runbook & Triage Guide | Key Existing Runbooks |
|---|---|---|---|
| **1. Azure Data Factory** | ADF Studio Monitor, `ADFPipelineRun`, `ADFActivityRun`, `ADFTriggerRun` | [`adf-sql-logicapps-deep-troubleshooting.md`](./adf-sql-logicapps-deep-troubleshooting.md#1-azure-data-factory-adf-production-troubleshooting) | [`Runbook 12`](../../reference/runbooks/12_adf_deployment_failures_and_missing_linked_services.md) |
| **2. SQL Server / Azure SQL** | `DeploymentAuditLog`, `DeployReport.xml`, DMVs, Query Store, `AzureDiagnostics` | [`adf-sql-logicapps-deep-troubleshooting.md`](./adf-sql-logicapps-deep-troubleshooting.md#2-sql-server--azure-sql-dacpac-production-troubleshooting) | [`Runbook 02`](../../reference/runbooks/02_production_schema_migration_rollback_triage.md), [`10`](../../reference/runbooks/10_dacpac_deployment_failures_and_schema_conflicts.md), [`11`](../../reference/runbooks/11_sql_database_permission_failures.md) |
| **3. Azure Logic Apps** | Run History, Trigger History, `Microsoft.Web/connections`, App Insights | [`adf-sql-logicapps-deep-troubleshooting.md`](./adf-sql-logicapps-deep-troubleshooting.md#3-azure-logic-apps-production-troubleshooting-consumption--standard) | [`Runbook 13`](../../reference/runbooks/13_logic_apps_connection_failures.md) |
| **4. Power BI** | Refresh History, Gateway Cluster, Capacity Metrics App, DAX Studio, XMLA | [`Module 14: Power BI Incidents`](../14_powerbi_fabric_cicd_and_production_support/powerbi-production-incidents.md) | — |
| **5. Microsoft Fabric** | Fabric Monitoring Hub, Pipeline Deployment History, OneLake / Direct Lake | [`Module 14: Fabric & Power BI`](../14_powerbi_fabric_cicd_and_production_support/README.md) | — |
| **6. Azure Databricks** | Lakeflow Job Run UI, Spark UI / Driver Logs, Unity Catalog System Tables | [`adf-sql-logicapps-deep-troubleshooting.md`](./adf-sql-logicapps-deep-troubleshooting.md#4-databricks-fabric-azure-devops--azure-monitor-quick-triage) | [`Runbook 03`](../../reference/runbooks/03_data_quality_assertion_pipeline_blocker_triage.md), [`04`](../../reference/runbooks/04_kubernetes_node_memory_eviction_and_oom_triage.md) |
| **7. Azure DevOps Pipelines** | Pipeline Logs, Environment Approvals, Service Connections, Agent Pools | [`adf-sql-logicapps-deep-troubleshooting.md`](./adf-sql-logicapps-deep-troubleshooting.md#4-databricks-fabric-azure-devops--azure-monitor-quick-triage) | [`Runbook 07`](../../reference/runbooks/07_azure_devops_pipeline_failures_and_yaml_errors.md), [`08`](../../reference/runbooks/08_azure_devops_agent_pool_failures.md), [`09`](../../reference/runbooks/09_service_connection_authentication_failures.md) |
| **8. Azure Monitor / Log Analytics** | `AzureActivity`, `AzureDiagnostics`, `AppExceptions`, Service Health | [`azure-monitor-kql-observability.md`](./azure-monitor-kql-observability.md) | [`Runbook 06`](../../reference/runbooks/06_data_observability_alert_fatigue_and_threshold_tuning.md), [`16`](../../reference/runbooks/16_azure_monitor_alerts_and_platform_incidents.md) |

---

## 4. Module Files Navigation

1. **[`adf-sql-logicapps-deep-troubleshooting.md`](./adf-sql-logicapps-deep-troubleshooting.md)**: Exhaustive production troubleshooting playbooks for ADF (including full path verification `Trigger -> Pipeline -> Activity -> Linked Service -> IR -> Source/Sink`), SQL Server/DACPAC (DMVs, Query Store, deadlocks, non-reversible recovery), Logic Apps (Consumption vs Standard), and Databricks/Fabric/ADO triage.
2. **[`cross-service-incident-simulations.md`](./cross-service-incident-simulations.md)**: **10 end-to-end enterprise banking incident simulations** showing how failures propagate from Azure DevOps -> SQL -> ADF -> ADLS/Databricks/Fabric -> SQL DWH -> Power BI (with Logic Apps alert orchestration), teaching how to separate initial symptoms from primary root causes.
3. **[`azure-monitor-kql-observability.md`](./azure-monitor-kql-observability.md)**: Reusable KQL query library, deployment-to-incident correlation schema (`BuildId`, `CommitSha`, `CorrelationId`), SLI/SLO/SLA/error budgets, MTTR/MTBF, and non-impacting alert fatigue tuning runbook.

---

> *Last verified: `2026-12-02` · Tool versions aligned with [`versions.json`](../../versions.json) (`ubuntu-24.04`, `terraform 1.10.0`, `azurerm ~> 4.0`, `Microsoft.Build.Sql 2.4.0`, `SqlPackage 170.6.60`).*
