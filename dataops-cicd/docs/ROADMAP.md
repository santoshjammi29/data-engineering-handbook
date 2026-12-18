# 🗺️ Enterprise Azure DevOps, DataOps & Platform Engineering — 36-Week Mastery Roadmap (`L1 → L4`)

> **Interactive 6–12 Month Engineer-to-Lead Progression & Checkbox Tracker**  
> **Canonical Repository**: [santoshjammi29/dataops-cicd-handbook](https://github.com/santoshjammi29/data-engineering-handbook/tree/main/dataops-cicd) | **Ecosystem**: [moderndataengineer.uk](https://moderndataengineer.uk)  
> **Progression Path**: `Phase 1: L1 Foundations` → `Phase 2: L2 Practitioner` → `Phase 3: L3 Senior Engineer` → `Phase 4: L4 Architect / Lead`  
> **Total Tracked Milestones**: `36` Weekly Deliverables (`9-Month Standard` / `6-Month Accelerated` / `12-Month Deep-Dive`)

---

## How to Use This Roadmap

1. **Fork this repository** to your personal GitHub or Azure Repos account.
2. Choose your pace in the **Study Pacing Matrix** below (`6`, `9`, or `12` months).
3. Complete the **Curriculum reading**, **Module code walkthrough**, and **Hands-On Lab** for each week before checking `- [x]`.
4. Validate every deliverable locally (`yaml`, `terraform validate`, `dotnet build`, `sqlfluff`, `pytest`) and practice the linked **Tier 1–4 Interview Scenarios**.

```text
Progress: [ ] 0 / 36 Weeks Completed (0.0%)
```

---

## ⏱️ Study Pacing Options (6–12 Months)

| Pace Track | Duration | Weekly Commitment | Target Audience |
|---|---|---|---|
| **Accelerated Track** | **6 Months** (~24 weeks) | 1.5 roadmap weeks / calendar week (~10–12 hrs/wk) | Experienced cloud/data engineers pivoting into Enterprise Azure DevOps |
| **Standard Track** | **9 Months** (36 weeks) | 1 roadmap week / calendar week (~6–8 hrs/wk) | Working engineers building end-to-end Azure DevOps, SQL, ADF & IaC mastery |
| **Executive Deep-Dive** | **12 Months** (48 weeks) | 3 roadmap weeks / month + 1 week/month flagship hardening (~5 hrs/wk) | Engineers targeting Staff/Principal Architect & Platform Lead roles |

---

## 🎓 Azure Certification Alignment (Hands-On Labs First)

> **Philosophy**: Certifications validate breadth **after** you have built real pipelines, debugged DACPAC locks, configured Entra WIF, and run incident drills—never memorize exam dumps without lab deliverables.

| Phase | Levels | Primary Hands-On Focus | Aligned Certifications | Readiness Gate |
|---|---|---|---|---|
| **Phase 1** (Weeks 1–6) | `L1` | Git, Azure Repos, YAML basics, Azure CLI, `.sqlproj` basics | *Optional baseline*: **AZ-900 / DP-900** (core resource literacy) | Complete **Lab 01** & Tier 1 `Q1.1–Q1.10` |
| **Phase 2** (Weeks 7–16) | `L2` | Multi-stage YAML, DACPAC/`SqlPackage`, ADF ARM, Logic Apps, Terraform `azurerm`, SonarQube/Gitleaks, Power BI PBIP | **AZ-400** (Designing & Implementing Microsoft DevOps Solutions) + **DP-700** (*replacing retired DP-203*) integration labs | Complete **Labs 02–04, 09, 12–13, 17** & Tier 2 `Q2.1–Q2.15` |
| **Phase 3** (Weeks 17–26) | `L3` | Entra WIF, Key Vault RBAC, Private Endpoints, Checkmarx/Snyk, AKS GitOps, DABs, Cross-Service Ops & KQL | **AZ-104** (Azure Administrator: Networking/RBAC/AKS/Monitor) + Advanced **AZ-400** | Complete **Labs 05–07, 10–11, 14–16, 18–19**, Runbooks `07–16`, & Tier 3 `Q3.1–Q3.15` |
| **Phase 4** (Weeks 27–36) | `L4` | Multi-Subscription CAF Landing Zones, IDPs, FinOps, SRE Error Budgets, BCDR, SEV-1 Command | **AZ-305** (Designing Microsoft Azure Infrastructure Solutions) + **DP-700** (Fabric Enterprise Governance) | Complete **Labs 08, 20–21**, Flagship Project, & Tier 4/5 `Q4.1–Q4.15` & `S1–S13` |

---

## Phase 1: Foundations — Git, YAML, Azure Basics & SQL Builds (`L1` | Weeks 1–6)

> **Prerequisites**: Basic familiarity with relational SQL, command-line terminals, and Git `clone`/`commit`.  
> **Primary Curriculum**: [`level_1_foundations.md`](../curriculum/level_1_foundations.md) | **Core Modules**: [Module A](../modules/01_azure_devops_yaml_pipelines/README.md), [Module B](../modules/02_sql_server_database_devops/README.md)

- [ ] **Week 01 (`L1`) — Trunk-Based Git & Azure Repos Branch Policies**
  - **Objective**: Master short-lived feature branches, squash merges, PR build validation, and work-item linking without long-lived branch drift.
  - **Prerequisites**: Git CLI installed locally.
  - **Hands-On Lab & Module**: [`lab_01_git_yaml_basics.md`](../exercises/lab_01_git_yaml_basics.md) · [`level_1_foundations.md`](../curriculum/level_1_foundations.md#1-git-fundamentals)
  - **Deliverable**: Configured branch policy checklist & clean squash-merge workflow verified on test repo.
  - **Interview Prep**: [`01_dataops_engineer.md`](../interview/01_dataops_engineer.md#q11-git--azure-repos-how-do-you-enforce-trunk-based-development-on-azure-repos-without-slowing-down-a-10-engineer-data-team) (`Q1.1`)

- [ ] **Week 02 (`L1`) — Enterprise DevOps Lifecycle & Azure Boards Traceability**
  - **Objective**: Connect commit history, Pull Requests, Build Artifacts, and Release Environments into an auditable end-to-end delivery chain.
  - **Prerequisites**: Week 01.
  - **Hands-On Lab & Module**: [`level_1_foundations.md`](../curriculum/level_1_foundations.md#2-devops-lifecycle) · [`01_azure_devops_yaml_pipelines`](../modules/01_azure_devops_yaml_pipelines/README.md)
  - **Deliverable**: End-to-end workflow diagram mapping PR → Build Artifact → Environment promotion.
  - **Interview Prep**: [`01_dataops_engineer.md`](../interview/01_dataops_engineer.md#q113-artifact-immutability-why-is-rebuilding-code-inside-the-deploy_prod-stage-an-anti-pattern) (`Q1.13`)

- [ ] **Week 03 (`L1`) — Azure Pipelines YAML Basics, Triggers & Artifact Publishing**
  - **Objective**: Author clean `azure-pipelines.yml` CI pipelines with branch/path filters, Microsoft-hosted pools, and `PublishPipelineArtifact@1`.
  - **Prerequisites**: Week 02.
  - **Hands-On Lab & Module**: [`lab_01_git_yaml_basics.md`](../exercises/lab_01_git_yaml_basics.md) · [`01_azure_devops_yaml_pipelines`](../modules/01_azure_devops_yaml_pipelines/README.md)
  - **Deliverable**: Validated `azure-pipelines.yml` running `pytest` + JUnit/Cobertura publishing on PRs.
  - **Interview Prep**: [`01_dataops_engineer.md`](../interview/01_dataops_engineer.md#q12-yaml-coding-exercise-write-an-azure-pipelines-ci-definition-triggered-on-prs-and-pushes-to-main-that-builds-a-sqlproj-into-a-dacpac-and-publishes-it-as-a-pipeline-artifact) (`Q1.2`, `Q1.9`)

- [ ] **Week 04 (`L1`) — Azure Resource Hierarchy, RBAC, Azure CLI & PowerShell**
  - **Objective**: Navigate Tenant → Management Group → Subscription → Resource Group scopes and automate pre-flight checks with `az` CLI and `Az.*` PowerShell.
  - **Prerequisites**: Test Azure subscription or dry-run CLI environment.
  - **Hands-On Lab & Module**: [`level_1_foundations.md`](../curriculum/level_1_foundations.md#6-azure-resource-fundamentals) · [`level_2_practitioner.md`](../curriculum/level_2_practitioner.md#9-azure-cli-and-powershell)
  - **Deliverable**: Idempotent `AzureCLI@2` script verifying ADLS Gen2 TLS 1.2 and public blob settings.
  - **Interview Prep**: [`01_dataops_engineer.md`](../interview/01_dataops_engineer.md#q112-azure-cli--powershell-tasks-compare-azurecli2-vs-azurepowershell5-and-write-a-safe-inline-script-checking-storage-account-tls-and-public-access-flags) (`Q1.12`)

- [ ] **Week 05 (`L1`) — SQL Server Database Projects (`.sqlproj`) & DACPAC Fundamentals**
  - **Objective**: Understand declarative state-based SQL models (`model.xml`), compile SDK-style `.sqlproj` projects, and run basic `SqlPackage /Action:Publish`.
  - **Prerequisites**: Week 03, basic T-SQL DDL.
  - **Hands-On Lab & Module**: [`02_sql_server_database_devops`](../modules/02_sql_server_database_devops/README.md) · [`level_1_foundations.md`](../curriculum/level_1_foundations.md#7-sql-deployment-fundamentals)
  - **Deliverable**: Compiled `.dacpac` artifact from `EnterpriseBankingDwh.sqlproj` with zero build warnings.
  - **Interview Prep**: [`01_dataops_engineer.md`](../interview/01_dataops_engineer.md#q14-sql-dacpac-basics-what-happens-inside-sqlpackage-actionpublish-and-how-does-it-differ-from-running-raw-alter-table-scripts) (`Q1.4`, `Q1.5`)

- [ ] **Week 06 (`L1`) — Linux Scripting, Pre-Commit Shift-Left Linting & Phase 1 Review**
  - **Objective**: Enforce local quality gates (`sqlfluff`, `yamllint`, `gitleaks`) via `.pre-commit-config.yaml` and complete Tier 1 flashcards `1–20`.
  - **Prerequisites**: Weeks 01–05.
  - **Hands-On Lab & Module**: [`lab_01_git_yaml_basics.md`](../exercises/lab_01_git_yaml_basics.md) · [`06_azure_identity_and_security`](../modules/06_azure_identity_and_security/README.md)
  - **Deliverable**: Passing local `pre-commit run --all-files` + completed Tier 1 whiteboard (`Q1.15`).
  - **Interview Prep**: [`01_dataops_engineer.md`](../interview/01_dataops_engineer.md) (`Q1.1`–`Q1.15`, `Q1.A1`–`Q1.A3`) · **Cert Context**: *AZ-900 / DP-900 baseline complete*

---

## Phase 2: Practitioner — Templates, DACPAC, ADF, Logic Apps & Terraform (`L2` | Weeks 7–16)

> **Prerequisites**: Phase 1 (`L1`) completed.  
> **Primary Curriculum**: [`level_2_practitioner.md`](../curriculum/level_2_practitioner.md) | **Core Modules**: [Module A](../modules/01_azure_devops_yaml_pipelines/README.md) through [Module E](../modules/05_terraform_azure_iac/README.md)

- [ ] **Week 07 (`L2`) — Multi-Stage YAML Pipelines & Expression Evaluation Timing**
  - **Objective**: Architect multi-stage CI/CD pipelines (`Build` → `DEV` → `TEST` → `PROD`) and eliminate `${{ }}` vs `$( )` vs `$[ ]` evaluation bugs.
  - **Prerequisites**: Week 03.
  - **Hands-On Lab & Module**: [`lab_02_azure_pipelines_multistage_templates.md`](../exercises/lab_02_azure_pipelines_multistage_templates.md) · [`01_azure_devops_yaml_pipelines`](../modules/01_azure_devops_yaml_pipelines/README.md)
  - **Deliverable**: Multi-stage pipeline passing `isOutput=true` stage dependencies cleanly.
  - **Interview Prep**: [`01_dataops_engineer.md`](../interview/01_dataops_engineer.md#q13-yaml-expressions--variables-contrast-compile-time-macro-and-runtime-expressions-in-azure-pipelines-yaml-with-a-concrete-failure-example) (`Q1.3`, `Q1.14`)

- [ ] **Week 08 (`L2`) — Parameterized YAML Templates & `extends` Governance**
  - **Objective**: Extract duplicated pipeline steps/stages into typed `parameters:` templates and lock compliance gates using `extends`.
  - **Prerequisites**: Week 07.
  - **Hands-On Lab & Module**: [`lab_02_azure_pipelines_multistage_templates.md`](../exercises/lab_02_azure_pipelines_multistage_templates.md) · [`level_2_practitioner.md`](../curriculum/level_2_practitioner.md#2-yaml-templates)
  - **Deliverable**: Reusable `templates/build-and-deploy.yml` invoked across multiple workload directories.
  - **Interview Prep**: [`02_platform_engineer.md`](../interview/02_platform_engineer.md#q21-yaml-coding-exercise-design-a-reusable-parameterized-stage-template-templatesdeploy-dacpac-stageyml-supporting-multiple-environments-dev-test-prod-with-optional-manual-script-only-preview-mode) (`Q2.1`, `Q2.2`)

- [ ] **Week 09 (`L2`) — Azure DevOps Environments, Approvals & Exclusive Locks**
  - **Objective**: Configure `DEV`/`TEST`/`UAT`/`PROD` Environments with Branch Control, Manual Approvals, and `sequential` Exclusive Locks.
  - **Prerequisites**: Week 08.
  - **Hands-On Lab & Module**: [`07_release_management_and_production_ops`](../modules/07_release_management_and_production_ops/README.md) · [`level_2_practitioner.md`](../curriculum/level_2_practitioner.md#10-environment-configuration)
  - **Deliverable**: `release-promotion-pipeline.yml` enforcing environment-specific checks and deployment traceability.
  - **Interview Prep**: [`02_platform_engineer.md`](../interview/02_platform_engineer.md#q213-release-governance-design-azure-devops-environment-checks-dev--test--uat--prod-to-block-out-of-order-releases-and-feature-branch-leaks) (`Q2.13`)

- [ ] **Week 10 (`L2`) — Advanced DACPAC Deployment, Publish Profiles & Idempotent SQLCMD**
  - **Objective**: Configure `dev.publish.xml` / `prod.publish.xml` safety flags (`BlockOnPossibleDataLoss`, `DropObjectsNotInSource`) and write idempotent `Script.PreDeployment.sql` / `Script.PostDeployment.sql`.
  - **Prerequisites**: Week 05.
  - **Hands-On Lab & Module**: [`lab_03_sql_dacpac_sqlpackage.md`](../exercises/lab_03_sql_dacpac_sqlpackage.md) · [`02_sql_server_database_devops`](../modules/02_sql_server_database_devops/README.md)
  - **Deliverable**: Re-runnable `MERGE` post-deployment seed script + parameterized publish profiles.
  - **Interview Prep**: [`02_platform_engineer.md`](../interview/02_platform_engineer.md#q24-dacpac-idempotency-write-an-idempotent-scriptpostdeploymentsql-that-seeds-reference-currency-codes-and-avoids-failing-on-repeated-pipeline-runs) (`Q2.4`)

- [ ] **Week 11 (`L2`) — Non-Reversible DACPACs, Expand-and-Contract & `SqlPackage` Triage**
  - **Objective**: Explain why DACPACs cannot auto-rollback, implement 3-release Expand-and-Contract column renames, and diagnose `SQL72014` + `tmp_ms_xx_` table rebuilds.
  - **Prerequisites**: Week 10.
  - **Hands-On Lab & Module**: [`lab_03_sql_dacpac_sqlpackage.md`](../exercises/lab_03_sql_dacpac_sqlpackage.md) · [`10_dacpac_deployment_failures_and_schema_conflicts.md`](../reference/runbooks/10_dacpac_deployment_failures_and_schema_conflicts.md)
  - **Deliverable**: Tested 3-phase Expand-and-Contract T-SQL suite + `Action:Script` diff verification check.
  - **Interview Prep**: [`02_platform_engineer.md`](../interview/02_platform_engineer.md#q23-dacpac-deep-dive-explain-why-dacpac-deployments-are-not-automatically-reversible-and-implement-a-3-release-expand-and-contract-column-rename-on-a-200m-row-banking-ledger-table) (`Q2.3`, `Q2.14`)

- [ ] **Week 12 (`L2`) — Azure Data Factory Git Mode & Headless CI/CD Build**
  - **Objective**: Replace manual portal `adf_publish` clicks with `@microsoft/azure-data-factory-utilities` (`npm run build validate` & `export`) in Azure Pipelines.
  - **Prerequisites**: Week 07.
  - **Hands-On Lab & Module**: [`lab_04_adf_logicapps_cicd.md`](../exercises/lab_04_adf_logicapps_cicd.md) · [`03_azure_data_factory_cicd`](../modules/03_azure_data_factory_cicd/README.md)
  - **Deliverable**: Headless ADF ARM export pipeline producing `ARMTemplateForFactory.json` from `main`.
  - **Interview Prep**: [`02_platform_engineer.md`](../interview/02_platform_engineer.md#q25-adf-headless-cicd-replace-manual-azure-portal-publish-clicks-with-microsoftazure-data-factory-utilities-in-azure-pipelines-and-write-an-arm-template-parameters-definitionjson-rule) (`Q2.5`)

- [ ] **Week 13 (`L2`) — ADF Parameterization, Trigger Lifecycle & Linked Templates**
  - **Objective**: Author `arm-template-parameters-definition.json`, execute PowerShell pre/post trigger stop/start scripts, and handle the 4 MB ARM template limit.
  - **Prerequisites**: Week 12.
  - **Hands-On Lab & Module**: [`lab_04_adf_logicapps_cicd.md`](../exercises/lab_04_adf_logicapps_cicd.md) · [`12_adf_deployment_failures_and_missing_linked_services.md`](../reference/runbooks/12_adf_deployment_failures_and_missing_linked_services.md)
  - **Deliverable**: Working `Stop-Start-AdfTriggers.ps1` + environment `parameters.json` files (`dev`/`prod`).
  - **Interview Prep**: [`02_platform_engineer.md`](../interview/02_platform_engineer.md#q26-adf-troubleshooting-diagnose-an-adf-arm-deployment-failing-with-deploymenttemplateexceededsizelimit-over-4-mb-and-explain-why-global-parameters-broke-test-after-deployment) (`Q2.6`)

- [ ] **Week 14 (`L2`) — Azure Logic Apps CI/CD (Consumption ARM vs Standard Zip)**
  - **Objective**: Deploy Consumption API connections with Managed Identity (`managedIdentityAuth`) and Standard workflows (`connections.json`, `host.json`, `@appsetting`).
  - **Prerequisites**: Week 08.
  - **Hands-On Lab & Module**: [`lab_04_adf_logicapps_cicd.md`](../exercises/lab_04_adf_logicapps_cicd.md) · [`04_azure_logic_apps_cicd`](../modules/04_azure_logic_apps_cicd/README.md)
  - **Deliverable**: Parameterized Logic Apps Standard `connections.json` + Consumption ARM template.
  - **Interview Prep**: [`02_platform_engineer.md`](../interview/02_platform_engineer.md#q27-logic-apps-standard-cicd-design-connectionsjson-parameterization-and-a-two-track-pipeline-separating-logic-apps-standard-terraform-infra-from-workflow-zip-deployment) (`Q2.7`, `Q2.8`)

- [ ] **Week 15 (`L2`) — Terraform `azurerm` Fundamentals, Blob Remote State & `lifecycle`**
  - **Objective**: Provision Azure RG, ADLS Gen2, Key Vault, ADF, and Monitor with `azurerm`, configure Blob Lease remote state (`use_azuread_auth`), and guard resources via `prevent_destroy`.
  - **Prerequisites**: Week 04.
  - **Hands-On Lab & Module**: [`lab_05_terraform_azure_remote_state_wif.md`](../exercises/lab_05_terraform_azure_remote_state_wif.md) · [`05_terraform_azure_iac`](../modules/05_terraform_azure_iac/README.md)
  - **Deliverable**: Validated `main.tf`/`variables.tf`/`outputs.tf`/`backend.hcl` + saved `tfplan` apply stage.
  - **Interview Prep**: [`02_platform_engineer.md`](../interview/02_platform_engineer.md#q29-terraform-practical-challenge-configure-azurerm-remote-state-with-entra-id-rbac-authentication-use_azuread_auth-and-explain-how-blob-lease-locking-prevents-corruptionplus-stale-lock-recovery) (`Q2.9`, `Q2.10`)

- [ ] **Week 16 (`L2`) — Phase 2 Practitioner Capstone & AZ-400 / DP-700 Readiness Check**
  - **Objective**: Assemble Terraform → DACPAC → ADF → Logic Apps deployment sequencing and complete all Tier 2 scenarios + flashcards `1–35`.
  - **Prerequisites**: Weeks 07–15.
  - **Hands-On Lab & Module**: [`enterprise-azure-data-platform-devops`](../projects/enterprise-azure-data-platform-devops/README.md) · [`06_flashcards_deck_50.md`](../interview/06_flashcards_deck_50.md)
  - **Deliverable**: Multi-workload pipeline diagram & dry-run verification across `dev`/`test`/`prod` configs.
  - **Interview Prep**: [`02_platform_engineer.md`](../interview/02_platform_engineer.md) (`Q2.11`–`Q2.15`, `Q2.A1`–`Q2.A3`) · **Cert Context**: *Ready for AZ-400 & DP-700 core CI/CD objectives (DP-203 retired Mar 2025)*

---

## Phase 3: Senior Engineer — Private Networking, WIF, Security, AKS & SRE (`L3` | Weeks 17–26)

> **Prerequisites**: Phase 2 (`L2`) completed.  
> **Primary Curriculum**: [`level_3_senior_engineer.md`](../curriculum/level_3_senior_engineer.md) | **Core Modules**: [Module F](../modules/06_azure_identity_and_security/README.md) through [Module I](../modules/09_data_platform_deployment_engineering/README.md)

- [ ] **Week 17 (`L3`) — Enterprise CI/CD Frameworks & Semantic Template Versioning**
  - **Objective**: Design centralized `platform-pipeline-templates` repos pinned via `@refs/tags/vX.Y.Z` with canary template CI testing.
  - **Prerequisites**: Week 08.
  - **Hands-On Lab & Module**: [`level_3_senior_engineer.md`](../curriculum/level_3_senior_engineer.md#2-reusable-pipeline-frameworks) · [`05_enterprise_azure_devops_control_plane.md`](../reference/architectures/05_enterprise_azure_devops_control_plane.md)
  - **Deliverable**: Central template version-pinning strategy + Required Template check blueprint.
  - **Interview Prep**: [`03_senior_platform_reliability_engineer.md`](../interview/03_senior_platform_reliability_engineer.md#q31-enterprise-cicd-framework-design-architect-a-centralized-platform-pipeline-templates-repository-consumed-across-40-data-squads-with-safe-versioning-and-non-breaking-upgrades) (`Q3.1`)

- [ ] **Week 18 (`L3`) — Layered Terraform State Boundaries & IaC Policy-as-Code**
  - **Objective**: Split monolithic state into `01-network`, `02-platform-core`, and `03-data-workload`, binding layers via read-only `azurerm` data sources and `checkov` gates.
  - **Prerequisites**: Week 15.
  - **Hands-On Lab & Module**: [`lab_05_terraform_azure_remote_state_wif.md`](../exercises/lab_05_terraform_azure_remote_state_wif.md) · [`01_declarative_infrastructure_as_code_for_data.md`](../reference/architectures/01_declarative_infrastructure_as_code_for_data.md)
  - **Deliverable**: Layered Terraform directory design + `01_iac_state_lock_and_drift_disaster_recovery.md` drill.
  - **Interview Prep**: [`03_senior_platform_reliability_engineer.md`](../interview/03_senior_platform_reliability_engineer.md#q34-terraform-practical-challenge-refactor-a-2000-line-monolithic-terraform-root-into-layered-state-boundaries-01-network-02-platform-core-03-data-workload-with-zero-secret-exposure) (`Q3.4`)

- [ ] **Week 19 (`L3`) — Entra Workload Identity Federation (WIF) & Key Vault RBAC**
  - **Objective**: Eliminate all static client secrets via Federated Identity Credentials (`iss`/`sub`/`aud`), Managed Identities, and Key Vault RBAC (`Key Vault Secrets User`).
  - **Prerequisites**: Week 15.
  - **Hands-On Lab & Module**: [`lab_06_keyvault_private_endpoints_security.md`](../exercises/lab_06_keyvault_private_endpoints_security.md) · [`06_azure_identity_and_security`](../modules/06_azure_identity_and_security/README.md)
  - **Deliverable**: Passwordless `azure-pipelines-wif-keyvault.yml` + `keyvault-rbac.bicep` deployed cleanly.
  - **Interview Prep**: [`02_platform_engineer.md`](../interview/02_platform_engineer.md#q211-entra-workload-identity-federation-trace-the-step-by-step-oidc-token-exchange-when-an-azure-pipeline-connects-to-azure-without-a-client-secret) (`Q2.11`, `Q2.12`)

- [ ] **Week 20 (`L3`) — Hub-Spoke Azure Networking, Private Endpoints & Private DNS**
  - **Objective**: Enforce `public_network_access_enabled = false` across SQL, Key Vault, ADLS Gen2, and ACR, and troubleshoot `privatelink.*` DNS resolution failures.
  - **Prerequisites**: Week 19.
  - **Hands-On Lab & Module**: [`lab_06_keyvault_private_endpoints_security.md`](../exercises/lab_06_keyvault_private_endpoints_security.md) · [`level_3_senior_engineer.md`](../curriculum/level_3_senior_engineer.md#6-azure-networking)
  - **Deliverable**: Hub-Spoke Private DNS troubleshooting checklist (`nslookup`/`nc`/UDR checks).
  - **Interview Prep**: [`03_senior_platform_reliability_engineer.md`](../interview/03_senior_platform_reliability_engineer.md#q32-private-networking--self-hosted-agents-design-a-zero-public-access-deployment-topology-for-azure-sql-key-vault-adls-gen2-and-acr-using-private-endpoints-and-self-hosted-agents) (`Q3.2`, `Q3.3`)

- [ ] **Week 21 (`L3`) — Ephemeral Self-Hosted Agent Pools & Zero-Downtime SQL DDL**
  - **Objective**: Design auto-scaling private VNet agent pools (VMSS / Azure Container Apps Jobs) and execute `ONLINE = ON (WAIT_AT_LOW_PRIORITY)` DDL on multi-TB SQL tables.
  - **Prerequisites**: Week 20.
  - **Hands-On Lab & Module**: [`08_azure_devops_agent_pool_failures.md`](../reference/runbooks/08_azure_devops_agent_pool_failures.md) · [`11_sql_database_permission_failures.md`](../reference/runbooks/11_sql_database_permission_failures.md)
  - **Deliverable**: Ephemeral agent scaling spec + low-priority lock wait index script.
  - **Interview Prep**: [`03_senior_platform_reliability_engineer.md`](../interview/03_senior_platform_reliability_engineer.md#q36-advanced-sql-deployment-deploy-a-nonclustered-index-and-columnstore-rebuild-on-a-2-tb-azure-sql-table-during-business-hours-without-stalling-oltpadf-writes) (`Q3.6`, `Q3.13`)

- [ ] **Week 22 (`L3`) — DevSecOps Supply Chain Security (`Gitleaks`, `Checkov`, `Trivy`, Signing)**
  - **Objective**: Integrate Shift-Left secret scanning, Terraform misconfiguration checks, container CVE gating, SARIF publishing, and Notation/Cosign image signing.
  - **Prerequisites**: Week 19.
  - **Hands-On Lab & Module**: [`lab_06_keyvault_private_endpoints_security.md`](../exercises/lab_06_keyvault_private_endpoints_security.md) · [`05_ci_runner_credential_compromise_and_token_rotation.md`](../reference/runbooks/05_ci_runner_credential_compromise_and_token_rotation.md)
  - **Deliverable**: PR security pipeline emitting `checkov.sarif` & `trivy.sarif` + token rotation runbook drill.
  - **Interview Prep**: [`03_senior_platform_reliability_engineer.md`](../interview/03_senior_platform_reliability_engineer.md#q35-supply-chain--pipeline-security-design-a-devsecops-security-gate-for-terraform-dockeraks-and-azure-pipelines-artifacts-with-sarif-reporting) (`Q3.5`)

- [ ] **Week 23 (`L3`) — Docker, ACR & AKS Reliability (Workload Identity, PDB, HPA, OOM Triage)**
  - **Objective**: Harden multi-stage Dockerfiles, wire AKS Workload Identity (`azure.workload.identity/use: "true"`), configure PDB/HPA, and triage `ExitCode 137` (`OOMKilled`).
  - **Prerequisites**: Week 22.
  - **Hands-On Lab & Module**: [`lab_07_aks_gitops_databricks_fabric.md`](../exercises/lab_07_aks_gitops_databricks_fabric.md) · [`08_containers_and_platform_engineering`](../modules/08_containers_and_platform_engineering/README.md)
  - **Deliverable**: Hardened `Dockerfile` + `values-aks.yaml` + [`04_kubernetes_node_memory_eviction_and_oom_triage.md`](../reference/runbooks/04_kubernetes_node_memory_eviction_and_oom_triage.md) triage walkthrough.
  - **Interview Prep**: [`03_senior_platform_reliability_engineer.md`](../interview/03_senior_platform_reliability_engineer.md#q38-aks-reliability--triage-configure-an-aks-data-worker-deployment-with-workload-identity-poddisruptionbudget-and-horizontalpodautoscaler-and-diagnose-exitcode-137-oomkilled) (`Q3.8`, `Q3.A1`)

- [ ] **Week 24 (`L3`) — GitOps on AKS (Flux v2 / ArgoCD), Blue-Green & Lakehouse WAP**
  - **Objective**: Replace push `HelmDeploy` with pull-based GitOps reconciliation, execute Logic Apps Standard slot swaps, and enforce Write-Audit-Publish (WAP) quality gates.
  - **Prerequisites**: Week 23.
  - **Hands-On Lab & Module**: [`02_kubernetes_operator_pattern_for_data_workloads.md`](../reference/architectures/02_kubernetes_operator_pattern_for_data_workloads.md) · [`03_automated_data_quality_gates_and_wap.md`](../reference/architectures/03_automated_data_quality_gates_and_wap.md)
  - **Deliverable**: `argocd/gitops-app.yaml` manifest + WAP / Blue-Green promotion checklist.
  - **Interview Prep**: [`03_senior_platform_reliability_engineer.md`](../interview/03_senior_platform_reliability_engineer.md#q39-gitops-on-aks-compare-push-based-helmdeploy0-from-azure-pipelines-vs-pull-based-gitops-flux-v2--argocd-and-design-the-promotion-flow) (`Q3.9`, `Q3.10`)

- [ ] **Week 25 (`L3`) — Databricks Asset Bundles (`databricks.yml`), Microsoft Fabric & Cross-Platform dbt/Airflow**
  - **Objective**: Deploy Databricks jobs/DLT via DABs + Entra WIF, orchestrate Microsoft Fabric Deployment Pipelines, and preserve dbt Slim CI & Airflow cross-platform mastery.
  - **Prerequisites**: Week 19.
  - **Hands-On Lab & Module**: [`lab_07_aks_gitops_databricks_fabric.md`](../exercises/lab_07_aks_gitops_databricks_fabric.md) · [`09_data_platform_deployment_engineering`](../modules/09_data_platform_deployment_engineering/README.md)
  - **Deliverable**: Validated `databricks.yml` + `azure-pipelines-databricks-fabric.yml` + Fabric guide review.
  - **Interview Prep**: [`03_senior_platform_reliability_engineer.md`](../interview/03_senior_platform_reliability_engineer.md#q312-databricks-dabs--microsoft-fabric-cicd-integrate-azure-databricks-asset-bundles-databricksyml-and-microsoft-fabric-deployment-pipelines-into-one-azure-devops-release-workflow) (`Q3.12`, `Q2.A3`)

- [ ] **Week 26 (`L3`) — Azure Monitor KQL, Coordinated Rollbacks & SEV-1 Incident Drills**
  - **Objective**: Write 7-day baseline KQL anomaly alerts, execute coordinated TF/DACPAC/ADF/LogicApps rollback sequencing, and lead a blameless SEV-1 post-mortem.
  - **Prerequisites**: Weeks 17–25.
  - **Hands-On Lab & Module**: [`04_data_observability_and_statistical_anomaly_detection.md`](../reference/architectures/04_data_observability_and_statistical_anomaly_detection.md) · [`15_production_deployment_rollback.md`](../reference/runbooks/15_production_deployment_rollback.md)
  - **Deliverable**: Working Log Analytics KQL alert + simulated rollback table-top log.
  - **Interview Prep**: [`03_senior_platform_reliability_engineer.md`](../interview/03_senior_platform_reliability_engineer.md#q311-coordinated-multi-workload-rollback-ten-minutes-after-a-prod-release-terraform--dacpac--adf--logic-apps-smoke-tests-detect-broken-downstream-reconciliation-execute-the-exact-rollback-order-and-explain-why-terraformdacpac-differ-from-adflogic-apps) (`Q3.7`, `Q3.11`, `Q3.14`, `Q3.15`) · **Cert Context**: *Ready for AZ-104 & Advanced AZ-400*

---

## Phase 4: Architect & Platform Lead — Landing Zones, IDPs, FinOps & Strategy (`L4` | Weeks 27–36)

> **Prerequisites**: Phase 3 (`L3`) completed.  
> **Primary Curriculum**: [`level_4_architect_lead.md`](../curriculum/level_4_architect_lead.md) | **Core Module**: [Module J](../modules/10_devops_leadership_and_architecture/README.md) & [Flagship Project](../projects/enterprise-azure-data-platform-devops/README.md)

- [ ] **Week 27 (`L4`) — Multi-Subscription CAF Azure Landing Zones & Azure Policy**
  - **Objective**: Architect Management Group hierarchies (Platform Mgmt/Connectivity/DevOps + Corp Data Landing Zones) enforced via `Deny`/`DeployIfNotExists` Azure Policies.
  - **Prerequisites**: Week 20.
  - **Hands-On Lab & Module**: [`lab_08_landing_zone_idp_design.md`](../exercises/lab_08_landing_zone_idp_design.md) · [`level_4_architect_lead.md`](../curriculum/level_4_architect_lead.md#3-landing-zones)
  - **Deliverable**: Multi-subscription CAF Landing Zone diagram & policy assignment matrix.
  - **Interview Prep**: [`04_staff_data_platform_architect.md`](../interview/04_staff_data_platform_architect.md#q41-azure-landing-zones-design-a-multi-subscription-cloud-adoption-framework-caf-azure-landing-zone-for-a-regulated-enterprise-hosting-15-data-product-squads) (`Q4.1`)

- [ ] **Week 28 (`L4`) — Enterprise DevOps Operating Models & Team Topologies**
  - **Objective**: Replace central ticket bottlenecks with Stream-Aligned, Platform-as-a-Product, and Enabling Teams backed by clear RACI boundaries.
  - **Prerequisites**: Week 27.
  - **Hands-On Lab & Module**: [`level_4_architect_lead.md`](../curriculum/level_4_architect_lead.md#1-enterprise-devops-operating-models) · [`10_devops_leadership_and_architecture`](../modules/10_devops_leadership_and_architecture/README.md)
  - **Deliverable**: RACI boundary document & platform onboarding SLA charter.
  - **Interview Prep**: [`04_staff_data_platform_architect.md`](../interview/04_staff_data_platform_architect.md#q42-platform-operating-model--team-topologies-transition-a-120-person-data--cloud-organization-from-a-ticket-queued-central-devops-silo-to-a-scalable-platform-operating-model) (`Q4.2`)

- [ ] **Week 29 (`L4`) — Internal Developer Platforms (IDPs) & Golden Paths**
  - **Objective**: Design self-service workspace vending (Backstage / Azure Deployment Environments) delivering compliant data product repos in < 15 minutes with governed escape hatches.
  - **Prerequisites**: Week 28.
  - **Hands-On Lab & Module**: [`lab_08_landing_zone_idp_design.md`](../exercises/lab_08_landing_zone_idp_design.md) · [`level_4_architect_lead.md`](../curriculum/level_4_architect_lead.md#7-internal-developer-platforms)
  - **Deliverable**: 3-tier Golden Path vs Escape Hatch specification.
  - **Interview Prep**: [`04_staff_data_platform_architect.md`](../interview/04_staff_data_platform_architect.md#q43-internal-developer-platform--golden-paths-vs-escape-hatches-design-an-internal-developer-platform-idp-that-provisions-a-compliant-azure-data-product-workspace-in-under-15-minutes-while-accommodating-edge-case-workloads) (`Q4.3`)

- [ ] **Week 30 (`L4`) — Centralized Pipeline Governance & Multi-Workspace Drift Ops**
  - **Objective**: Automate org-wide compliance checks across 100+ repos via Azure DevOps APIs, schedule nightly `terraform plan` drift scans, and plan `azurerm` major upgrades in rings.
  - **Prerequisites**: Week 18.
  - **Hands-On Lab & Module**: [`level_4_architect_lead.md`](../curriculum/level_4_architect_lead.md#4-centralized-pipeline-governance) · [`level_4_architect_lead.md`](../curriculum/level_4_architect_lead.md#5-infrastructure-lifecycle-management)
  - **Deliverable**: Ring-based Terraform provider rollout plan + nightly drift-detection workflow spec.
  - **Interview Prep**: [`04_staff_data_platform_architect.md`](../interview/04_staff_data_platform_architect.md#q44-centralized-pipeline-governance-at-scale-enforce-zero-secret-wif-gitleaks-checkov-and-prod-approvals-across-150-repositories-without-manually-editing-150-repos) (`Q4.4`, `Q4.10`)

- [ ] **Week 31 (`L4`) — SRE Engineering: SLIs, SLOs, Error Budgets & Alert Quality**
  - **Objective**: Define tiered SLIs/SLOs for CI/CD platforms and data freshness, and enforce Error Budget release-freeze policies without burnout.
  - **Prerequisites**: Week 26.
  - **Hands-On Lab & Module**: [`level_4_architect_lead.md`](../curriculum/level_4_architect_lead.md#8-sre-and-reliability-engineering) · [`06_data_observability_alert_fatigue_and_threshold_tuning.md`](../reference/runbooks/06_data_observability_alert_fatigue_and_threshold_tuning.md)
  - **Deliverable**: Error Budget policy matrix & SLO definition table for 3 Tier-1 pipelines.
  - **Interview Prep**: [`04_staff_data_platform_architect.md`](../interview/04_staff_data_platform_architect.md#q47-sre--slis-slos--error-budgets-operationalize-slis-slos-and-error-budgets-across-cicd-platform-tooling-and-production-data-pipelines) (`Q4.7`)

- [ ] **Week 32 (`L4`) — Enterprise FinOps & Unit Economics**
  - **Objective**: Architect tag-based chargeback, Databricks Job/Serverless cluster policies, Azure SQL Serverless/Reservations, ADF DIU tuning, Logic Apps cost curves, and Log Analytics ingestion caps.
  - **Prerequisites**: Week 27.
  - **Hands-On Lab & Module**: [`dora-metrics-and-finops.md`](../modules/10_devops_leadership_and_architecture/dora-metrics-and-finops.md) · [`level_4_architect_lead.md`](../curriculum/level_4_architect_lead.md#9-finops)
  - **Deliverable**: Monthly FinOps unit-cost optimization model & Azure Policy tag enforcement config.
  - **Interview Prep**: [`04_staff_data_platform_architect.md`](../interview/04_staff_data_platform_architect.md#q46-finops-architecture--unit-economics-architect-an-enterprise-finops-strategy-for-an-azure-data--devops-platform-burning-180kmonth-with-35-unexplained-waste) (`Q4.6`)

- [ ] **Week 33 (`L4`) — Multi-Region BCDR, Compliance-as-Code & PIM Zero Standing Privilege**
  - **Objective**: Design paired-region failover (`RPO`/`RTO`) across Azure SQL, ADLS RA-GZRS, Key Vault, ADF, and standby DR agents alongside Entra PIM + immutable audit trails.
  - **Prerequisites**: Week 27.
  - **Hands-On Lab & Module**: [`level_4_architect_lead.md`](../curriculum/level_4_architect_lead.md#10-security-governance) · [`16_azure_monitor_alerts_and_platform_incidents.md`](../reference/runbooks/16_azure_monitor_alerts_and_platform_incidents.md)
  - **Deliverable**: RPO/RTO tiering matrix + GameDay DR failover checklist.
  - **Interview Prep**: [`04_staff_data_platform_architect.md`](../interview/04_staff_data_platform_architect.md#q48-enterprise-bcdr-design-a-multi-region-business-continuity--disaster-recovery-bcdr-architecture-across-paired-azure-regions-west-europe--north-europe-with-explicit-rpo-and-rto-tiers) (`Q4.8`, `Q4.9`)

- [ ] **Week 34 (`L4`) — DORA Metrics Telemetry & Technical Decision Records (TDRs)**
  - **Objective**: Measure DORA metrics honestly (guarding against Goodhart's Law) and author rigorous TDRs comparing ADO vs GitHub Actions and Azure SQL vs Databricks vs Fabric.
  - **Prerequisites**: Week 28.
  - **Hands-On Lab & Module**: [`tdr-template.md`](../modules/10_devops_leadership_and_architecture/templates/tdr-template.md) · [`dora-metrics-and-finops.md`](../modules/10_devops_leadership_and_architecture/dora-metrics-and-finops.md)
  - **Deliverable**: Completed TDR defending `.sqlproj` DACPAC or ADO/GitHub platform architecture.
  - **Interview Prep**: [`04_staff_data_platform_architect.md`](../interview/04_staff_data_platform_architect.md#q45-dora-metrics--developer-productivity-design-an-automated-dora-telemetry-pipeline-for-azure-devops-and-guard-against-goodharts-law-gaming) (`Q4.5`, `Q4.11`, `Q4.12`, `Q4.13`)

- [ ] **Week 35 (`L4`) — Technical Leadership, Risk-Tiered Governance & Mentoring**
  - **Objective**: Resolve security vs velocity deadlocks via automated Standard/Normal/Emergency change tiers and establish org-wide PR review standards.
  - **Prerequisites**: Week 34.
  - **Hands-On Lab & Module**: [`level_4_architect_lead.md`](../curriculum/level_4_architect_lead.md#12-technical-leadership) · [`level_4_architect_lead.md`](../curriculum/level_4_architect_lead.md#13-engineering-standards-and-mentoring)
  - **Deliverable**: Risk-tiered change matrix + standardized squad PR review rubric.
  - **Interview Prep**: [`04_staff_data_platform_architect.md`](../interview/04_staff_data_platform_architect.md#q414-technical-leadership--resolving-cross-team-conflict-mediate-a-standoff-between-a-fast-moving-payments-data-squad-demanding-prod-contributor-access-and-infosec-demanding-5-day-manual-change-advisory-board-cab-reviews-for-every-pr) (`Q4.14`)

- [ ] **Week 36 (`L4`) — Flagship Architecture Defense & Staff/Lead Mock Interviews**
  - **Objective**: Execute and defend the full [Enterprise Azure Data Platform DevOps Flagship Project](../projects/enterprise-azure-data-platform-devops/README.md) end-to-end and pass all 50 active-recall flashcards + Tier 4 executive whiteboard.
  - **Prerequisites**: Weeks 01–35.
  - **Hands-On Lab & Module**: [`enterprise-azure-data-platform-devops`](../projects/enterprise-azure-data-platform-devops/README.md) · [`06_sql_dacpac_adf_logicapps_delivery_architecture.md`](../reference/architectures/06_sql_dacpac_adf_logicapps_delivery_architecture.md)
  - **Deliverable**: Full flagship walkthrough + 12-month enterprise transformation pitch (`Q4.15`).
  - **Interview Prep**: [`04_staff_data_platform_architect.md`](../interview/04_staff_data_platform_architect.md#q415-whiteboard-scenario--12-month-enterprise-transformation-present-a-4-quarter-executive-roadmap-transforming-a-manual-portal-driven-azure-estate-into-a-zero-trust-idp-enabled-platform-engineering-organization) (`Q4.15`) & [`06_flashcards_deck_50.md`](../interview/06_flashcards_deck_50.md) · **Cert Context**: *Ready for AZ-305 & DP-700*

---

## Sister Repositories & Ecosystem Roadmaps

Explore interactive roadmaps across all 14 pillars of the lakehouse ecosystem:
- [Modern Data Engineer Central Hub](https://moderndataengineer.uk)
- [Databricks Handbook](https://github.com/santoshjammi29/data-engineering-handbook/tree/main/databricks)
- [PySpark Handbook](https://github.com/santoshjammi29/data-engineering-handbook/tree/main/pyspark)
- [SQL Handbook](https://github.com/santoshjammi29/data-engineering-handbook/tree/main/sql)
- [dbt Handbook](https://github.com/santoshjammi29/data-engineering-handbook/tree/main/sql/dbt)
- [Streaming Handbook](https://github.com/santoshjammi29/data-engineering-handbook/tree/main/data-system-design/streaming)
- [The Enterprise Azure DevOps, DataOps & Platform Engineering Handbook (This Repo)](../README.md)
- [System Design Handbook](https://github.com/santoshjammi29/data-engineering-handbook/tree/main/data-system-design)
- [Interview Handbook](https://github.com/santoshjammi29/data-engineering-handbook/tree/main/data-system-design/interview-preparation)
- [Security Handbook](https://github.com/santoshjammi29/data-engineering-handbook/tree/main/dataops-cicd/security)
