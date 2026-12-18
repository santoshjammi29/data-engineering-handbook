# Repository map and local validation

> Moved from the root README.

<details>
<summary><strong>Repository Structure (Full Directory Tree)</strong></summary>

```text
data-engineering-handbook/
├── README.md                                     # Unified Navigation Hub, Study Plans & Diagram Quick Access
├── INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md  # Master Index of 80 Staff/Principal Talking Points (All 9 Tracks)
├── assets/whiteboards/                           # 74 canonical 1376x768 WebP diagrams + visual gallery README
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
