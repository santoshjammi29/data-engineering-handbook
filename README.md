# Data Engineering Handbook

> Unified open-source learning, architecture, and hands-on practice monorepo for Modern Data Engineering & Lakehouse Architecture — backing [moderndataengineer.uk](https://moderndataengineer.uk).

**Verified Inventory:** 5 core tracks · 8 integrated sub-tracks · 355 Python modules & notebooks · 137 SQL exercises · 10 Spark experiment notebooks · 477+ Markdown guides, architectures & runbooks · 55 canonical architecture whiteboards.

---

## Core Tracks & Sub-Tracks

| Track / Sub-Track | Entry Point | Focus & Deliverables |
| :--- | :--- | :--- |
| **Databricks & Lakehouse** | [`databricks/README.md`](databricks/README.md) | 105 Databricks recipes, Delta Lake 3.x, Unity Catalog, Lakeflow Jobs/DLT, Photon, DABs, Mosaic AI, FinOps |
| ↳ Azure & Fabric Reference | [`databricks/azure-reference/README.md`](databricks/azure-reference/README.md) | ADLS Gen2, ADF, Synapse, Fabric OneLake, Direct Lake, Bicep IaC |
| ↳ Production Blueprints | [`databricks/projects/blueprints/README.md`](databricks/projects/blueprints/README.md) | Retail Lakehouse, Real-Time Payments Fraud/AML, Legacy Warehouse Cutover |
| ↳ Banking Risk & ALM | [`databricks/projects/banking-risk/README.md`](databricks/projects/banking-risk/README.md) | BCBS 239 lineage governance, IFRS 9 ECL staging, IRRBB Monte Carlo shocks |
| **PySpark & Spark Internals** | [`pyspark/README.md`](pyspark/README.md) | 105 production PySpark recipes, Catalyst/AQE tuning, Arrow UDFs, Structured Streaming, Spark 4.0 |
| ↳ Spark Experiments | [`pyspark/experiments/README.md`](pyspark/experiments/README.md) | Runnable `.ipynb` benchmarks for skew salting, broadcast joins, query plans, caching & bucketing |
| **SQL & Analytics Engineering** | [`sql/README.md`](sql/README.md) | 105 ANSI SQL exercises (windows, CTEs, locks, MVCC, MPP skew, production incidents) |
| ↳ dbt Handbook | [`sql/dbt/README.md`](sql/dbt/README.md) | dbt Mesh, microbatch incremental models, model contracts, data quality tests |
| **Data System Design** | [`data-system-design/README.md`](data-system-design/README.md) | Delta vs. Iceberg vs. Hudi, catalog federation, Liquid Clustering, Lakehouse ACID concurrency |
| ↳ Streaming & CDC | [`data-system-design/streaming/README.md`](data-system-design/streaming/README.md) | Kafka KRaft, Flink RocksDB checkpointing, Debezium CDC, DLQ & exactly-once patterns |
| ↳ Interview Preparation | [`data-system-design/interview-preparation/README.md`](data-system-design/interview-preparation/README.md) | 20 Staff/Principal pillars, 10 playbooks, 595+ architecture & scenario questions |
| **DataOps, CI/CD & Security** | [`dataops-cicd/README.md`](dataops-cicd/README.md) | 14 DataOps modules, multi-environment promotion, WAP circuit breakers, Azure DevOps & GitHub Actions |
| ↳ Cloud & Lakehouse Security | [`dataops-cicd/security/README.md`](dataops-cicd/security/README.md) | Zero Trust perimeter, OIDC federation, envelope encryption/KMS, Trivy/Cosign/SBOM, UC RLS/masking |

---

## Recommended Learning Paths

1. **Core Engineering Foundations:** [`sql/`](sql/README.md) → [`pyspark/`](pyspark/README.md) → [`pyspark/experiments/`](pyspark/experiments/README.md)
2. **Production Lakehouse & Cloud:** [`databricks/`](databricks/README.md) → [`databricks/azure-reference/`](databricks/azure-reference/README.md) → [`sql/dbt/`](sql/dbt/README.md)
3. **Distributed Systems & Real-Time:** [`data-system-design/`](data-system-design/README.md) → [`data-system-design/streaming/`](data-system-design/streaming/README.md)
4. **Enterprise Delivery, Security & Interviews:** [`dataops-cicd/`](dataops-cicd/README.md) → [`dataops-cicd/security/`](dataops-cicd/security/README.md) → [`databricks/projects/blueprints/`](databricks/projects/blueprints/README.md) → [`data-system-design/interview-preparation/`](data-system-design/interview-preparation/README.md)

## Visual Architecture Whiteboards

All 55 deduplicated high-resolution `.webp` diagrams live in [`assets/whiteboards/`](assets/whiteboards) and are referenced via relative paths from each track's whiteboard catalog (for example [`databricks/docs/whiteboards/index.md`](databricks/docs/whiteboards/index.md) and [`dataops-cicd/docs/whiteboard_diagrams/README.md`](dataops-cicd/docs/whiteboard_diagrams/README.md)).

---

<details>
<summary><strong>Repository Structure (Full Directory Tree)</strong></summary>

```text
data-engineering-handbook/
├── databricks/                      # Databricks Lakehouse, Delta 3.x, Unity Catalog, DABs, Lakeflow
│   ├── azure-reference/             # Azure & Microsoft Fabric OneLake reference, Bicep IaC, cheat sheets
│   └── projects/
│       ├── blueprints/              # 3 end-to-end Azure Databricks production reference architectures
│       └── banking-risk/            # DNB/ECB/BCBS 239, IFRS 9 ECL & IRRBB ALM lakehouse simulations
├── pyspark/                         # 105 PySpark use cases, Catalyst, AQE, Arrow UDFs, Spark 4.0
│   └── experiments/                 # Data skew, salting, query plans, caching, partitioning & bucketing labs
├── sql/                             # 105 ANSI SQL exercises, execution plans, MVCC, DuckDB/PostgreSQL
│   └── dbt/                         # dbt Mesh, incremental/microbatch patterns, contracts & tests
├── data-system-design/              # Open table formats (Delta/Iceberg/Hudi), lakehouse internals
│   ├── streaming/                   # Kafka 3.9 KRaft, Apache Flink stateful streaming, Debezium CDC
│   └── interview-preparation/       # 20 system-design pillars, 10 playbooks & 595+ interview questions
├── dataops-cicd/                    # GitOps, Terraform/Bicep IaC, Write-Audit-Publish, Slim CI
│   └── security/                    # Zero Trust cloud perimeter, DevSecOps, UC masking/RLS, cryptography
├── assets/whiteboards/              # 55 deduplicated canonical WebP architecture whiteboards
└── .github/                         # Unified Monorepo CI, monthly Gitleaks security scan & validator
```

</details>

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

# Stdlib / PyYAML track runners (SQL, dbt, System Design, Streaming, DataOps, Security, Blueprints, Experiments)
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
* **CI Pipeline:** [`.github/workflows/ci.yml`](.github/workflows/ci.yml) · **Secret Scanning:** [`.github/workflows/security.yml`](.github/workflows/security.yml)
* **Governance:** [`CONTRIBUTING.md`](CONTRIBUTING.md) · [`SECURITY.md`](SECURITY.md) · [`LICENSE`](LICENSE)
