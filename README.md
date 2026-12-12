# Data Engineering Handbook

**DataEngineerWiki** · [21 long videos, 136 worked questions and 21 recaps](databricks/projects/video-study/README.md)

**Heavy Spark workloads** · [Create and size a cluster](databricks/projects/heavy-spark/README.md) · [Optimize and maintain production jobs](databricks/projects/heavy-spark/operations.md) · [Sizing calculator](databricks/projects/heavy-spark/size.py)

**Advanced Spark and Databricks** · [Investigate a 90% settlement overstatement](databricks/projects/settlement-lab/README.md) · [78 timestamped video exercises](databricks/projects/settlement-lab/sources.md)

> Unified open-source learning, system architecture, hands-on engineering, and technical interview preparation monorepo for Modern Data Engineering & Lakehouse Architecture — backing [moderndataengineer.uk](https://moderndataengineer.uk).

**Quick Jump:** [Start Here](#start-here--choose-your-goal) · [All 6 Tracks & 8 Sub-Tracks](#complete-tracks--sub-tracks-directory) · [Tech Interview Prep Hub](#tech-interview-preparation-hub) · [Visual Diagrams Gallery (67 + 32)](#visual-architecture-diagrams-quick-access) · [Structured Study Plans](#structured-study--interview-plans) · [Local Verification](#quickstart--local-validation--testing)

**Verified Inventory:** `6` core tracks · `8` integrated sub-tracks · `498` Python modules, examples & notebooks (`355` lakehouse/Spark + `143` Python full-stack modules housing `558` runnable examples, `205` exercises & `205` solutions) · `137` SQL exercises · `10` Spark experiment notebooks · `680+` Markdown guides, case studies & runbooks · `90` root cross-track Staff/Principal talking points (`105` additional in Track 6) · `67` canonical `1376×768` architecture whiteboards + `32` Python full-stack architecture diagrams.

---

## Start Here — Choose Your Goal

| What Are You Doing Today? | Direct Entry Point | What You Get |
| :--- | :--- | :--- |
| **Preparing for a Tech Interview** | **[90 Master Talking Points](INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md)** · **[Interview Prep Hub](data-system-design/interview-preparation/README.md)** · **[Python Full-Stack Interviews](python-fullstack-engineering/interview/README.md)** | Role-tiered Q&A (`Junior` → `Distinguished`), 1,000+ Qs & scenarios, 660+ active-recall flashcards |
| **Walking End-to-End Production Stories** | **[Production Chronicles](production-chronicles/README.md)** · **[FinScale Platform Spine](production-chronicles/00_platform_spine_and_architecture.md)** | 7 full-lifecycle FinScale stories (ADF, SSMS/T-SQL, Databricks, Azure DevOps YAML, Power BI, Fabric, Synapse): Config → Dev → Test → CI/CD → Security → Tuning → `SEV-1` |
| **Building Full-Stack Python & Banking Data Platforms** | **[Python Full-Stack Engineering](python-fullstack-engineering/README.md)** · **[Flagship Platform](python-fullstack-engineering/flagship-platform/README.md)** · **[20 Projects](python-fullstack-engineering/projects/README.md)** | 10-level curriculum (`46` modules, `558` examples), FastAPI + Streamlit + Polars + DuckDB + 32 banking controls |
| **Reviewing Architecture Diagrams** | **[67 Visual Whiteboards Gallery](assets/whiteboards/README.md)** | Instant access to all 67 high-resolution `1376×768` diagrams organized by domain |
| **Learning a Core Technology** | **[Databricks](databricks/README.md)** · **[PySpark](pyspark/README.md)** · **[SQL](sql/README.md)** · **[dbt](sql/dbt/README.md)** | 105-recipe curricula, Bad-vs-Good patterns, runnable notebooks & SQL exercises |
| **Designing Systems & Streaming** | **[System Design](data-system-design/README.md)** · **[Streaming & CDC](data-system-design/streaming/README.md)** | Delta/Iceberg/Hudi internals, Kafka KRaft, Flink RocksDB, Debezium CDC, WAP & backfills |
| **Practising Git and DevOps scripting** | [Coding lessons](dataops-cicd/banking-core-infrastructure/coding/README.md) · [Git incident playbook](dataops-cicd/banking-core-infrastructure/coding/03-incidents.md) | Local conflict and bisect drill, Bash, Python, PowerShell and JavaScript |
| **Operating a banking application** | [Core infrastructure lifecycle](dataops-cicd/banking-core-infrastructure/README.md) · [Zero-day response](dataops-cicd/banking-core-infrastructure/05-zero-day.md) | Follow a statement service from Azure setup through Nexus releases, recovery and retirement |
| **Mastering DevOps, DevSecOps & Security** | **[DataOps & CI/CD](dataops-cicd/README.md)** · **[Cloud Security](dataops-cicd/security/README.md)** | 15 modules (Azure DevOps, SonarQube, Fortify, Secret Scanners, Ansible, Terraform, WIF, Zero Trust) |
| **Triaging Production Incidents** | **[DataOps Runbooks](dataops-cicd/runbooks/README.md)** · **[Databricks Runbooks](databricks/runbooks/)** · **[Python Platform Runbooks (50)](python-fullstack-engineering/runbooks/README.md)** | Emergency decision trees, `SEV-1` recovery playbooks, Spark OOM, API/DB/Kafka & banking reconciliation drills |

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
| ↳ Interview Preparation | [Guide](data-system-design/interview-preparation/README.md) | [20 Pillars & 595+ Qs](data-system-design/interview-preparation/README.md) | [Whiteboards](data-system-design/interview-preparation/whiteboards/) | End-to-end system design playbooks, rubrics & architecture drills |
| **5. DataOps, CI/CD & Ansible** | [Guide](dataops-cicd/README.md) | [Staff Q&A](dataops-cicd/interview/04_staff_data_platform_architect.md) · [20 Scenarios](dataops-cicd/interview/05_devsecops_and_production_support_scenarios.md) | [Diagrams](dataops-cicd/docs/whiteboard_diagrams/README.md) | 15 modules: Azure Pipelines, Fortify, SonarQube, Secret Scanners, Ansible, IaC |
| ↳ Cloud & Lakehouse Security | [Guide](dataops-cicd/security/README.md) | [Principal/CISO Q&A](dataops-cicd/security/interview/04_principal_security_architect_and_ciso_defense.md) · [Flashcards](dataops-cicd/security/interview/05_flashcards_deck_50.md) | [Diagrams](dataops-cicd/security/docs/whiteboard_diagrams/README.md) | Zero Trust perimeter, OIDC/WIF, CMK envelope encryption, Trivy/Cosign/SBOM |
| **6. Python Full-Stack Data Eng** | [Guide](python-fullstack-engineering/README.md) | [Distinguished Q&A](python-fullstack-engineering/interview/05_distinguished_architect.md) · [Flashcards (210)](python-fullstack-engineering/interview/06_flashcards.md) · [105 Talking Points](python-fullstack-engineering/INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md) | [32 Diagrams](python-fullstack-engineering/docs/whiteboard_diagrams/README.md) | 10 levels (46 modules), 558 examples, 205 exercises/solutions, 20 projects, 20-module Flagship Banking Platform, 210-tool Tech Matrix, 527-entry Python Matrix, 32 Banking Controls |

---

## Tech Interview Preparation Hub

Use this structured progression to prepare for **Data Engineer**, **Senior/Staff Lakehouse Architect**, **Platform/DataOps Engineer**, or **Streaming Architect** interviews:

1. **Rapid Cross-Track Review (All 10 Domains in One Place):** Start with **[`INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md`](INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md)** — 90 Staff/Principal-level questions (`TP-DBX-01` → `TP-PY-010`) with concise architecture defense talking points (plus 105 dedicated Python Full-Stack talking points in [`python-fullstack-engineering/INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md`](python-fullstack-engineering/INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md)).
2. **Role-Tiered Deep Dives:** Every core track contains a 4-tier interview ladder (`01_junior` → `02_mid` → `03_senior` → `04_staff_principal`) plus a **50-question active-recall Flashcards Deck (`05_flashcards_deck_50.md`)**.
3. **System Design Whiteboarding:** Work through the 20 pillars and 10 playbooks in [`data-system-design/interview-preparation/README.md`](data-system-design/interview-preparation/README.md) alongside the [67 Visual Whiteboards Gallery](assets/whiteboards/README.md).
4. **DevSecOps & Production Incident Defense:** Practice the 20 real-world scenarios in [`dataops-cicd/interview/05_devsecops_and_production_support_scenarios.md`](dataops-cicd/interview/05_devsecops_and_production_support_scenarios.md) (Fortify/SonarQube/Secret Scanners, Ansible/Terraform, WIF recovery, SQL DACPAC rollback, `SEV-1` triage).

---

## Visual Architecture Diagrams Quick Access

All **67 deduplicated `1376×768` `.webp` architecture whiteboards** live in [`assets/whiteboards/`](assets/whiteboards) — browse the complete categorized index in **[`assets/whiteboards/README.md`](assets/whiteboards/README.md)** or jump directly to a category:

| Domain Category | Count | Highlight Diagrams (Direct Links) |
| :--- | :---: | :--- |
| **Databricks, Delta & Lakehouse** | 13 | [Medallion](assets/whiteboards/databricks_medallion_architecture.webp) · [Delta Mechanism](assets/whiteboards/delta_lake_mechanism.webp) · [DLT/Lakeflow](assets/whiteboards/databricks_dlt_pipeline.webp) · [Unity Catalog](assets/whiteboards/unity_catalog_architecture.webp) · [DABs CI/CD](assets/whiteboards/databricks_dabs_devops_pipeline.webp) · [FinOps](assets/whiteboards/lakehouse_finops_cost_optimization.webp) |
| **PySpark, Catalyst & Compute** | 15 | [Catalyst & Photon](assets/whiteboards/catalyst_photon_engine.webp) · [AQE](assets/whiteboards/spark_aqe_architecture_diagram.webp) · [Data Skew](assets/whiteboards/spark_data_skew_aqe_optimization.webp) · [Memory & Spill](assets/whiteboards/spark_memory_management_spill_diagram.webp) · [Join Decision Tree](assets/whiteboards/spark_join_decision_tree.webp) |
| **SQL, dbt & Data Modeling** | 7 | [dbt DAG](assets/whiteboards/dbt_analytics_engineering_dag.webp) · [SCD Types](assets/whiteboards/scd_types_lakehouse.webp) · [Kimball Star](assets/whiteboards/kimball_dimensional_star_schema.webp) · [Data Vault](assets/whiteboards/data_vault_enterprise_architecture.webp) · [SQL Query Engine](assets/whiteboards/sql_server_query_engine_optimization.webp) |
| **System Design & Open Tables** | 10 | [Delta vs Iceberg](assets/whiteboards/delta_lake_vs_iceberg_architecture.webp) · [Iceberg Internals](assets/whiteboards/apache_iceberg_open_table_format.webp) · [Data Mesh](assets/whiteboards/data_mesh_enterprise_architecture.webp) · [WAP Quarantine](assets/whiteboards/data_quality_wap_quarantine_architecture.webp) · [Backfill Lifecycle](assets/whiteboards/orchestration_backfill_lifecycle_architecture.webp) |
| **Streaming, Kafka, Flink & CDC** | 5 | [Flink Stateful Streaming](assets/whiteboards/flink_stateful_streaming_architecture.webp) · [Kafka Pipeline](assets/whiteboards/kafka_event_streaming_pipeline.webp) · [Debezium CDC](assets/whiteboards/cdc_debezium_lakehouse_pipeline.webp) · [DLQ Recovery](assets/whiteboards/streaming_dlq_recovery_flow_architecture.webp) |
| **DevOps, DevSecOps, Ansible & Security** | 7 | [DevSecOps Scanners](assets/whiteboards/enterprise_devsecops_scanner_pipeline.webp) · [4-Layer Secret Scanning](assets/whiteboards/secret_scanning_defense_in_depth.webp) · [Ansible & Terraform](assets/whiteboards/ansible_data_platform_automation_architecture.webp) · [Zero-Trust Security](assets/whiteboards/zero_trust_lakehouse_security_architecture.webp) · [Access & Masking](assets/whiteboards/lakehouse_access_masking_lifecycle_architecture.webp) |
| **Azure, Fabric, BI & GenAI/RAG** | 6 | [Fabric OneLake](assets/whiteboards/fabric_onelake_architecture.webp) · [Direct Lake VertiPaq](assets/whiteboards/powerbi_direct_lake_vertipaq.webp) · [ADF Hybrid](assets/whiteboards/adf_hybrid_architecture.webp) · [Agentic RAG](assets/whiteboards/governed_agentic_rag_pipeline_architecture.webp) · [BCDR Failover](assets/whiteboards/lakehouse_bcdr_failover_architecture.webp) |
| **Python Full-Stack & Banking Platform** | 4 WebP + 32 Mermaid | [32 Mermaid Architecture Diagrams](python-fullstack-engineering/docs/whiteboard_diagrams/diagrams_catalog.md) (Python Runtime, AsyncIO, FastAPI, SQLAlchemy, Outbox/Saga, Reconciliation, Zero Trust Banking, Governed AI, Flagship Platform) |

---

## Structured Study & Interview Plans

### Path A — 7-Day Intensive Tech Interview Sprint
- **Day 1 (SQL & Modeling):** Read `TP-SQL-01..08` + `TP-DBT-01..08` in [Master Talking Points](INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md) · Review [SQL Query Engine](assets/whiteboards/sql_server_query_engine_optimization.webp) & [SCD Types](assets/whiteboards/scd_types_lakehouse.webp).
- **Day 2 (PySpark & Tuning):** Read `TP-SPK-01..10` · Review [AQE](assets/whiteboards/spark_aqe_architecture_diagram.webp), [Memory & Spill](assets/whiteboards/spark_memory_management_spill_diagram.webp), and [Join Decision Tree](assets/whiteboards/spark_join_decision_tree.webp).
- **Day 3 (Databricks & Azure/Fabric):** Read `TP-DBX-01..10` + `TP-AZ-01..08` · Review [Unity Catalog](assets/whiteboards/unity_catalog_architecture.webp), [DLT](assets/whiteboards/databricks_dlt_pipeline.webp), and [Direct Lake](assets/whiteboards/powerbi_direct_lake_vertipaq.webp).
- **Day 4 (System Design & Open Formats):** Read `TP-DSD-01..10` · Review [Delta vs Iceberg](assets/whiteboards/delta_lake_vs_iceberg_architecture.webp), [WAP](assets/whiteboards/data_quality_wap_quarantine_architecture.webp), and [Backfill Lifecycle](assets/whiteboards/orchestration_backfill_lifecycle_architecture.webp).
- **Day 5 (Streaming & CDC):** Read `TP-STR-01..08` · Review [Flink Streaming](assets/whiteboards/flink_stateful_streaming_architecture.webp), [Debezium CDC](assets/whiteboards/cdc_debezium_lakehouse_pipeline.webp), and [DLQ Recovery](assets/whiteboards/streaming_dlq_recovery_flow_architecture.webp).
- **Day 6 (DevOps, DevSecOps, Ansible & Security):** Read `TP-OPS-01..10` + `TP-SEC-01..08` + [20 DevSecOps Scenarios](dataops-cicd/interview/05_devsecops_and_production_support_scenarios.md) · Review [DevSecOps Pipeline](assets/whiteboards/enterprise_devsecops_scanner_pipeline.webp), [Secret Scanning](assets/whiteboards/secret_scanning_defense_in_depth.webp), and [Ansible Automation](assets/whiteboards/ansible_data_platform_automation_architecture.webp).
- **Day 7 (Mock Whiteboarding & Flashcards):** Run 2 timed system design mocks from [`data-system-design/interview-preparation/`](data-system-design/interview-preparation/README.md) + rapid-fire flashcards from your target tracks.
- **Cross-Tool Lifecycle Synthesis:** Read [**Production Chronicles**](production-chronicles/README.md) (`00` Spine + `01`–`07` FinScale stories) to trace end-to-end operational seams and `SEV-1` incident recovery across ADF, SSMS/T-SQL, Databricks, Azure DevOps, Power BI, Fabric, and Synapse.

### Path B — Full Curriculum Mastery Order
1. **Python & Core Engineering Foundations:** [`python-fullstack-engineering/`](python-fullstack-engineering/README.md) (Levels 00–05) → [`sql/`](sql/README.md) → [`pyspark/`](pyspark/README.md) → [`pyspark/experiments/`](pyspark/experiments/README.md)
2. **Production Lakehouse & Cloud:** [`databricks/`](databricks/README.md) → [`databricks/azure-reference/`](databricks/azure-reference/README.md) → [`sql/dbt/`](sql/dbt/README.md) → [`python-fullstack-engineering/curriculum/06_data_engineering/`](python-fullstack-engineering/curriculum/06_data_engineering/README.md)
3. **Distributed Systems & Real-Time:** [`data-system-design/`](data-system-design/README.md) → [`data-system-design/streaming/`](data-system-design/streaming/README.md)
4. **Enterprise Delivery, Banking Controls & Interviews:** [`dataops-cicd/`](dataops-cicd/README.md) → [`dataops-cicd/security/`](dataops-cicd/security/README.md) → [`python-fullstack-engineering/flagship-platform/`](python-fullstack-engineering/flagship-platform/README.md) → [`databricks/projects/blueprints/`](databricks/projects/blueprints/README.md) → [`data-system-design/interview-preparation/`](data-system-design/interview-preparation/README.md)

---

<details>
<summary><strong>Repository Structure (Full Directory Tree)</strong></summary>

```text
data-engineering-handbook/
├── README.md                                     # Unified Navigation Hub, Study Plans & Diagram Quick Access
├── INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md  # Master Index of 80 Staff/Principal Talking Points (All 9 Tracks)
├── assets/whiteboards/                           # 67 canonical 1376x768 WebP diagrams + visual gallery README
├── databricks/                                   # Databricks Lakehouse, Delta 3.x, Unity Catalog, DABs, Lakeflow
│   ├── azure-reference/                          # Azure & Microsoft Fabric OneLake reference, Bicep IaC, cheat sheets
│   └── projects/
│       ├── blueprints/                           # 3 end-to-end Azure Databricks production reference architectures
│       └── banking-risk/                         # DNB/ECB/BCBS 239, IFRS 9 ECL & IRRBB ALM lakehouse simulations
├── pyspark/                                      # 105 PySpark use cases, Catalyst, AQE, Arrow UDFs, Spark 4.0
│   └── experiments/                              # Data skew, salting, query plans, caching, partitioning & bucketing labs
├── sql/                                          # 105 ANSI SQL exercises, execution plans, MVCC, DuckDB/PostgreSQL
│   └── dbt/                                      # dbt Mesh, incremental/microbatch patterns, contracts & tests
├── data-system-design/                           # Open table formats (Delta/Iceberg/Hudi), lakehouse internals
│   ├── streaming/                                # Kafka 3.9 KRaft, Apache Flink stateful streaming, Debezium CDC
│   └── interview-preparation/                    # 20 system-design pillars, 10 playbooks & 595+ interview questions
├── dataops-cicd/                                 # 15 modules: GitOps, DevSecOps (Fortify/SonarQube/Secrets), Ansible, IaC
│   └── security/                                 # Zero Trust cloud perimeter, OIDC/WIF, UC masking/RLS, cryptography
├── python-fullstack-engineering/                 # Track 6: 10 levels, 558 examples, 205 exercises/solutions, 20 projects, Flagship Platform
├── production-chronicles/                        # End-to-end FinScale production lifecycle stories (00 Spine + 01–07 stack chapters)
└── .github/                                      # Unified Monorepo CI, Python Full-Stack CI, monthly Gitleaks scan & validator
```

</details>

<a id="quickstart--local-validation--testing"></a>
<details>
<summary><strong>Quickstart — Local Validation & Testing</strong></summary>

Run static linting from the repository root:

```bash
ruff check --select E,F,W,B,UP --ignore E501 .
```

Run individual track test suites:

```bash
# Databricks (105 notebooks + DABs + 60 unit/content tests)
(cd databricks && make check)

# PySpark (handbook & link integrity tests)
(cd pyspark && pytest -q tests/)

# Stdlib / PyYAML track runners (SQL, dbt, System Design, Streaming, DataOps, Security, Blueprints, Experiments, Production Chronicles)
(cd sql && python3 scripts/run_tests.py)
(cd sql/dbt && python3 scripts/run_tests.py)
(cd data-system-design && python3 scripts/run_tests.py)
(cd data-system-design/streaming && python3 scripts/run_tests.py)
(cd dataops-cicd && python3 scripts/run_tests.py)
(cd dataops-cicd/security && python3 scripts/run_tests.py)
(cd databricks/azure-reference && python3 scripts/run_tests.py)
(cd databricks/projects/blueprints && python3 scripts/run_tests.py)
(cd databricks/projects/banking-risk && python3 scripts/run_tests.py)
(cd pyspark/experiments && python3 scripts/run_tests.py)
(cd python-fullstack-engineering && python3 scripts/run_tests.py)
(cd production-chronicles && python3 scripts/run_tests.py)

# Python Full-Stack Engineering full suite (uv + ruff + mypy --strict + pytest)
(cd python-fullstack-engineering && uv sync --extra dev && make lint && make typecheck && make test && make validate)
```

</details>

---

## Companion Ecosystem & Governance

| Repository | Role |
| :--- | :--- |
| [santoshjammi29/moderndataengineer](https://github.com/santoshjammi29/moderndataengineer) | Interactive web platform ([moderndataengineer.uk](https://moderndataengineer.uk)) |
| [santoshjammi29/data-engineering-handbook](https://github.com/santoshjammi29/data-engineering-handbook) | This unified learning & practice monorepo |
| [santoshjammi29/SantoshJammiProfile](https://github.com/santoshjammi29/SantoshJammiProfile) | Personal portfolio & technical profile |

* **Master Interview Bank:** [`INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md`](INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md) (80 Staff/Principal questions indexed across all 9 tracks)
* **Visual Diagrams Gallery:** [`assets/whiteboards/README.md`](assets/whiteboards/README.md) (All 67 canonical `1376×768` `.webp` diagrams)
* **CI Pipeline:** [`.github/workflows/ci.yml`](.github/workflows/ci.yml) · **Secret Scanning:** [`.github/workflows/security.yml`](.github/workflows/security.yml)
* **Governance:** [`CONTRIBUTING.md`](CONTRIBUTING.md) · [`SECURITY.md`](SECURITY.md) · [`LICENSE`](LICENSE)
