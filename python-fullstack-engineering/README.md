# Python Full-Stack Data Engineering Handbook

**Related whiteboards** · [Banking Data Engineering & Intelligence Platform](../assets/whiteboards/python_fullstack_flagship_architecture.webp)

> **Beginner to Distinguished Architect** — A coding-first, Python-first full-stack data engineering learning ecosystem, 20-project progression, and unified **Banking Data Engineering & Intelligence Platform** integrated as the sixth core track of [`santoshjammi29/data-engineering-handbook`](../README.md).

**Quick Jump:** [Learning Paths](LEARNING_PATHS.md) · [Topics Directory (Expanded)](TOPICS_DIRECTORY.md) · [Technology Matrix](TECHNOLOGY_MATRIX.md) · [Python Keyword & API Matrix](PYTHON_KEYWORD_MATRIX.md) · [20 Progressive Projects](projects/README.md) · [Flagship Platform](flagship-platform/README.md) · [Interview & Talking Points](INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md) · [Production Runbooks](runbooks/README.md) · [Implementation Status](IMPLEMENTATION_STATUS.md)

---

## Track Architecture & Learning Progression

```mermaid
flowchart TB
    L0["L0–L1<br/>Python foundations"] --> L2["L2–L3<br/>Python design and internals"]
    L2 --> L4["L4–L5<br/>Frontend and API development"]
    L4 --> L6["L6–L7<br/>Data engineering"]
    L6 --> L8["L8–L9<br/>Reliability and architecture"]
    L8 --> FP["Unified Flagship<br/>Banking Data Platform"]
```

---

## Topics Directory (Visible by Default)

### 10-Level Structured Curriculum

| Level | Directory | Core Focus | Target Role |
| :---: | :--- | :--- | :--- |
| **00** | [`curriculum/00_absolute_beginner/`](curriculum/00_absolute_beginner/README.md) | Interpreter, REPL, variables, types, control flow, debugging, Git | Absolute Beginner |
| **01** | [`curriculum/01_python_foundations/`](curriculum/01_python_foundations/README.md) | Collections, functions, exceptions, CSV/JSON/XML, `pathlib`, `Decimal`, `datetime`, regex | Junior Developer |
| **02** | [`curriculum/02_intermediate_python/`](curriculum/02_intermediate_python/README.md) | OOP, dataclasses, protocols, generics, `uv`, `pyproject.toml`, `pytest`, logging, SQL & HTTP | Mid-Level Developer |
| **03** | [`curriculum/03_advanced_python/`](curriculum/03_advanced_python/README.md) | Generators, decorators, descriptors, metaclasses, CPython/GIL, `asyncio`, profiling, Clean Arch | Senior Python Engineer |
| **04** | [`curriculum/04_frontend_engineering/`](curriculum/04_frontend_engineering/README.md) | HTTP/DOM, Streamlit, Dash, Reflex, NiceGUI, Plotly, HTMX, Pyodide, state, RBAC, a11y | Full-Stack Python Engineer |
| **05** | [`curriculum/05_backend_engineering/`](curriculum/05_backend_engineering/README.md) | FastAPI, Pydantic v2, ASGI, OAuth2/OIDC/JWT, SQLAlchemy 2, Alembic, ACID, Redis, Celery, idempotency | Backend / API Engineer |
| **06** | [`curriculum/06_data_engineering/`](curriculum/06_data_engineering/README.md) | Pandas, Polars, Arrow, DuckDB, PySpark integration, CDC, contracts, Medallion, SCD1/2, bitemporal | Data Engineer |
| **07** | [`curriculum/07_cloud_platform_engineering/`](curriculum/07_cloud_platform_engineering/README.md) | Azure SDK, Key Vault, ADLS Gen2, Databricks SDK/DABs/Apps, Kafka, Airflow/Dagster, Docker, K8s, Terraform, Pulumi | Cloud / Platform Engineer |
| **08** | [`curriculum/08_production_engineering/`](curriculum/08_production_engineering/README.md) | Zero Trust, Entra ID/WIF, OWASP ASVS/API, STRIDE, SAST/SCA/SBOM, Maker-Checker, BCBS 239/DORA/GDPR/PCI, OTel, SRE/DR | Production / Banking Engineer |
| **09** | [`curriculum/09_staff_principal_architecture/`](curriculum/09_staff_principal_architecture/README.md) | Modular monolith vs microservices, DDD, Outbox/Saga/CQRS, CAP/PACELC, Data Mesh, multi-region DR, governed AI/RAG | Staff / Principal / Distinguished Architect |

### Core Reference & Practice Hubs

| Section | Entry Point | Description |
| :--- | :--- | :--- |
| **Coding Recipes (14 Domains)** | [`recipes/README.md`](recipes/README.md) | Runnable, tested recipes with Bad vs. Good vs. Best comparisons |
| **Exercises & Solutions** | [`exercises/README.md`](exercises/README.md) · [`solutions/README.md`](solutions/README.md) | Tiered hands-on drills strictly separated from verified solutions |
| **20 Progressive Projects** | [`projects/README.md`](projects/README.md) | From Transaction Calculator (`01`) to Unified Banking Data Platform (`20`) |
| **Flagship Platform** | [`flagship-platform/README.md`](flagship-platform/README.md) | Modular monolith with 20 operational modules (FastAPI + Streamlit + SQLAlchemy + DuckDB + Polars) |
| **Design Patterns** | [`design-patterns/README.md`](design-patterns/README.md) | 30+ runnable Pythonic, Data Engineering, Distributed Systems, and Banking Control patterns |
| **Performance Experiments** | [`experiments/README.md`](experiments/README.md) | 25+ reproducible benchmarks with real measured timings and memory profiles |
| **Synthetic Banking Datasets** | [`datasets/README.md`](datasets/README.md) | Seeded generator for 17 banking entities with intentional edge cases, reversals, and mismatches |
| **Governance & Banking Controls** | [`governance/README.md`](governance/README.md) | 30+ implemented controls, STRIDE threat models, data classification, risk register, compliance mapping |
| **Infrastructure & DevSecOps** | [`infrastructure/README.md`](infrastructure/README.md) · [`devsecops/README.md`](devsecops/README.md) | Docker, Terraform, Pulumi, Kubernetes, Azure, Databricks DABs, Azure Pipelines, GitHub Actions |
| **Architecture Docs & Diagrams** | [`docs/README.md`](docs/README.md) · [`docs/whiteboard_diagrams/README.md`](docs/whiteboard_diagrams/README.md) | 25+ architecture case studies, ADRs, cheat sheets, comparisons, and 32 architecture diagrams |
| **Production AI, Agentic RAG & MLOps** | [`docs/ai_rag_mlops/README.md`](docs/ai_rag_mlops/README.md) | LangGraph stateful HITL, Vectorless vs Hybrid RRF, Vector DB cost math, LLM Gateways, MLflow + DVC + PSI drift |
| **Interview Preparation** | [`interview/README.md`](interview/README.md) · [`INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md`](INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md) | Role-tiered Q&A (Junior → Distinguished), 200+ flashcards, coding & production scenarios, 100+ talking points |
| **Production Runbooks** | [`runbooks/README.md`](runbooks/README.md) | 50+ incident triage and recovery runbooks |
| **Reusable Agent Skills** | [`skills/README.md`](../agent-skills/python-fullstack/README.md) · [`AGENTS.md`](AGENTS.md) | 11 specialized skills for maintaining, reviewing, and extending the handbook |

---

## Cross-Track Reuse (Zero Unnecessary Duplication)

This track integrates directly with the five existing tracks of `data-engineering-handbook`:
- **SQL & dbt internals**: [`../sql/README.md`](../sql/README.md) · [`../sql/dbt/README.md`](../sql/dbt/README.md)
- **PySpark & Spark tuning experiments**: [`../pyspark/README.md`](../pyspark/README.md) · [`../pyspark/experiments/README.md`](../pyspark/experiments/README.md)
- **Databricks, Azure Reference & Banking Risk (BCBS 239 / IFRS 9)**: [`../databricks/README.md`](../databricks/README.md) · [`../databricks/azure-reference/README.md`](../databricks/azure-reference/README.md) · [`../databricks/projects/banking-risk/README.md`](../databricks/projects/banking-risk/README.md)
- **Distributed System Design & Streaming (Kafka / Flink / CDC)**: [`../data-system-design/README.md`](../data-system-design/README.md) · [`../data-system-design/streaming/README.md`](../data-system-design/streaming/README.md)
- **DataOps, CI/CD & Zero-Trust Cloud Security**: [`../dataops-cicd/README.md`](../dataops-cicd/README.md) · [`../dataops-cicd/security/README.md`](../dataops-cicd/security/README.md)
- **Centralized Visual Whiteboards**: [`../assets/whiteboards/README.md`](../assets/whiteboards/README.md)

---

<details>
<summary><strong>Quickstart — Setup, Testing & Running the Flagship Platform</strong></summary>

```bash
cd python-fullstack-engineering

# 1. Install locked Python 3.11+ environment with dev tools
uv sync --extra dev

# 2. Run linting, strict typechecking, tests, and track validator
make lint
make typecheck
make test
make validate

# 3. Generate deterministic synthetic banking datasets
uv run python datasets/generators/generate_synthetic_banking.py --seed 42 --scale small

# 4. Run the Banking Data Engineering & Intelligence Platform API (FastAPI)
make demo
# OpenAPI docs: http://127.0.0.1:8000/docs

# 5. Run the Streamlit Control Centre UI (in a second terminal)
make demo-ui
# Dashboard: http://127.0.0.1:8501

# 6. Run real measured performance benchmarks
make benchmark
```

</details>

<details>
<summary><strong>Full Directory Tree</strong></summary>

```text
python-fullstack-engineering/
├── README.md
├── ROADMAP.md
├── LEARNING_PATHS.md
├── TOPICS_DIRECTORY.md
├── TECHNOLOGY_MATRIX.md
├── PYTHON_KEYWORD_MATRIX.md
├── PRODUCTION_BEST_PRACTICES.md
├── BANKING_ENGINEERING_STANDARDS.md
├── INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md
├── IMPLEMENTATION_STATUS.md
├── AGENTS.md
├── pyproject.toml
├── uv.lock
├── Makefile
├── compose.yml
├── .env.example
├── curriculum/          # Levels 00–09 (45+ modules with runnable code)
├── recipes/             # 14 domain categories (500+ runnable examples + Bad/Good/Best)
├── exercises/           # 200+ hands-on exercises (beginner -> architect)
├── solutions/           # 200+ verified, tested solutions
├── notebooks/           # Clean, output-cleared interactive learning notebooks
├── experiments/         # 25+ measured performance benchmarks
├── design-patterns/     # 30+ runnable Python & distributed systems patterns
├── projects/            # 20 progressive runnable projects
├── flagship-platform/   # Banking Data Engineering & Intelligence Platform (20 modules)
├── datasets/            # Synthetic generator (17 entities), schemas, catalogs
├── infrastructure/      # Docker, Terraform, Pulumi, Kubernetes, Azure, Databricks
├── devsecops/           # Azure Pipelines, GitHub Actions, scanners, change management
├── governance/          # Control matrix (30+ controls), STRIDE, risk register, compliance
├── interview/           # Role-based Q&A (400+ Qs), 200+ flashcards, coding & incident drills
├── runbooks/            # 50+ production troubleshooting & recovery runbooks
├── docs/                # 25+ case studies, ADRs, 32 diagrams, cheat sheets, comparisons
├── tests/               # Track-wide automated test suite
├── scripts/             # Validators, matrix & inventory generators
└── skills/              # 11 reusable repository skills
```

</details>
