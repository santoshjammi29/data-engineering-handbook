<div align="center">

# Data Engineering Handbook

**Open-source monorepo for Modern Data Engineering, Lakehouse Architecture, Production Runbooks & Technical Interview Preparation.**

[![Monorepo CI](https://github.com/santoshjammi29/data-engineering-handbook/actions/workflows/ci.yml/badge.svg)](https://github.com/santoshjammi29/data-engineering-handbook/actions/workflows/ci.yml)
[![Security](https://github.com/santoshjammi29/data-engineering-handbook/actions/workflows/security.yml/badge.svg)](https://github.com/santoshjammi29/data-engineering-handbook/actions/workflows/security.yml)
[![Companion Site](https://img.shields.io/badge/Web_Portal-moderndataengineer.uk-0ea5e9?style=flat-square)](https://moderndataengineer.uk)
[![Files](https://img.shields.io/badge/Tracked_Files-2%2C004-10b981?style=flat-square)](docs/INVENTORY.md)
[![Whiteboards](https://img.shields.io/badge/Whiteboards-95-6366f1?style=flat-square)](assets/whiteboards/README.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-slate?style=flat-square)](LICENSE)

[Start Here](#start-here--choose-your-goal) · [Core Tracks](#complete-tracks--sub-tracks-directory) · [Verified Labs](#quick-start--verified-labs) · [Architecture](#ecosystem-map) · [Contributing](CONTRIBUTING.md)

</div>

---

## Featured Spotlights

- **Spark & Databricks Study** · [21 long videos, 136 worked questions and 21 recaps](databricks/projects/video-study/README.md)
- **Data Engineering & Platform Architecture (1,200 Concepts)** · [6 tracks, 120 modules, 240 drills, 120 cases, 12 projects & 12 verified labs](curriculum-1200/README.md) · [`verify_labs.py`](curriculum-1200/verify_labs.py)
- **Heavy Spark Workloads** · [Create and size a cluster](databricks/projects/heavy-spark/README.md) · [Optimize production jobs](databricks/projects/heavy-spark/operations.md) · [`size.py`](databricks/projects/heavy-spark/size.py)
- **Advanced Spark & Databricks** · [Investigate a 90% settlement overstatement](databricks/projects/settlement-lab/README.md) · [78 timestamped exercises](databricks/projects/settlement-lab/sources.md)

---

## Ecosystem Map

```mermaid
flowchart LR
  HB["data-engineering-handbook (2,004 files · 6 tracks)"] --> WB["95 Synced Architecture Whiteboards"]
  HB --> MDE["moderndataengineer.uk (Interactive Portal · 24 Hubs · 11 Labs)"]
  HB --> PRO["SantoshJammiProfile (9 Role PDFs · 8 Case Studies)"]
```

---

## Start Here — Choose Your Goal

| What Are You Doing Today? | Direct Entry Point | What You Get |
| :--- | :--- | :--- |
| **Preparing for a Tech Interview** | **[90 Master Talking Points](INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md)** · **[Interview Prep Hub](data-system-design/interview-preparation/README.md)** · **[Python Full-Stack Interviews](python-fullstack-engineering/interview/README.md)** · **[40 DE Terms](docs/40_data_engineering_terms.md)** | Role-tiered Q&A (`Junior` → `Distinguished`), 1,000+ Qs & scenarios, 660+ flashcards, glossary |
| **Comparing Cloud Platforms & Models** | **[Databricks vs Snowflake vs Fabric](docs/databricks_vs_snowflake_vs_fabric.md)** · **[OBT vs Star vs Data Vault](data-system-design/docs/obt_vs_star_schema_vs_data_vault.md)** · **[ClickHouse vs DuckDB/Trino](sql/docs/clickhouse_olap_internals_and_duckdb_comparison.md)** | Side-by-side platform FinOps, table modeling benchmarks & OLAP internals |
| **Building AI / RAG & MLOps Systems** | **[AI, Agentic RAG & MLOps](python-fullstack-engineering/docs/ai_rag_mlops/README.md)** · **[LangGraph & Deep Agents](python-fullstack-engineering/docs/ai_rag_mlops/01_langchain_langgraph_deep_agents.md)** · **[Vector DB Cost Math](python-fullstack-engineering/docs/ai_rag_mlops/03_langsmith_observability_and_vector_db_cost_math.md)** | Stateful LangGraph HITL, Vectorless vs Hybrid RRF, LLM Gateways, MLflow + DVC + PSI drift |
| **Walking End-to-End Production Stories** | **[Production Chronicles](production-chronicles/README.md)** · **[FinScale Platform Spine](production-chronicles/00_platform_spine_and_architecture.md)** | 7 full-lifecycle stories (ADF, SSMS, Databricks, Azure DevOps, Power BI, Fabric, Synapse) |
| **Building Full-Stack Python & Banking Platforms** | **[Python Full-Stack](python-fullstack-engineering/README.md)** · **[Flagship Platform](python-fullstack-engineering/flagship-platform/README.md)** · **[20 Projects](python-fullstack-engineering/projects/README.md)** | 10-level curriculum (`46` modules, `558` examples), FastAPI + Polars + DuckDB + 32 controls |
| **Learning Core Technologies** | **[Databricks](databricks/README.md)** · **[PySpark](pyspark/README.md)** · **[SQL](sql/README.md)** · **[dbt](sql/dbt/README.md)** | 105-recipe curricula, Bad-vs-Good patterns, E2E labs & runnable tests |
| **Reviewing Architecture Whiteboards** | **[Visual Whiteboards Gallery](assets/whiteboards/README.md)** | **95** hand-drawn `1376×768` WebP diagrams organized by domain |
| **Designing Systems & Streaming** | **[System Design](data-system-design/README.md)** · **[Streaming & CDC](data-system-design/streaming/README.md)** | Delta/Iceberg/Hudi, Kafka KRaft, Flink RocksDB, Debezium CDC, WAP & backfills |
| **Hardening PySpark in Production** | **[Security](pyspark/docs/pyspark_security_and_compliance_guide.md)** · **[DABs GitOps](pyspark/docs/pyspark_gitops_cicd_and_dabs_guide.md)** · **[FinOps](pyspark/docs/pyspark_finops_cluster_sizing_and_photon_guide.md)** · **[Runbook 07](pyspark/reference/runbooks/07-spark-security-gitops-and-finops-triage.md)** | Zero Trust encryption, Service Principal DABs, wave math & 3 E2E projects |
| **Practising Git & DevOps Scripting** | **[Coding Lessons](dataops-cicd/banking-core-infrastructure/coding/README.md)** · **[Git Internals & DR](dataops-cicd/banking-core-infrastructure/coding/05-git-internals-and-disaster-recovery-deep-dive.md)** | Bisect, worktrees, safe recovery matrix, Bash/Python/PowerShell + tests |
| **Mastering DataOps, DevSecOps & IaC** | **[DataOps & CI/CD](dataops-cicd/README.md)** · **[Cloud Security](dataops-cicd/security/README.md)** · **[Terraform+Bicep Starter](dataops-cicd/exercises/terraform_lakehouse_starter/README.md)** | 15 modules, Zero Trust, OIDC/WIF, CMK, Trivy/Cosign/SBOM & IaC policy gates |
| **Triaging Production Incidents** | **[DataOps Runbooks](dataops-cicd/reference/runbooks/README.md)** · **[Databricks Runbooks](databricks/reference/runbooks/)** · **[Python Runbooks (50)](python-fullstack-engineering/runbooks/README.md)** | Emergency decision trees, `SEV-1` recovery playbooks & reconciliation drills |

---

## Complete Tracks & Sub-Tracks Directory

| Track / Sub-Track | Reading Guide | Interview Prep | Visual Diagrams | Core Focus |
| :--- | :--- | :--- | :--- | :--- |
| **1. Databricks & Lakehouse** | [Guide](databricks/README.md) · [Free Edition Quickstart](databricks/docs/databricks_free_edition_e2e_quickstart.md) · [Lakeflow Designer](databricks/docs/lakeflow_designer_declarative_streaming.md) | [Staff Q&A](databricks/interview/04_staff_and_principal_lakehouse_architect.md) · [Flashcards](databricks/interview/05_flashcards_deck_50.md) | [Diagrams](databricks/docs/whiteboards/index.md) | 105 recipes, Delta 3.x, Unity Catalog, Lakeflow DLT, Photon, DABs, FinOps |
| ↳ Azure, Fabric & DP-700 | [Guide](databricks/azure-reference/README.md) · [DP-700 Exam Mapping](databricks/azure-reference/dp700_exam_mapping.md) | [Staff Q&A](databricks/azure-reference/interview/04_staff_and_principal_solutions_architect.md) · [Flashcards](databricks/azure-reference/interview/05_flashcards_deck_50.md) | [Diagrams](databricks/azure-reference/docs/whiteboard_diagrams/README.md) | ADLS Gen2, ADF, Synapse, Fabric OneLake/CU labs, DP-700, Power BI VertiPaq/DAX & PBIP/TMDL |
| ↳ AWS & GCP Multi-Cloud (`DEA-C01`) | [AWS + DEA-C01 Reference](databricks/aws-reference/README.md) · [GCP Reference](databricks/gcp-reference/README.md) | [DEA-C01 50-Q Drill](databricks/aws-reference/dea_c01_50_questions.md) | [Platform Matrix](docs/databricks_vs_snowflake_vs_fabric.md) | S3/Glue/Athena, Kinesis/Lambda/Step Functions, BigQuery Slots, Pub/Sub/Dataflow, Composer |
| ↳ Production Blueprints | [Guide](databricks/projects/blueprints/README.md) | [Defense Guide](databricks/projects/blueprints/README.md) | [Diagrams](assets/whiteboards/README.md#1-databricks-delta-lake--lakehouse) | Retail Lakehouse, Real-Time Payments Fraud/AML, Warehouse Cutover |
| ↳ Banking Risk & ALM | [Guide](databricks/projects/banking-risk/README.md) | [Defense Guide](databricks/projects/banking-risk/README.md) | [BCBS 239](assets/whiteboards/banking_risk_alm_bcbs239_architecture.webp) | BCBS 239 lineage governance, IFRS 9 ECL staging, IRRBB shocks |
| **2. PySpark & Spark Internals** | [Guide](pyspark/README.md) | [Staff Q&A](pyspark/interview/04_staff_and_principal_spark_architect.md) · [Flashcards](pyspark/interview/05_flashcards_deck_50.md) | [Diagrams](pyspark/docs/whiteboard_diagrams/README.md) | 105 recipes, 3 E2E labs, Security/DABs/FinOps, 3 cheat sheets, Runbook 07 |
| ↳ Spark Experiments | [Guide](pyspark/experiments/README.md) | [Perf Benchmarks](pyspark/experiments/README.md) | [Skew & Memory](assets/whiteboards/README.md#2-pyspark-catalyst-aqe--compute-internals) | Runnable `.ipynb` benchmarks for skew salting, broadcast, spill & bucketing |
| **3. SQL & Analytics Eng** | [Guide](sql/README.md) · [Snowflake Hub](sql/snowflake/README.md) · [ClickHouse OLAP](sql/docs/clickhouse_olap_internals_and_duckdb_comparison.md) | [Staff Q&A](sql/interview/04_staff_and_lakehouse_architect.md) · [Flashcards](sql/interview/05_flashcards_deck_50.md) | [Diagrams](sql/docs/whiteboard_diagrams/README.md) | 105 ANSI SQL exercises, Snowflake FinOps/Dynamic Tables, ClickHouse `MergeTree`, DuckDB |
| ↳ dbt Handbook | [Guide](sql/dbt/README.md) | [Staff Q&A](sql/dbt/interview/04_staff_principal_data_architect.md) · [Flashcards](sql/dbt/interview/05_flashcards_deck_50.md) | [Diagrams](sql/dbt/docs/whiteboard_diagrams/README.md) | dbt Mesh producer-consumer lab, microbatch, contracts, Slim CI, Semantic Layer |
| **4. Data System Design** | [Guide](data-system-design/README.md) · [OBT vs Star vs Data Vault](data-system-design/docs/obt_vs_star_schema_vs_data_vault.md) · [Docker Lab](data-system-design/labs/docker_for_data_engineers/README.md) | [Distinguished Q&A](data-system-design/interview/04_distinguished_enterprise_architect.md) · [Flashcards](data-system-design/interview/05_flashcards_deck_50.md) | [Diagrams](data-system-design/docs/whiteboard_diagrams/README.md) | Delta vs Iceberg vs Hudi, OBT/Star/Data Vault, Data Mesh, Docker ETL, WAP & backfills |
| ↳ Streaming & CDC | [Guide](data-system-design/streaming/README.md) | [Staff Q&A](data-system-design/streaming/interview/04_staff_principal_streaming_architect.md) · [Flashcards](data-system-design/streaming/interview/05_flashcards_deck_50.md) | [Diagrams](data-system-design/streaming/docs/whiteboard_diagrams/README.md) | Kafka KRaft, Flink RocksDB, Debezium CDC, Docker Compose lab, EOS & DLQ |
| ↳ Interview Preparation | [Guide](data-system-design/interview-preparation/README.md) | [20 Pillars & 595+ Qs](data-system-design/interview-preparation/README.md) | [Whiteboards](docs/shared/handbook_whiteboard_blueprints.md) | End-to-end system design playbooks, rubrics & architecture drills |
| **5. DataOps, CI/CD & Ansible** | [Guide](dataops-cicd/README.md) | [Staff Q&A](dataops-cicd/interview/04_staff_data_platform_architect.md) · [20 Scenarios](dataops-cicd/interview/05_devsecops_and_production_support_scenarios.md) | [Diagrams](dataops-cicd/docs/whiteboard_diagrams/README.md) | 15 modules: Azure Pipelines, Terraform+Bicep, Fortify, SonarQube, Git DR |
| ↳ Cloud & Lakehouse Security | [Guide](dataops-cicd/security/README.md) | [Principal/CISO Q&A](dataops-cicd/security/interview/04_principal_security_architect_and_ciso_defense.md) · [Flashcards](dataops-cicd/security/interview/05_flashcards_deck_50.md) | [Diagrams](dataops-cicd/security/docs/whiteboard_diagrams/README.md) | Zero Trust perimeter, OIDC/WIF, CMK envelope encryption, Trivy/Cosign/SBOM |
| **6. Python Full-Stack Data Eng** | [Guide](python-fullstack-engineering/README.md) | [Distinguished Q&A](python-fullstack-engineering/interview/05_distinguished_architect.md) · [Flashcards (210)](python-fullstack-engineering/interview/06_flashcards.md) · [105 Talking Points](python-fullstack-engineering/INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md) | [32 Diagrams](python-fullstack-engineering/docs/whiteboard_diagrams/README.md) | 10 levels (`46` modules), 558 examples, 205 exercises, 20 projects, flagship banking platform |

---

## Quick Start & Verified Labs

```bash
git clone https://github.com/santoshjammi29/data-engineering-handbook.git
cd data-engineering-handbook

# Verify Phase 1 stdlib labs (zero external dependencies)
python3 sql/dbt/labs/dbt_mesh_producer_consumer/verify_mesh.py
python3 databricks/azure-reference/labs/powerbi_pbip_tmdl/verify_tmdl.py
python3 databricks/azure-reference/labs/fabric_onelake_shortcuts_cu_lab/verify_fabric_onelake.py
python3 databricks/azure-reference/labs/powerbi_vertipaq_dax_lab/verify_vertipaq_dax.py
python3 dataops-cicd/exercises/terraform_lakehouse_starter/validate_iac.py
python3 data-system-design/streaming/labs/pyiceberg_vs_delta_benchmark.py

# Run repository-wide integrity checks
python3 scripts/check_invariants.py
python3 tools/audit.py
python3 tools/counts.py --check
```

---

## Where to Go Next

- [Study plans and interview preparation](docs/study-plans.md) — 7-day sprint, full curriculum order, role-tiered interview ladder
- [Repository map and local validation](docs/repository-map.md) — directory tree, test commands, `tools/audit.py`
- [Inventory counts (generated)](docs/INVENTORY.md) · [Architecture](docs/ARCHITECTURE.md) · [Refactor status](docs/REFACTOR_STATUS.md)

---

## Companion Ecosystem & Governance

| Repository | Role |
| :--- | :--- |
| [santoshjammi29/moderndataengineer](https://github.com/santoshjammi29/moderndataengineer) | Interactive web platform ([moderndataengineer.uk](https://moderndataengineer.uk)) |
| [santoshjammi29/data-engineering-handbook](https://github.com/santoshjammi29/data-engineering-handbook) | This unified learning & practice monorepo |
| [santoshjammi29/SantoshJammiProfile](https://github.com/santoshjammi29/SantoshJammiProfile) | Personal portfolio & technical profile |

* **CI Pipeline:** [`.github/workflows/ci.yml`](.github/workflows/ci.yml) · **Secret Scanning:** [`.github/workflows/security.yml`](.github/workflows/security.yml)
* **Governance:** [`CONTRIBUTING.md`](CONTRIBUTING.md) · [`SECURITY.md`](SECURITY.md) · [`LICENSE`](LICENSE)
