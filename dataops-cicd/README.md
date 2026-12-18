<p align="center">
  <img src="assets/repo-header.svg" width="100%" alt="The Enterprise Azure DevOps, DataOps and Platform Engineering Handbook Header Banner" />
</p>

# The Enterprise Azure DevOps, DataOps & Platform Engineering Handbook

**Banking case study** · [Core infrastructure lifecycle](banking-core-infrastructure/README.md) · [Zero-day response](banking-core-infrastructure/05-zero-day.md) · [Python lab](banking-core-infrastructure/05-lab.md) · [Interview drills](banking-core-infrastructure/06-interview.md)

**CI/CD Engineering | Database DevOps | Azure Infrastructure as Code | Enterprise Release Management | Cloud Security | Platform Reliability | DevOps Leadership**

[![CI Validation](https://github.com/santoshjammi29/data-engineering-handbook/actions/workflows/ci.yml/badge.svg)](https://github.com/santoshjammi29/data-engineering-handbook/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg?style=flat-square)](LICENSE)
[![Ecosystem](https://img.shields.io/badge/Ecosystem-moderndataengineer.uk-0078D4?style=flat-square)](https://moderndataengineer.uk)

> **Primary Stack**: Azure Pipelines YAML • DevSecOps (SonarQube, OpenText Fortify, Checkmarx One, Snyk, Gitleaks, TruffleHog, Trivy, Checkov, OPA, SBOM) • Ansible & Packer • SQL `.sqlproj`/DACPAC (`SqlPackage`) • Azure Data Factory • Azure Logic Apps • Power BI & Fabric • Terraform (`azurerm ~> 4.0`) • Entra WIF • AKS GitOps • Databricks DABs • Azure Monitor KQL  
> **Secondary Cross-Platform Track**: GitHub Actions • Apache Airflow • dbt Slim CI • Multi-Cloud IaC Comparison

> **Navigation:** [Monorepo Hub](../README.md) · [80 Master Talking Points](../INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md) · [All 58 Visual Diagrams](../assets/whiteboards/README.md) · [Cloud Security Track](security/README.md)

### Quick Access: Interview Prep & Visual Diagrams

| Resource | Direct Links |
| :--- | :--- |
| **Tech Interview Prep** | [L1 DataOps](interview/01_dataops_engineer.md) · [L2 Platform Eng](interview/02_platform_engineer.md) · [L3 Senior SRE](interview/03_senior_platform_reliability_engineer.md) · [**L4 Staff + Talking Points**](interview/04_staff_data_platform_architect.md) · [**20 DevSecOps Scenarios**](interview/05_devsecops_and_production_support_scenarios.md) · [50 Flashcards](interview/06_flashcards_deck_50.md) |
| **Visual Diagrams** | [Azure DevOps Diagrams](docs/AZURE_DEVOPS_ARCHITECTURE_DIAGRAMS.md) · [Track Whiteboards](docs/whiteboard_diagrams/README.md) · [DevSecOps Scanners](../assets/whiteboards/enterprise_devsecops_scanner_pipeline.webp) · [4-Layer Secret Scanning](../assets/whiteboards/secret_scanning_defense_in_depth.webp) · [Ansible & Terraform](../assets/whiteboards/ansible_data_platform_automation_architecture.webp) |

<a id="start-here-3-paths"></a>

## Topics Directory at a Glance

| Level | Start here |
| --- | --- |
| Foundations | [Plan the curriculum](curriculum/README.md) · [Learn Azure DevOps](curriculum/level_1_foundations.md) · [Practice Git and YAML](exercises/lab_01_git_yaml_basics.md) |
| Implementation | [Choose a lab](exercises/README.md) · [Trace a release from DEV to PROD](projects/enterprise-azure-data-platform-devops/README.md) · [Find a pipeline module](modules/README.md) |
| Design and interview | [Draw the delivery architecture](docs/AZURE_DEVOPS_ARCHITECTURE_DIAGRAMS.md) · [Rehearse DataOps interview scenarios](interview/01_dataops_engineer.md) |
| Production | [Secure a data platform](security/README.md) · [Diagnose a DACPAC deployment failure](reference/runbooks/10_dacpac_deployment_failures_and_schema_conflicts.md) |

## Follow a SQL Server release

1. Inspect the [DACPAC pipeline](modules/02_sql_server_database_devops/azure-pipelines-dacpac.yml) to trace the build artifact into deployment.
2. Use the [SqlPackage lab](exercises/lab_03_sql_dacpac_sqlpackage.md) to review the deployment plan against the target database.
3. Follow the [approval and locking lab](exercises/lab_14_approvals_locks_servicenow.md) before promotion.
4. If the target schema differs from the plan, use the [DACPAC failure runbook](reference/runbooks/10_dacpac_deployment_failures_and_schema_conflicts.md) before retrying.

## Handbook Catalog (Generated from [`manifest.json`](manifest.json))

| Section | Count | Canonical Entry Point | Scope |
|---|:---:|---|---|
| **Curriculum (`L1`–`L4`)** | 4 levels | [`curriculum/README.md`](curriculum/README.md) | 43 Azure-first topics (11-section spec) + [cross-platform extended track](curriculum/extended/cross_platform_topics.md) |
| **Core Modules (`A`–`O`)** | 15 modules | [`modules/README.md`](modules/README.md) | Pipelines, SQL DACPAC, ADF, Logic Apps, Terraform, WIF, Release, AKS, DABs/Fabric, DevSecOps, Git, SRE, Power BI, Ansible |
| **Flagship Project (EBDP)** | 1 platform | [`projects/enterprise-azure-data-platform-devops/`](projects/enterprise-azure-data-platform-devops/README.md) | Multi-stage YAML templates, Terraform, `.sqlproj`, ADF, Logic Apps, DABs, Fabric/Power BI & rollback |
| **Hands-On Labs** | 21 labs | [`exercises/README.md`](exercises/README.md) | Guided `L1`–`L4` dry-run & test-subscription drills |
| **Architecture Blueprints** | 6 specs | [`reference/architectures/README.md`](reference/architectures/README.md) | IaC, AKS GitOps, WAP quality gates, KQL observability, ADO control plane, SQL/ADF/LA delivery |
| **Incident Runbooks** | 16 runbooks | [`reference/runbooks/README.md`](reference/runbooks/README.md) | Emergency decision trees & 12-section `SEV-1`/`SEV-2` recovery guides |
| **Interview & Flashcards** | 5 tiers + 1 deck | [`interview/README.md`](interview/README.md) | Role-tiered scenario banks (`L1`–`L4`, DevSecOps/SRE) + 50 active-recall flashcards |
| **Visual Diagrams** | 10 + 11 | [`docs/AZURE_DEVOPS_ARCHITECTURE_DIAGRAMS.md`](docs/AZURE_DEVOPS_ARCHITECTURE_DIAGRAMS.md) | 10 Azure DevOps diagrams, 18 Mermaid blueprints & 11 [ecosystem whiteboards](docs/whiteboard_diagrams/README.md) |
| **Docs & Governance** | Index | [`docs/README.md`](docs/README.md) | [Roadmap](docs/ROADMAP.md), [Taxonomy](docs/TAXONOMY.md), [Version Governance](docs/VERSION_AND_DEPENDENCY_GOVERNANCE.md), [Gap Analysis](docs/DEVSECOPS_AND_PRODUCTION_OPERATIONS_GAP_ANALYSIS.md) |

## Architecture Flow

```mermaid
flowchart TB
    PR["PR Validation + DevSecOps<br/>YAML, TF, .sqlproj, Gitleaks"] -->|"Build Once"| Pkg["Immutable Artifacts<br/>DACPAC + Bundle + SBOM"]
    Pkg -->|"Entra WIF OIDC"| NonProd["DEV → TEST → SIT → UAT<br/>Smoke & Approval Gates"]
    NonProd -->|"CAB + Exclusive Lock"| Prod["PROD Release<br/>SQL, ADF, Logic Apps, Fabric"]
    Prod -->|"Telemetry & Recovery"| Ops["Azure Monitor KQL &<br/>Runbooks"]
```

<a id="quickstart--local-validation"></a>

<details>
<summary>Quickstart — validate the handbook locally</summary>

```bash
git clone https://github.com/santoshjammi29/data-engineering-handbook/tree/main/dataops-cicd.git
cd dataops-cicd-handbook
python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
python3 scripts/interactive_shell.py --list
python3 scripts/run_tests.py && pytest tests/ -v
```

</details>

## Ecosystem & License

- Part of the **Modern Data Engineering Lakehouse Ecosystem** anchored by [**moderndataengineer.uk**](https://moderndataengineer.uk) (`14` specialized handbooks including `databricks-handbook`, `pyspark-handbook`, `sql-handbook`, `dbt-handbook`, `streaming-handbook`, `azure-cheat-sheet`, `security-handbook`).
- Distributed under the **[MIT License](LICENSE)** · Verified against [`versions.json`](versions.json) (`2026-12-02`).
