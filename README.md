# Data Engineering Handbook

**DataEngineerWiki** · [21 long videos, 136 worked questions and 21 recaps](databricks/projects/video-study/README.md)

**Data Engineering & Platform Architecture (1,200 Concepts)** · [6 tracks, 120 modules, 240 drills, 120 cases, 12 projects & 12 verified labs](curriculum-1200/README.md) · [Run lab checks](curriculum-1200/verify_labs.py)

**Heavy Spark workloads** · [Create and size a cluster](databricks/projects/heavy-spark/README.md) · [Optimize and maintain production jobs](databricks/projects/heavy-spark/operations.md) · [Sizing calculator](databricks/projects/heavy-spark/size.py)

**Advanced Spark and Databricks** · [Investigate a 90% settlement overstatement](databricks/projects/settlement-lab/README.md) · [78 timestamped video exercises](databricks/projects/settlement-lab/sources.md)

> Unified open-source learning, system architecture, hands-on engineering, and technical interview preparation monorepo for Modern Data Engineering & Lakehouse Architecture — backing [moderndataengineer.uk](https://moderndataengineer.uk).

**Quick Jump:** [Start Here](#start-here--choose-your-goal) · [Tracks](#complete-tracks--sub-tracks-directory) · [Where to go next](#where-to-go-next)

---

## Start Here — Choose Your Goal

| What Are You Doing Today? | Direct Entry Point | What You Get |
| :--- | :--- | :--- |
| **Preparing for a Tech Interview** | **[90 Master Talking Points](INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md)** · **[Interview Prep Hub](data-system-design/interview-preparation/README.md)** · **[Python Full-Stack Interviews](python-fullstack-engineering/interview/README.md)** | Role-tiered Q&A (`Junior` → `Distinguished`), 1,000+ Qs & scenarios, 660+ active-recall flashcards |
| **Walking End-to-End Production Stories** | **[Production Chronicles](production-chronicles/README.md)** · **[FinScale Platform Spine](production-chronicles/00_platform_spine_and_architecture.md)** | 7 full-lifecycle FinScale stories (ADF, SSMS/T-SQL, Databricks, Azure DevOps YAML, Power BI, Fabric, Synapse): Config → Dev → Test → CI/CD → Security → Tuning → `SEV-1` |
| **Building Full-Stack Python & Banking Data Platforms** | **[Python Full-Stack Engineering](python-fullstack-engineering/README.md)** · **[Flagship Platform](python-fullstack-engineering/flagship-platform/README.md)** · **[20 Projects](python-fullstack-engineering/projects/README.md)** | 10-level curriculum (`46` modules, `558` examples), FastAPI + Streamlit + Polars + DuckDB + 32 banking controls |
| **Reviewing Architecture Diagrams** | **[Visual whiteboards gallery](assets/whiteboards/README.md)** | All architecture diagrams organized by domain |
| **Learning a Core Technology** | **[Databricks](databricks/README.md)** · **[PySpark](pyspark/README.md)** · **[SQL](sql/README.md)** · **[dbt](sql/dbt/README.md)** | 105-recipe curricula, Bad-vs-Good patterns, runnable notebooks & SQL exercises |
| **Designing Systems & Streaming** | **[System Design](data-system-design/README.md)** · **[Streaming & CDC](data-system-design/streaming/README.md)** | Delta/Iceberg/Hudi internals, Kafka KRaft, Flink RocksDB, Debezium CDC, WAP & backfills |
| **Practising Git and DevOps scripting** | [Coding lessons](dataops-cicd/banking-core-infrastructure/coding/README.md) · [Git incident playbook](dataops-cicd/banking-core-infrastructure/coding/03-incidents.md) | Local conflict and bisect drill, Bash, Python, PowerShell and JavaScript |
| **Operating a banking application** | [Core infrastructure lifecycle](dataops-cicd/banking-core-infrastructure/README.md) · [Zero-day response](dataops-cicd/banking-core-infrastructure/05-zero-day.md) | Follow a statement service from Azure setup through Nexus releases, recovery and retirement |
| **Mastering DevOps, DevSecOps & Security** | **[DataOps & CI/CD](dataops-cicd/README.md)** · **[Cloud Security](dataops-cicd/security/README.md)** | 15 modules (Azure DevOps, SonarQube, Fortify, Secret Scanners, Ansible, Terraform, WIF, Zero Trust) |
| **Triaging Production Incidents** | **[DataOps Runbooks](dataops-cicd/reference/runbooks/README.md)** · **[Databricks Runbooks](databricks/reference/runbooks/)** · **[Python Platform Runbooks (50)](python-fullstack-engineering/runbooks/README.md)** | Emergency decision trees, `SEV-1` recovery playbooks, Spark OOM, API/DB/Kafka & banking reconciliation drills |

---

## Complete Tracks & Sub-Tracks Directory

Every track below provides direct one-click links to its **Reading Guide**, **Interview Bank**, **Staff/Principal Talking Points**, and **Visual Diagrams**:

| Track / Sub-Track | Reading Guide | Tech Interview Prep | Visual Diagrams | Core Focus |
| :--- | :--- | :--- | :--- | :--- |
| **1. Databricks & Lakehouse** | [Guide](databricks/README.md) | [Staff Q&A](databricks/interview/04_staff_and_principal_lakehouse_architect.md) · [Flashcards](databricks/interview/05_flashcards_deck_50.md) | [Diagrams](databricks/docs/whiteboards/index.md) | 105 recipes, Delta 3.x, Unity Catalog, Lakeflow DLT, Photon, DABs, FinOps |
| ↳ Azure & Fabric Reference | [Guide](databricks/azure-reference/README.md) | [Staff Q&A](databricks/azure-reference/interview/04_staff_and_principal_solutions_architect.md) · [Flashcards](databricks/azure-reference/interview/05_flashcards_deck_50.md) | [Diagrams](databricks/azure-reference/docs/whiteboard_diagrams/README.md) | ADLS Gen2, ADF, Synapse, Fabric OneLake, Direct Lake, Bicep IaC |
| ↳ Production Blueprints | [Guide](databricks/projects/blueprints/README.md) | [Defense Guide](databricks/projects/blueprints/README.md) | [Diagrams](assets/whiteboards/README.md#1-databricks-delta-lake--lakehouse) | Retail Lakehouse, Real-Time Payments Fraud/AML, Warehouse Cutover |
| ↳ Banking Risk & ALM | [Guide](databricks/projects/banking-risk/README.md) | [Defense Guide](databricks/projects/banking-risk/README.md) | [BCBS 239](assets/whiteboards/banking_risk_alm_bcbs239_architecture.webp) | BCBS 239 lineage governance, IFRS 9 ECL staging, IRRBB shocks |
| **2. PySpark & Spark Internals** | [Guide](pyspark/README.md) | [Staff Q&A](pyspark/interview/04_staff_and_principal_spark_architect.md) · [Flashcards](pyspark/interview/05_flashcards_deck_50.md) | [Diagrams](pyspark/docs/whiteboard_diagrams/README.md) | 105 PySpark recipes, Catalyst/AQE, Arrow UDFs, Streaming, Spark 4.0 |
| ↳ Spark Experiments | [Guide](pyspark/experiments/README.md) | [Perf Benchmarks](pyspark/experiments/README.md) | [Skew & Memory](assets/whiteboards/README.md#2-pyspark-catalyst-aqe--compute-internals) | Runnable `.ipynb` benchmarks for skew salting, broadcast, spill & bucketing |
| **3. SQL & Analytics Eng** | [Guide](sql/README.md) | [Staff Q&A](sql/interview/04_staff_and_lakehouse_architect.md) · [Flashcards](sql/interview/05_flashcards_deck_50.md) | [Diagrams](sql/docs/whiteboard_diagrams/README.md) | 105 ANSI SQL exercises, execution plans, B-Tree/GIN/BRIN, MVCC, DuckDB |
| ↳ dbt Handbook | [Guide](sql/dbt/README.md) | [Staff Q&A](sql/dbt/interview/04_staff_principal_data_architect.md) · [Flashcards](sql/dbt/interview/05_flashcards_deck_50.md) | [Diagrams](sql/dbt/docs/whiteboard_diagrams/README.md) | dbt Mesh, microbatch incremental models, contracts, Slim CI, Semantic Layer |
| **4. Data System Design** | [Guide](data-system-design/README.md) | [Distinguished Q&A](data-system-design/interview/04_distinguished_enterprise_architect.md) · [Flashcards](data-system-design/interview/05_flashcards_deck_50.md) | [Diagrams](data-system-design/docs/whiteboard_diagrams/README.md) | Delta vs. Iceberg vs. Hudi, Data Mesh, WAP, backfills, ACID concurrency |
| ↳ Streaming & CDC | [Guide](data-system-design/streaming/README.md) | [Staff Q&A](data-system-design/streaming/interview/04_staff_principal_streaming_architect.md) · [Flashcards](data-system-design/streaming/interview/05_flashcards_deck_50.md) | [Diagrams](data-system-design/streaming/docs/whiteboard_diagrams/README.md) | Kafka KRaft, Flink RocksDB checkpointing, Debezium CDC, EOS & DLQ |
| ↳ Interview Preparation | [Guide](data-system-design/interview-preparation/README.md) | [20 Pillars & 595+ Qs](data-system-design/interview-preparation/README.md) | [Whiteboards](docs/shared/handbook_whiteboard_blueprints.md) | End-to-end system design playbooks, rubrics & architecture drills |
| **5. DataOps, CI/CD & Ansible** | [Guide](dataops-cicd/README.md) | [Staff Q&A](dataops-cicd/interview/04_staff_data_platform_architect.md) · [20 Scenarios](dataops-cicd/interview/05_devsecops_and_production_support_scenarios.md) | [Diagrams](dataops-cicd/docs/whiteboard_diagrams/README.md) | 15 modules: Azure Pipelines, Fortify, SonarQube, Secret Scanners, Ansible, IaC |
| ↳ Cloud & Lakehouse Security | [Guide](dataops-cicd/security/README.md) | [Principal/CISO Q&A](dataops-cicd/security/interview/04_principal_security_architect_and_ciso_defense.md) · [Flashcards](dataops-cicd/security/interview/05_flashcards_deck_50.md) | [Diagrams](dataops-cicd/security/docs/whiteboard_diagrams/README.md) | Zero Trust perimeter, OIDC/WIF, CMK envelope encryption, Trivy/Cosign/SBOM |
| **6. Python Full-Stack Data Eng** | [Guide](python-fullstack-engineering/README.md) | [Distinguished Q&A](python-fullstack-engineering/interview/05_distinguished_architect.md) · [Flashcards (210)](python-fullstack-engineering/interview/06_flashcards.md) · [105 Talking Points](python-fullstack-engineering/INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md) | [32 Diagrams](python-fullstack-engineering/docs/whiteboard_diagrams/README.md) | 10 levels (46 modules), 558 examples, 205 exercises/solutions, 20 projects, 20-module Flagship Banking Platform, 210-tool Tech Matrix, 527-entry Python Matrix, 32 Banking Controls |

---

## Where to go next

- [Study plans and interview preparation](docs/study-plans.md) — 7-day sprint, full curriculum order, role-tiered interview ladder
- [Diagram gallery](assets/whiteboards/README.md) — all architecture whiteboards, indexed by domain
- [Repository map and local validation](docs/repository-map.md) — directory tree, test commands, `tools/audit.py`
- [Inventory counts (generated)](docs/INVENTORY.md)
- [Architecture of this repo](docs/ARCHITECTURE.md) · [Refactor status](docs/REFACTOR_STATUS.md)

---

## Companion Ecosystem & Governance

| Repository | Role |
| :--- | :--- |
| [santoshjammi29/moderndataengineer](https://github.com/santoshjammi29/moderndataengineer) | Interactive web platform ([moderndataengineer.uk](https://moderndataengineer.uk)) |
| [santoshjammi29/data-engineering-handbook](https://github.com/santoshjammi29/data-engineering-handbook) | This unified learning & practice monorepo |
| [santoshjammi29/SantoshJammiProfile](https://github.com/santoshjammi29/SantoshJammiProfile) | Personal portfolio & technical profile |

* **Master Interview Bank:** [`INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md`](INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md)
* **Visual Diagrams Gallery:** [`assets/whiteboards/README.md`](assets/whiteboards/README.md)
* **CI Pipeline:** [`.github/workflows/ci.yml`](.github/workflows/ci.yml) · **Secret Scanning:** [`.github/workflows/security.yml`](.github/workflows/security.yml)
* **Governance:** [`CONTRIBUTING.md`](CONTRIBUTING.md) · [`SECURITY.md`](SECURITY.md) · [`LICENSE`](LICENSE)
