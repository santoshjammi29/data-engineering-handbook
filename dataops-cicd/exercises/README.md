# 🧪 Hands-On Azure DevOps, DevSecOps & Production Operations Labs (L1–L4)

> **Progression**: `21` structured, end-to-end labs spanning `Level 1: Foundations` through `Level 4: Architect / Lead`.  
> **Safety Standard**: Every lab is designed for **local dry-run validation** or a **dedicated test Azure subscription** using anonymized `ebdp` (*Enterprise Banking Data Platform*) naming and passwordless Entra ID Workload Identity Federation (OIDC). Where external licenses or live cloud subscriptions are required (SonarQube, Checkmarx One, Snyk, ServiceNow, Power BI), safe local/mock validation steps are included.

---

## Labs Index

<!-- BEGIN GENERATED_INDEX -->

*Manifest count: **21** labs.*

| Lab | Level | Title | Pillars |
|:---:|:---:|---|---|
| **Lab 01** | `L1` | [Lab 01: Git Trunk-Based Workflow, Branch Policies & Azure Pipelines YAML Basics](lab_01_git_yaml_basics.md) | DevOps, CI/CD & Orchestration |
| **Lab 02** | `L2` | [Lab 02: Multi-Stage Azure Pipelines, YAML Templates & Environment Approvals](lab_02_azure_pipelines_multistage_templates.md) | DevOps, CI/CD & Orchestration |
| **Lab 03** | `L2` | [Lab 03: SQL Server Database Projects (.sqlproj), DACPAC Build, SqlPackage & Expand-Contract](lab_03_sql_dacpac_sqlpackage.md) | SQL Server & Database Architecture |
| **Lab 04** | `L2` | [Lab 04: Azure Data Factory ARM CI/CD & Logic Apps (Consumption vs Standard) Deployment](lab_04_adf_logicapps_cicd.md) | Azure Data Factory & Integration |
| **Lab 05** | `L3` | [Lab 05: Terraform AzureRM Modules, Remote Blob State Locking & Entra Workload Identity Federation](lab_05_terraform_azure_remote_state_wif.md) | DevOps, CI/CD & Orchestration |
| **Lab 06** | `L3` | [Lab 06: Zero-Trust Networking, Key Vault RBAC, Private Endpoints & Pipeline Security Gates](lab_06_keyvault_private_endpoints_security.md) | Zero-Trust Security & Identity |
| **Lab 07** | `L3` | [Lab 07: AKS GitOps (Helm), Databricks Asset Bundles (DABs) & Microsoft Fabric Deployment Pipelines](lab_07_aks_gitops_databricks_fabric.md) | Kubernetes & Platform Engineering, Databricks Platform & Lakehouse |
| **Lab 08** | `L4` | [Lab 08: Enterprise Azure Landing Zones, Multi-Subscription Governance, FinOps & IDP Blueprint Design](lab_08_landing_zone_idp_design.md) | Enterprise Platform Engineering & Leadership |
| **Lab 09** | `L2` | [Lab 09: SonarQube Integration and Quality Gate Enforcement](lab_09_sonarqube_quality_gates.md) | Zero-Trust Security & Identity, DevOps, CI/CD & Orchestration |
| **Lab 10** | `L3` | [Lab 10: Checkmarx One Pipeline Integration (SAST, SCA & IaC)](lab_10_checkmarx_one_integration.md) | Zero-Trust Security & Identity |
| **Lab 11** | `L3` | [Lab 11: Snyk Dependency, IaC and Container Scanning](lab_11_snyk_dependency_iac_container.md) | Zero-Trust Security & Identity |
| **Lab 12** | `L2` | [Lab 12: Gitleaks Secret Scanning and Credential Incident Recovery](lab_12_gitleaks_secret_scanning.md) | Zero-Trust Security & Identity |
| **Lab 13** | `L2` | [Lab 13: Environment-Specific Variables and Key Vault Integration](lab_13_environment_variables_and_keyvault.md) | DevOps, CI/CD & Orchestration |
| **Lab 14** | `L3` | [Lab 14: Approvals, Branch Control, Exclusive Locks & ServiceNow Gates](lab_14_approvals_locks_servicenow.md) | Platform Reliability & Governance |
| **Lab 15** | `L3` | [Lab 15: Service Principal, UAMI and WIF Authentication](lab_15_service_principal_wif_auth.md) | Zero-Trust Security & Identity |
| **Lab 16** | `L2` | [Lab 16: Git Branching, Rebase, Cherry-Pick and Recovery Drills](lab_16_git_branching_rebase_recovery.md) | DevOps, CI/CD & Orchestration |
| **Lab 17** | `L3` | [Lab 17: Power BI Deployment Automation (PBIP, REST API & XMLA)](lab_17_powerbi_deployment_automation.md) | Power BI & Semantic Layer |
| **Lab 18** | `L3` | [Lab 18: Power BI Production Incident Investigation](lab_18_powerbi_production_incidents.md) | Power BI & Semantic Layer, SRE & Observability |
| **Lab 19** | `L3` | [Lab 19: ADF, SQL DACPAC & Logic Apps Cross-Service Incident Simulation](lab_19_adf_sql_logicapps_incident_simulation.md) | SRE & Observability, Azure Data Factory & Integration |
| **Lab 20** | `L4` | [Lab 20: End-to-End Enterprise Deployment and Rollback Drill](lab_20_end_to_end_deploy_and_rollback.md) | DevOps, CI/CD & Orchestration |
| **Lab 21** | `L4` | [Lab 21: Production Incident Leadership, SEV-1 Command & Blameless RCA](lab_21_production_incident_leadership_rca.md) | Enterprise Platform Engineering & Leadership, SRE & Observability |

<!-- END GENERATED_INDEX -->

---

## Lab Completion Rules

1. Run every **Verification Command** and capture terminal output in your local lab notes before checking off deliverables.
2. Never commit real tenant IDs, subscription IDs, SAS tokens, or SQL passwords. Use placeholders or Key Vault references (`@Microsoft.KeyVault(...)`).
3. When ready to assemble the full end-to-end stack, execute the [`Enterprise Banking Data Platform`](../projects/enterprise-azure-data-platform-devops/README.md) flagship project.
