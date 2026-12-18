# Topics Directory — Python Full-Stack Data Engineering Handbook

> **Visible-by-Default Navigation Hub** linking directly to every curriculum level, coding recipe domain, exercise & solution tier, progressive project, flagship platform component, matrix, runbook, architecture case study, ADR, diagram, interview bank, and reusable repository skill.

**Track Home:** [`README.md`](README.md) · **Roadmap:** [`ROADMAP.md`](ROADMAP.md) · **Learning Paths:** [`LEARNING_PATHS.md`](LEARNING_PATHS.md) · **Standards:** [`BANKING_ENGINEERING_STANDARDS.md`](BANKING_ENGINEERING_STANDARDS.md) · [`PRODUCTION_BEST_PRACTICES.md`](PRODUCTION_BEST_PRACTICES.md) · **Status:** [`IMPLEMENTATION_STATUS.md`](IMPLEMENTATION_STATUS.md)

---

## 1. 10-Level Structured Curriculum ([`curriculum/README.md`](curriculum/README.md))

| Level | Entry Point | Core Focus | Target Role |
| :---: | :--- | :--- | :--- |
| **00** | [`curriculum/00_absolute_beginner/README.md`](curriculum/00_absolute_beginner/README.md) | Interpreter, REPL, variables, types, control flow, debugging, Git | Absolute Beginner |
| **01** | [`curriculum/01_python_foundations/README.md`](curriculum/01_python_foundations/README.md) | Collections, functions, exceptions, CSV/JSON/XML, `pathlib`, `Decimal`, `datetime`, regex | Junior Developer |
| **02** | [`curriculum/02_intermediate_python/README.md`](curriculum/02_intermediate_python/README.md) | OOP, dataclasses, protocols, generics, `uv`, `pyproject.toml`, `pytest`, logging, SQL & HTTP | Mid-Level Developer |
| **03** | [`curriculum/03_advanced_python/README.md`](curriculum/03_advanced_python/README.md) | Generators, decorators, descriptors, metaclasses, CPython/GIL, `asyncio`, profiling, Clean Arch | Senior Python Engineer |
| **04** | [`curriculum/04_frontend_engineering/README.md`](curriculum/04_frontend_engineering/README.md) | HTTP/DOM, Streamlit, Dash, Reflex, NiceGUI, Plotly, HTMX, state, RBAC, WCAG a11y | Full-Stack Python Engineer |
| **05** | [`curriculum/05_backend_engineering/README.md`](curriculum/05_backend_engineering/README.md) | FastAPI, Pydantic v2, ASGI, OAuth2/OIDC/JWT, SQLAlchemy 2, Alembic, ACID, Redis, Celery, idempotency | Backend / API Engineer |
| **06** | [`curriculum/06_data_engineering/README.md`](curriculum/06_data_engineering/README.md) | Pandas, Polars, Arrow, DuckDB, PySpark integration, CDC, contracts, Medallion, SCD1/2, bitemporal | Data Engineer |
| **07** | [`curriculum/07_cloud_platform_engineering/README.md`](curriculum/07_cloud_platform_engineering/README.md) | Azure SDK, Key Vault, ADLS Gen2, Databricks SDK/DABs/Apps, Kafka, Airflow/Dagster, Docker, K8s, Terraform, Pulumi | Cloud / Platform Engineer |
| **08** | [`curriculum/08_production_engineering/README.md`](curriculum/08_production_engineering/README.md) | Zero Trust, Entra ID/WIF, OWASP ASVS/API, STRIDE, SAST/SCA/SBOM, Maker-Checker, BCBS 239/DORA/GDPR/PCI, OTel, SRE/DR | Production / Banking Engineer |
| **09** | [`curriculum/09_staff_principal_architecture/README.md`](curriculum/09_staff_principal_architecture/README.md) | Modular monolith vs microservices, DDD, Outbox/Saga/CQRS, CAP/PACELC, Data Mesh, multi-region DR, governed AI/RAG | Staff / Principal / Distinguished Architect |

---

## 2. 14 Coding Recipe Domains ([`recipes/README.md`](recipes/README.md))

| # | Domain | Entry Point |
| :-: | :--- | :--- |
| 01 | Core Python & Financial Precision | [`recipes/core_python/README.md`](recipes/core_python/README.md) |
| 02 | Frontend Engineering (Streamlit / Dash / Plotly) | [`recipes/frontend/README.md`](recipes/frontend/README.md) |
| 03 | Backend Engineering (FastAPI / Pydantic / HTTPX) | [`recipes/backend/README.md`](recipes/backend/README.md) |
| 04 | Databases & ACID Transactions (SQLAlchemy / Alembic / Redis) | [`recipes/databases/README.md`](recipes/databases/README.md) |
| 05 | Ingestion (CSV / JSON / Parquet / APIs / CDC) | [`recipes/ingestion/README.md`](recipes/ingestion/README.md) |
| 06 | Transformations (Polars / DuckDB / PyArrow / PySpark) | [`recipes/transformations/README.md`](recipes/transformations/README.md) |
| 07 | Data Quality & Contracts (WAP / Quarantine / Reconciliation) | [`recipes/data_quality/README.md`](recipes/data_quality/README.md) |
| 08 | Streaming (Kafka / Event Hubs / Watermarks / DLQ) | [`recipes/streaming/README.md`](recipes/streaming/README.md) |
| 09 | Orchestration (Airflow / Dagster / Lakeflow / Backfills) | [`recipes/orchestration/README.md`](recipes/orchestration/README.md) |
| 10 | Banking Controls (Double-Entry / FX / Maker-Checker / BCBS 239) | [`recipes/banking/README.md`](recipes/banking/README.md) |
| 11 | Security (OIDC / RBAC / PII Scrubbing / Envelope Crypto) | [`recipes/security/README.md`](recipes/security/README.md) |
| 12 | DevSecOps (CI/CD / SBOM / Cosign / IaC Gates) | [`recipes/devsecops/README.md`](recipes/devsecops/README.md) |
| 13 | Observability (OpenTelemetry / Structlog / SLO Burn Rates) | [`recipes/observability/README.md`](recipes/observability/README.md) |
| 14 | Governed AI Engineering (PII Gateway / RAG Citations / HITL) | [`recipes/ai_engineering/README.md`](recipes/ai_engineering/README.md) |

---

## 3. Tiered Exercises & Verified Solutions

| Tier | Exercises ([`exercises/README.md`](exercises/README.md)) | Verified Solutions ([`solutions/README.md`](solutions/README.md)) |
| :--- | :--- | :--- |
| **Beginner** | [`exercises/beginner/README.md`](exercises/beginner/README.md) | [`solutions/beginner/README.md`](solutions/beginner/README.md) |
| **Intermediate** | [`exercises/intermediate/README.md`](exercises/intermediate/README.md) | [`solutions/intermediate/README.md`](solutions/intermediate/README.md) |
| **Advanced** | [`exercises/advanced/README.md`](exercises/advanced/README.md) | [`solutions/advanced/README.md`](solutions/advanced/README.md) |
| **Senior** | [`exercises/senior/README.md`](exercises/senior/README.md) | [`solutions/senior/README.md`](solutions/senior/README.md) |
| **Architect** | [`exercises/architect/README.md`](exercises/architect/README.md) | [`solutions/architect/README.md`](solutions/architect/README.md) |

---

## 4. 20 Progressive Projects ([`projects/README.md`](projects/README.md))

| # | Project | Entry Point |
| :-: | :--- | :--- |
| 01 | Transaction Calculator (`Decimal` & Rounding) | [`projects/01_transaction_calculator/README.md`](projects/01_transaction_calculator/README.md) |
| 02 | File Processing Engine (Streaming CSV/JSON/Parquet) | [`projects/02_file_processing_engine/README.md`](projects/02_file_processing_engine/README.md) |
| 03 | API Ingestion Framework (Async HTTPX & Retries) | [`projects/03_api_ingestion_framework/README.md`](projects/03_api_ingestion_framework/README.md) |
| 04 | Customer Management CLI (Typer & Clean Architecture) | [`projects/04_customer_management_cli/README.md`](projects/04_customer_management_cli/README.md) |
| 05 | Data Profiling Application (Polars & DuckDB) | [`projects/05_data_profiling_application/README.md`](projects/05_data_profiling_application/README.md) |
| 06 | Interactive Financial Dashboard (Streamlit & Plotly) | [`projects/06_interactive_financial_dashboard/README.md`](projects/06_interactive_financial_dashboard/README.md) |
| 07 | Banking Customer API (FastAPI & Pydantic v2) | [`projects/07_banking_customer_api/README.md`](projects/07_banking_customer_api/README.md) |
| 08 | Account & Transaction Services (SQLAlchemy 2 & Double-Entry) | [`projects/08_account_transaction_services/README.md`](projects/08_account_transaction_services/README.md) |
| 09 | Secure Administration Portal (RBAC & Maker-Checker) | [`projects/09_secure_administration_portal/README.md`](projects/09_secure_administration_portal/README.md) |
| 10 | Financial Reconciliation Engine (GL-to-Subledger) | [`projects/10_financial_reconciliation_engine/README.md`](projects/10_financial_reconciliation_engine/README.md) |
| 11 | Metadata-Driven ETL Framework | [`projects/11_metadata_driven_etl_framework/README.md`](projects/11_metadata_driven_etl_framework/README.md) |
| 12 | Data Quality Control Centre (WAP & Quarantine) | [`projects/12_data_quality_control_centre/README.md`](projects/12_data_quality_control_centre/README.md) |
| 13 | Banking Lakehouse (Medallion & Bitemporal SCD2) | [`projects/13_banking_lakehouse/README.md`](projects/13_banking_lakehouse/README.md) |
| 14 | Real-Time Transaction Analytics (Kafka & Fraud Scoring) | [`projects/14_realtime_transaction_analytics/README.md`](projects/14_realtime_transaction_analytics/README.md) |
| 15 | Databricks Management Portal (SDK & DABs) | [`projects/15_databricks_management_portal/README.md`](projects/15_databricks_management_portal/README.md) |
| 16 | Data Lineage & Metadata Portal | [`projects/16_data_lineage_metadata_portal/README.md`](projects/16_data_lineage_metadata_portal/README.md) |
| 17 | DataOps Release Management (DevSecOps & Contracts) | [`projects/17_dataops_release_management/README.md`](projects/17_dataops_release_management/README.md) |
| 18 | Observability & Recovery Platform (OTel & Runbooks) | [`projects/18_observability_recovery_platform/README.md`](projects/18_observability_recovery_platform/README.md) |
| 19 | Governed AI Engineering Assistant (PII Gateway & HITL) | [`projects/19_governed_ai_engineering_assistant/README.md`](projects/19_governed_ai_engineering_assistant/README.md) |
| 20 | Unified Banking Data Platform (Full Capstone) | [`projects/20_unified_banking_data_platform/README.md`](projects/20_unified_banking_data_platform/README.md) |

---

## 5. Flagship Platform, Matrices, Patterns & Benchmarks

| Hub | Entry Point | Description |
| :--- | :--- | :--- |
| **Flagship Platform** | [`flagship-platform/README.md`](flagship-platform/README.md) | Unified Modular Monolith Banking Data Engineering & Intelligence Platform (FastAPI + Streamlit + SQLAlchemy + DuckDB + Polars) |
| **Technology Matrix** | [`TECHNOLOGY_MATRIX.md`](TECHNOLOGY_MATRIX.md) | Generated single-source-of-truth matrix of Python, Data, Cloud, Security & AI technologies |
| **Python Keyword & API Matrix** | [`PYTHON_KEYWORD_MATRIX.md`](PYTHON_KEYWORD_MATRIX.md) | Generated reference matrix of Python 3.11+ keywords, stdlib modules, and banking idioms |
| **Design Patterns** | [`design-patterns/README.md`](design-patterns/README.md) | 30+ runnable Pythonic, Data Engineering, Distributed Systems, and Banking Control patterns |
| **Performance Experiments** | [`experiments/README.md`](experiments/README.md) | Reproducible benchmarks with real measured timings and memory profiles |
| **Interactive Notebooks** | [`notebooks/README.md`](notebooks/README.md) | Clean, output-cleared hands-on Jupyter learning notebooks |
| **Synthetic Banking Datasets** | [`datasets/README.md`](datasets/README.md) | Deterministic seeded generator for 17 banking entities, schemas, and data dictionaries |
| **Governance & Banking Controls** | [`governance/README.md`](governance/README.md) | Control matrix, STRIDE threat models, data classification, risk register, compliance mapping |
| **Infrastructure as Code** | [`infrastructure/README.md`](infrastructure/README.md) | Docker, Kubernetes, Terraform, Pulumi, Azure Landing Zone, and Databricks DABs |
| **DevSecOps Pipelines** | [`devsecops/README.md`](devsecops/README.md) | GitHub Actions, Azure Pipelines, security scanners, deployment patterns, change management |

---

## 6. Architecture Docs, Case Studies, ADRs & 32 Diagrams ([`docs/README.md`](docs/README.md))

| Section | Entry Point | Highlights |
| :--- | :--- | :--- |
| **26 Architecture Case Studies** | [`docs/architecture/README.md`](docs/architecture/README.md) · [`docs/architecture/case_studies.md`](docs/architecture/case_studies.md) | Modular monolith, `Decimal` ledger, Outbox/Saga, DuckDB sandbox, Polars vs PySpark, BCBS 239, DORA DR, Governed AI |
| **5 Architecture Decision Records** | [`docs/adr/README.md`](docs/adr/README.md) | [ADR-001](docs/adr/ADR-001-frontend-framework-selection.md) · [ADR-002](docs/adr/ADR-002-modular-monolith-first.md) · [ADR-003](docs/adr/ADR-003-decimal-financial-ledger.md) · [ADR-004](docs/adr/ADR-004-readonly-duckdb-analytics-sandbox.md) · [ADR-005](docs/adr/ADR-005-governed-ai-hitl-architecture.md) |
| **32 Architecture Diagrams** | [`docs/whiteboard_diagrams/README.md`](docs/whiteboard_diagrams/README.md) · [`docs/whiteboard_diagrams/diagrams_catalog.md`](docs/whiteboard_diagrams/diagrams_catalog.md) | 32 Mermaid-safe system diagrams paired with canonical `.webp` whiteboards in [`../assets/whiteboards/README.md`](../assets/whiteboards/README.md) |
| **Quick Cheat Sheets** | [`docs/cheat_sheets/README.md`](docs/cheat_sheets/README.md) | Python 3.11+, FastAPI, Polars/DuckDB, SQLAlchemy 2, and Banking Controls |
| **Bad vs. Good vs. Best Comparisons** | [`docs/comparisons/README.md`](docs/comparisons/README.md) | 20 Bad/Good/Best patterns, Python frontend matrix, and Pandas vs Polars vs DuckDB vs PySpark |
| **Troubleshooting Matrix** | [`docs/troubleshooting/README.md`](docs/troubleshooting/README.md) | Fast symptom-to-runbook decision matrix |

---

## 7. 50 Production Runbooks ([`runbooks/README.md`](runbooks/README.md))

| Volume | Range | Entry Point |
| :--- | :---: | :--- |
| Python Runtime, Asyncio, FastAPI & Frontend | `RB-01` – `RB-10` | [`runbooks/01_python_runtime_and_api.md`](runbooks/01_python_runtime_and_api.md) |
| Database, Caching, Ledger & Financial Integrity | `RB-11` – `RB-20` | [`runbooks/02_database_ledger_and_financial.md`](runbooks/02_database_ledger_and_financial.md) |
| Data Pipelines, Kafka, Spark, Databricks & ADF | `RB-21` – `RB-30` | [`runbooks/03_data_pipelines_and_streaming.md`](runbooks/03_data_pipelines_and_streaming.md) |
| Security, IAM, Secrets, Networking & CI/CD | `RB-31` – `RB-40` | [`runbooks/04_security_iam_and_cicd.md`](runbooks/04_security_iam_and_cicd.md) |
| Banking Security, Multi-Region DR, FinOps & Governed AI | `RB-41` – `RB-50` | [`runbooks/05_banking_dr_and_governed_ai.md`](runbooks/05_banking_dr_and_governed_ai.md) |

---

## 8. Interview Preparation Bank (425 Qs, 210 Flashcards & 105 Talking Points)

| Resource | Range | Entry Point |
| :--- | :---: | :--- |
| **Interview Hub** | Overview | [`interview/README.md`](interview/README.md) |
| **Junior Engineer** | `Q001` – `Q060` | [`interview/01_junior.md`](interview/01_junior.md) |
| **Mid-Level Engineer** | `Q061` – `Q120` | [`interview/02_mid_level.md`](interview/02_mid_level.md) |
| **Senior Engineer** | `Q121` – `Q190` | [`interview/03_senior.md`](interview/03_senior.md) |
| **Staff / Principal Architect** | `Q191` – `Q260` | [`interview/04_staff_principal.md`](interview/04_staff_principal.md) |
| **Distinguished Architect** | `Q261` – `Q320` | [`interview/05_distinguished_architect.md`](interview/05_distinguished_architect.md) |
| **Active-Recall Flashcards** | `FC-001` – `FC-210` | [`interview/06_flashcards.md`](interview/06_flashcards.md) |
| **Coding & Code-Review Drills** | `Q321` – `Q375` | [`interview/07_coding_interviews.md`](interview/07_coding_interviews.md) |
| **Production Incident Scenarios** | `Q376` – `Q425` | [`interview/08_production_scenarios.md`](interview/08_production_scenarios.md) |
| **105 Architecture Talking Points** | `TP-PY-001` – `TP-PY-105` | [`INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md`](INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md) |

---

## 9. 11 Reusable Repository Skills ([`skills/README.md`](../agent-skills/python-fullstack/README.md))

- [`python-curriculum-author`](../agent-skills/python-fullstack/python-curriculum-author/SKILL.md)
- [`python-recipe-generator`](../agent-skills/python-fullstack/python-recipe-generator/SKILL.md)
- [`python-code-reviewer`](../agent-skills/python-fullstack/python-code-reviewer/SKILL.md)
- [`python-fullstack-architect`](../agent-skills/python-fullstack/python-fullstack-architect/SKILL.md)
- [`python-banking-engineer`](../agent-skills/python-fullstack/python-banking-engineer/SKILL.md)
- [`python-performance-optimizer`](../agent-skills/python-fullstack/python-performance-optimizer/SKILL.md)
- [`python-security-reviewer`](../agent-skills/python-fullstack/python-security-reviewer/SKILL.md)
- [`python-interview-generator`](../agent-skills/python-fullstack/python-interview-generator/SKILL.md)
- [`python-architecture-diagram-designer`](../agent-skills/python-fullstack/python-architecture-diagram-designer/SKILL.md)
- [`python-production-readiness-reviewer`](../agent-skills/python-fullstack/python-production-readiness-reviewer/SKILL.md)
- [`python-handbook-maintainer`](../agent-skills/python-fullstack/python-handbook-maintainer/SKILL.md)
