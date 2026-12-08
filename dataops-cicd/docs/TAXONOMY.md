# 🏛️ Enterprise Azure DevOps, DataOps & Platform Engineering Taxonomy

> **Canonical Controlled Vocabulary & Standards**  
> **Primary Track**: Azure DevOps, Database DevOps (DACPAC), Azure IaC, Cloud Security & Platform Engineering  
> **Ecosystem Hub**: [moderndataengineer.uk](https://moderndataengineer.uk) | **Baseline**: 2026 Enterprise Azure Cloud & Lakehouse Standards

---

## 1. Curriculum Mastery Levels (L1 → L4 Progression)

Every module, topic, lab, runbook, and interview tier maps to one of four progressive mastery levels aligned to the **Engineer-to-Architect Career Path**:

| Level | Code Enum | Target Role | Architectural & Engineering Expectations |
|:---:|:---:|---|---|
| **L1** | `foundations` / `L1` | **Foundations** (Associate / Junior Engineer) | Git workflows, DevOps lifecycle, Azure DevOps repos/boards/pipelines basics, YAML syntax, CI/CD principles, Azure resource hierarchy, SQL deployment basics, Linux & shell scripting. |
| **L2** | `practitioner` / `L2` | **Practitioner** (Azure DevOps / DataOps Engineer) | Multi-stage YAML pipelines, YAML templates & parameters, `.sqlproj` compilation & DACPAC/`SqlPackage` deployments, ADF GitOps & ARM CI/CD, Logic Apps (Consumption & Standard) deployment, Terraform fundamentals, Azure CLI & PowerShell automation. |
| **L3** | `senior` / `L3` | **Senior Engineer** (Senior Azure DevOps / Platform Engineer) | Reusable enterprise pipeline frameworks, deployment governance, expand-and-contract SQL migrations, Terraform modules & Azure Blob remote state locking, Azure VNet/Private Endpoints, Managed Identities & Workload Identity Federation, Key Vault integration, Azure Monitor/Log Analytics observability, incident management, Docker & AKS. |
| **L4** | `architect` / `L4` | **Architect / Lead** (DevOps Technical Lead / Platform Engineering Lead) | Enterprise DevOps operating models, multi-subscription Azure architecture, Azure Landing Zones, centralized pipeline governance, Internal Developer Platforms (IDPs), SRE error budgets & reliability engineering, FinOps, security governance, BCDR, technical leadership, TDRs & mentoring. |

---

## 2. Handbook Module Domains (Modules A–N)

| Module Code | Directory | Primary Azure-First Domain | Secondary / Cross-Platform Track |
|:---:|---|---|---|
| **Module A** | `modules/01_azure_devops_yaml_pipelines/` | Azure DevOps YAML Pipeline Engineering | GitHub Actions reusable workflows, trunk-based GitOps |
| **Module B** | `modules/02_sql_server_database_devops/` | SQL Server Database DevOps (`.sqlproj`, DACPAC, `SqlPackage`) | Flyway/Liquibase & automated data-diff regression |
| **Module C** | `modules/03_azure_data_factory_cicd/` | Azure Data Factory GitOps & ARM CI/CD | Cross-tool comparison with Apache Airflow DAG CI/CD |
| **Module D** | `modules/04_azure_logic_apps_cicd/` | Azure Logic Apps CI/CD (Consumption & Standard) | Event-driven serverless integration patterns |
| **Module E** | `modules/05_terraform_azure_iac/` | Terraform & Azure Infrastructure as Code (`azurerm`, Blob State) | Bicep comparison + AWS (`aws_s3`) & GCP cross-cloud matrix |
| **Module F** | `modules/06_azure_identity_and_security/` | Microsoft Entra ID, Workload Identity Federation, Key Vault & Zero-Trust | GitHub Actions OIDC, TruffleHog/Gitleaks, pre-commit hooks |
| **Module G** | `modules/07_release_management_and_production_ops/` | DEV/TEST/SIT/UAT/PROD Promotion, Approvals, ServiceNow ITSM, WAP & Rollback | Blue-Green swaps, Slim CI state deferral concepts |
| **Module H** | `modules/08_containers_and_platform_engineering/` | Docker, ACR, Kubernetes, AKS, Helm, GitOps (Flux/Argo) & IDPs | Spark-on-K8s Operator & KubernetesPodOperator patterns |
| **Module I** | `modules/09_data_platform_deployment_engineering/` | Azure Databricks (DABs) & Microsoft Fabric Git/Deployment Pipelines | dbt Core Slim CI, Lakehouse WAP & OpenLineage telemetry |
| **Module J** | `modules/10_devops_leadership_and_architecture/` | Enterprise Operating Models, Landing Zones, FinOps, DORA, TDRs & Incident Ownership | Cross-repo governance & blameless post-mortem culture |
| **Module K** | `modules/11_enterprise_devsecops_and_security_gates/` | DevSecOps Quality Gates: SonarQube, Checkmarx One, Snyk, Gitleaks, SBOM & Exceptions | Pipeline supply-chain hardening |
| **Module L** | `modules/12_enterprise_git_workflows_and_recovery/` | Visual Git Workflows, Commit Graphs, 15 Advanced Commands & 11 Recovery Drills | Trunk-based vs GitFlow trade-offs |
| **Module M** | `modules/13_enterprise_data_platform_production_support/` | Multi-Workload Production Support, 10 Cross-Service Simulations & KQL Observability | SRE SLIs/SLOs, error budgets & alert-fatigue tuning |
| **Module N** | `modules/14_powerbi_fabric_cicd_and_production_support/` | Power BI (`.pbip`), REST API `deployAll`, XMLA, Gateways, RLS/OLS & 20 Incident Playbooks | Fabric Deployment Pipelines integration |

---

## 3. Ecosystem 14 Technical Pillars Alignment

The repository continues to integrate cleanly with the 14-pillar Modern Data Engineering Lakehouse Ecosystem:

| Pillar ID | Pillar Name | Sibling Authority | Target Core Topics |
|:---:|---|---|---|
| **01** | **Apache Spark & Distributed Compute** | `pyspark-handbook`, `spark-experiments` | Catalyst optimizer, Tungsten memory, AQE, shuffle spill, skew salting, Arrow UDFs. |
| **02** | **Databricks Platform & Lakehouse** | `databricks-handbook`, `azure-databricks-project-blueprints` | Unity Catalog, Delta Live Tables, Lakeflow Jobs, Serverless, DABs GitOps, System Tables. |
| **03** | **SQL Server & Database Architecture** | `sql-handbook` | T-SQL query plans, columnstore, MVCC, `.sqlproj` DACPAC, `SqlPackage`, expand-contract. |
| **04** | **Modern Lakehouse Architectures** | `data-system-design-handbook` | Medallion architecture, Delta Lake, Apache Iceberg, Apache Hudi. |
| **05** | **System Design for Data** | `data-system-design-handbook` | Consensus, CAP/PACELC, circuit breakers, idempotency, active-active BCDR. |
| **06** | **General Data Engineering & Modeling** | `data-engineering-interview-handbook` | Kimball dimensional modeling, SCD Types 1–6, Data Vault 2.0, data contracts. |
| **07** | **dbt & Analytics Engineering** | `dbt-handbook` | dbt Mesh, Slim CI `state:modified+`, schema contracts, generic tests. |
| **08** | **Data Lake Architecture & Formats** | `data-system-design-handbook` | ADLS Gen2 hierarchical namespace, small file compaction, Liquid Clustering. |
| **09** | **DevOps, CI/CD & Orchestration (Primary Hub)** | `dataops-cicd-handbook` | Azure DevOps YAML, DACPAC, ADF/Logic Apps CI/CD, Terraform AzureRM, Entra WIF, AKS/IDP, plus Airflow & GitHub Actions secondary tracks. |
| **10** | **Microsoft Fabric & OneLake** | `azure-cheat-sheet` | Fabric Git integration, deployment pipelines, OneLake Shortcuts, Direct Lake. |
| **11** | **Azure Data Factory & Integration** | `azure-cheat-sheet` | ADF Git mode, `adf_publish` ARM, SHIR HA, global parameters, Logic Apps integration. |
| **12** | **Power BI & Semantic Layer** | `azure-cheat-sheet` | VertiPaq compression, DAX context transition, Direct Lake, deployment pipelines. |
| **13** | **Python for Data Engineering** | `pyspark-handbook` | PyArrow, Polars, asyncio, Pydantic data contracts, pytest validation gates. |
| **14** | **Real-Time Streaming & Event Architecture** | `streaming-handbook` | Azure Event Hubs, Kafka KRaft, Flink stateful streams, Debezium CDC, DLQs. |

---

## 4. Mandatory 11-Section Topic Specification

Every curriculum topic defined in `curriculum/` and `topics/` must include:
1. **Definition**
2. **Why It Matters**
3. **Architecture**
4. **Technical Mechanics**
5. **Practical Implementation**
6. **Production Considerations**
7. **Common Failure Scenarios**
8. **Troubleshooting**
9. **Interview Questions**
10. **Official Documentation References**
11. **Prerequisites and Related Topics**

---

## 5. Approved Primary Authoritative Sources

- Microsoft Learn — Azure DevOps & Azure Pipelines (`learn.microsoft.com/azure/devops`)
- Microsoft Azure Architecture Center (`learn.microsoft.com/azure/architecture`)
- SQL Server & SqlPackage Documentation (`learn.microsoft.com/sql/tools/sqlpackage`)
- Azure Data Factory & Azure Logic Apps Documentation (`learn.microsoft.com/azure/data-factory`, `learn.microsoft.com/azure/logic-apps`)
- HashiCorp Terraform & AzureRM Provider Documentation (`developer.hashicorp.com/terraform`)
- Databricks Asset Bundles & Microsoft Fabric CI/CD Documentation (`docs.databricks.com`, `learn.microsoft.com/fabric`)
- Kubernetes & Docker Documentation (`kubernetes.io/docs`, `docs.docker.com`)
- DORA State of DevOps & Cloud Adoption Framework (CAF) Landing Zones

---

## 6. Controlled Tag Vocabulary

`azure-devops`, `yaml-pipelines`, `templates`, `dacpac`, `sqlpackage`, `sqlproj`, `azure-sql`, `adf`, `logic-apps`, `terraform`, `azurerm`, `bicep`, `entra-id`, `workload-identity-federation`, `oidc`, `managed-identity`, `key-vault`, `private-endpoints`, `azure-policy`, `azure-monitor`, `aks`, `docker`, `helm`, `gitops`, `idp`, `databricks-dabs`, `microsoft-fabric`, `release-management`, `expand-contract`, `sre`, `finops`, `dora-metrics`, `github-actions`, `airflow`, `dbt`, `wap`, `zero-trust`.
