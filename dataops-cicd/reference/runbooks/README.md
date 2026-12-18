# Production Incident Response Runbooks Index

> **Total Runbooks**: `16` standardized 12-section triage & recovery guides (generated from [`../../manifest.json`](../../manifest.json))

| ID | Runbook | Level | Domain Pillar |
|:---:|---|:---:|---|
| **01** | [Runbook 01: Terraform State Lock Deadlock & Drift Disaster Recovery](01_iac_state_lock_and_drift_disaster_recovery.md) | `L3` | DevOps, CI/CD & Orchestration |
| **02** | [Runbook 02: Production Schema Migration Rollback & Lock Triage](02_production_schema_migration_rollback_triage.md) | `L3` | SQL Server & Database Architecture |
| **03** | [Runbook 03: Data Quality Assertion Pipeline Blocker & Circuit Breaker Triage](03_data_quality_assertion_pipeline_blocker_triage.md) | `L3` | DevOps, CI/CD & Orchestration |
| **04** | [Runbook 04: Kubernetes Worker OOMKilled & Pod Eviction Triage (AKS)](04_kubernetes_node_memory_eviction_and_oom_triage.md) | `L3` | Kubernetes & Platform Engineering |
| **05** | [Runbook 05: CI Runner Credential Compromise & Token Rotation (WIF / PAT)](05_ci_runner_credential_compromise_and_token_rotation.md) | `L3` | Zero-Trust Security & Identity |
| **06** | [Runbook 06: Data Observability Alert Fatigue & Dynamic Threshold Tuning](06_data_observability_alert_fatigue_and_threshold_tuning.md) | `L3` | SRE & Observability |
| **07** | [Runbook 07: Azure DevOps Pipeline Failures & YAML Template Errors](07_azure_devops_pipeline_failures_and_yaml_errors.md) | `L2` | DevOps, CI/CD & Orchestration |
| **08** | [Runbook 08: Azure DevOps Agent Pool Failures & Self-Hosted Runner Triage](08_azure_devops_agent_pool_failures.md) | `L3` | DevOps, CI/CD & Orchestration |
| **09** | [Runbook 09: Azure DevOps Service Connection Authentication Failures (WIF / Entra ID / RBAC)](09_service_connection_authentication_failures.md) | `L3` | Zero-Trust Security & Identity |
| **10** | [Runbook 10: DACPAC Deployment Failures, Schema Conflicts & Drift Triage](10_dacpac_deployment_failures_and_schema_conflicts.md) | `L2` | SQL Server & Database Architecture |
| **11** | [Runbook 11: Azure SQL Database Permission, Entra Identity & Network Failures](11_sql_database_permission_failures.md) | `L3` | SQL Server & Database Architecture |
| **12** | [Runbook 12: Azure Data Factory (ADF) Deployment Failures & Missing Linked Services](12_adf_deployment_failures_and_missing_linked_services.md) | `L2` | Azure Data Factory & Integration |
| **13** | [Runbook 13: Azure Logic Apps Connection Failures (Consumption vs Standard)](13_logic_apps_connection_failures.md) | `L2` | Azure Integration Services |
| **14** | [Runbook 14: Azure Key Vault Access Failures (RBAC, Access Policy & Private Link)](14_key_vault_access_failures.md) | `L3` | Zero-Trust Security & Identity |
| **15** | [Runbook 15: Multi-Workload Production Deployment Rollback Orchestration](15_production_deployment_rollback.md) | `L4` | Platform Reliability & Governance |
| **16** | [Runbook 16: Azure Monitor Alert Failures & Azure Platform Regional Incidents](16_azure_monitor_alerts_and_platform_incidents.md) | `L4` | SRE & Observability |
