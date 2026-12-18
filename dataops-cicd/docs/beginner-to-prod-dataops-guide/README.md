# Beginner-to-Production DataOps & DevSecOps Mastery Guide

> **Audience**: Data Engineers, Analytics Engineers & Platform Engineers progressing from **Day-1 Local Dev (`L1`)** to **Zero-Trust Production Releases & `SEV-1` Incident Command (`L4`)**  
> **Primary Stack**: Git • Docker • Terraform (`azurerm ~> 4.0`) • GitHub Actions & Azure Pipelines • Databricks Asset Bundles (DABs) • dbt Slim CI • Kubernetes (AKS) / Serverless Compute • Unity Catalog & DevSecOps  
> **Navigation**: [DataOps Track Hub](../../README.md) · [Docs Index](../README.md) · [Cloud Security Track](../../security/README.md) · [Flagship 5-Env Project](../../projects/enterprise-azure-data-platform-devops/README.md)

---

![Beginner-to-Production DataOps & DevSecOps Lifecycle](../../../assets/whiteboards/beginner_to_prod_dataops_lifecycle.webp)
> *Hand-Drawn Whiteboard Blueprint: 5-Step Lakehouse Delivery Lifecycle (Local Dev → IaC → CI/CD → Safe Prod Rollout → Zero-Trust DevSecOps).*

---

## 1. DevOps → Modern DataOps in Plain English

Classic DevOps teaches five core tools. In a modern cloud lakehouse, each tool maps directly to a DataOps capability that protects data quality, schema contracts, and production SLAs:

- **Docker** → Package your Python, PySpark, dbt, or Airflow environments so pipelines run identically on your laptop and in production.
- **Terraform** → Provision and manage cloud lakehouse infrastructure (ADLS Gen2/S3, Databricks workspaces, Unity Catalog, Key Vault, Private Endpoints) using versioned code.
- **GitHub Actions / Azure Pipelines** → Automate linting, `pytest` / SQL checks, DevSecOps scans, and keyless deployments triggered by pull requests and merges.
- **Databricks Asset Bundles (DABs)** → Define, validate, and promote Lakeflow Jobs, pipelines, and schemas consistently across `DEV → TEST → SIT → UAT → PROD`.
- **dbt** → Version, test, document, and deploy SQL transformations like production software using Slim CI and model contracts.
- **Kubernetes (AKS) / Serverless Compute** → Scale and keep containerized data services (Airflow workers, Flink/Kafka, FastAPI, Spark-on-K8s) or serverless lakehouse jobs running reliably.

### Side-by-Side DevOps to DataOps Translation

| Classic DevOps Tool | Modern DataOps Equivalent | What It Owns in Production | Deep-Dive Repo Reference |
| :--- | :--- | :--- | :--- |
| **Docker** | **Multi-stage non-root Docker** (+ `uv` / distroless) | Reproducible runtime for dbt, Airflow, FastAPI & Spark tests | [Module 08: Containers & AKS](../../modules/08_containers_and_platform_engineering/README.md) |
| **Kubernetes** | **Serverless Compute / Private AKS + GitOps** | Auto-scaling compute for Lakeflow Jobs, Airflow, Flink/Kafka | [Module 08: Containers & AKS](../../modules/08_containers_and_platform_engineering/README.md) |
| **Jenkins** | **GitHub Actions / Azure Pipelines (OIDC)** | Event-driven, keyless CI/CD with branch policies & approval gates | [Module 01: YAML Pipelines](../../modules/01_azure_devops_yaml_pipelines/README.md) |
| **Terraform** | **Terraform (`azurerm ~> 4.0`) + Blob Lease State** | Landing zones, VNets, Private Endpoints, ADLS Gen2, Key Vault | [Module 05: Terraform IaC](../../modules/05_terraform_azure_iac/README.md) |
| **GitHub Actions** | **GitHub Actions / AzDO + DABs + dbt Slim CI** | Build-once immutable artifacts, 5-env promotion & WAP gates | [Module 09: DABs & Fabric](../../modules/09_data_platform_deployment_engineering/README.md) |

---

## 2. End-to-End Lifecycle: Commit to Production & Recovery

```mermaid
flowchart LR
    Step1["Step 1: Local Dev<br/>Git + Pre-Commit<br/>+ Multi-Stage Docker"] -->|"PR Trigger"| Step2["Step 2: IaC & Network<br/>Terraform Plan + Checkov<br/>+ Private Endpoints"]
    Step2 -->|"Build Once"| Step3["Step 3: CI/CD Delivery<br/>OIDC Auth + DABs<br/>+ dbt Slim CI"]
    Step3 -->|"CAB + Exclusive Lock"| Step4["Step 4: Prod Ops<br/>WAP + Monitoring KQL<br/>+ 12-Step SEV-1 Triage"]
    Step4 -.->|"Continuous Controls"| Step5["Step 5: DevSecOps<br/>4-Layer Secrets + SBOM<br/>+ Unity Catalog RLS"]
```

---

## 3. Step-by-Step 5-Chapter Progression Path (`L1 → L4`)

Follow the chapters in strict order. Every chapter uses the **4-Tier Progressive Disclosure Model** (mental model → runnable configuration → Bad-vs-Good anti-patterns → verification commands & repo cross-links).

| Step | Level | Chapter | Core Skills & Deliverables |
| :---: | :---: | :--- | :--- |
| **01** | `L1` | [**Foundations: Git, Pre-Commit & Hardened Docker**](01-foundations-git-docker-local-dev.md) | Trunk-based Git, squash merges, `.pre-commit-config.yaml`, multi-stage non-root distroless Docker, local `pytest` & `trivy` checks |
| **02** | `L2` | [**Infrastructure as Code: Terraform, Remote State & Networking**](02-iac-terraform-and-cloud-networking.md) | Blob lease state locking, keyless Entra WIF (`use_oidc = true`), saved `tfplan` artifacts, Private Endpoints, drift detection |
| **03** | `L2–L3` | [**CI/CD Delivery: GitHub Actions, Databricks DABs & dbt Slim CI**](03-cicd-github-actions-dabs-and-dbt.md) | Build-once immutability, keyless OIDC workflows, `databricks.yml` (`dev`/`staging`/`prod`), `run_as` Service Principals, dbt state deferral |
| **04** | `L3–L4` | [**Production Deployments, Rollbacks & SEV-1 Incident Triage**](04-production-deployments-and-incident-triage.md) | 5-env promotion (`DEV→TEST→SIT→UAT→PROD`), Write-Audit-Publish (WAP), `[READ-ONLY]` vs `[MUTATING]` safety, 12-step triage, KQL & rollbacks |
| **05** | `L3–L4` | [**DevSecOps, Supply-Chain & Lakehouse Security**](05-devsecops-and-lakehouse-security.md) | 4-layer secret scanning, SAST/SCA/Trivy/Cosign/SBOM, Envelope Encryption (DEK+KEK), Key Vault RBAC, Unity Catalog RLS/Masking, leak response |

---

## 4. Learner Readiness Checklist

Track your hands-on mastery from beginner to production on-call readiness:

- [ ] **Step 01 Complete**: Built a multi-stage non-root Python/dbt container, scanned it with `trivy image`, and passed local `pre-commit` hooks.
- [ ] **Step 02 Complete**: Configured remote Terraform state with `use_azuread_auth = true`, ran `terraform plan -out=tfplan`, and scanned with `checkov`.
- [ ] **Step 03 Complete**: Validated a Databricks Asset Bundle (`databricks bundle validate -t dev`) and authored a keyless OIDC GitHub Actions / Azure Pipelines workflow.
- [ ] **Step 04 Complete**: Practiced the 12-step incident methodology, separated `[READ-ONLY]` triage queries from `[MUTATING]` recovery actions, and rehearsed Delta Time Travel / DACPAC rollback.
- [ ] **Step 05 Complete**: Implemented 4-layer secret scanning, Cosign/SBOM signing, Unity Catalog dynamic column masking & RLS, and the 15-minute credential revocation runbook.

---

## 5. Companion Hands-On Labs & Reference Assets in This Repository

- **Hands-On Labs (`L1–L4`)**: [`exercises/README.md`](../../exercises/README.md) (21 guided labs from `lab_01_git_yaml_basics.md` to `lab_21_production_incident_leadership_rca.md`)
- **16 Production Incident Runbooks**: [`reference/runbooks/README.md`](../../reference/runbooks/README.md)
- **6 Security Incident Runbooks**: [`security/runbooks/`](../../security/README.md)
- **Flagship 5-Environment Project**: [`projects/enterprise-azure-data-platform-devops/README.md`](../../projects/enterprise-azure-data-platform-devops/README.md)
- **Tool Versions SSOT**: [`versions.json`](../../versions.json)
