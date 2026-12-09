# Architecture Diagrams & Canonical Visual Whiteboards (32 Diagrams)

> 32 Mermaid-safe architecture diagrams (`DIA-01` through `DIA-32`) covering the complete Python Full-Stack Data Engineering & Banking Platform lifecycle, paired with links to canonical `.webp` whiteboards in the repository root [`../../../assets/whiteboards/README.md`](../../../assets/whiteboards/README.md).

## Whiteboard Invariant

Per [`../../AGENTS.md`](../../AGENTS.md), **zero `.webp` files are duplicated inside `python-fullstack-engineering/`**. All visual `.webp` diagrams live exclusively in the single canonical root directory [`../../../assets/whiteboards/`](../../../assets/whiteboards/README.md) and are linked via same-repo relative paths.

## Diagram Domains in [`diagrams_catalog.md`](diagrams_catalog.md)

| Range | Domain | Diagrams Included |
| :--- | :--- | :--- |
| **DIA-01 – DIA-06** | Core Platform, Python Runtime & Full-Stack | Platform C4 Context, Modular Monolith Boundaries, CPython GIL & Async Event Loop, FastAPI Request Lifecycle, Streamlit Control Centre Flow, Pydantic v2 Validation Pipeline |
| **DIA-07 – DIA-12** | Ledger, ACID & Distributed Transactions | Immutable Double-Entry Ledger, Idempotent Payment Flow, Transactional Outbox Relay, Cross-Border FX Saga, Deterministic Lock Ordering, Read-Only DuckDB Sandbox |
| **DIA-13 – DIA-18** | Data Engines, Lakehouse & Streaming | Polars/Arrow Zero-Copy Engine, Medallion + WAP Quarantine, CDC Debezium to Lakehouse, Kafka Real-Time Fraud Pipeline, Bitemporal SCD2 Lineage, GL-to-Subledger Reconciliation |
| **DIA-19 – DIA-24** | Cloud, Databricks, Orchestration & DevSecOps | Azure Landing Zone & Private Link, Databricks Unity Catalog & DABs, Airflow/Dagster Backfill DAG, Kubernetes Deployment & HPA, DevSecOps CI/CD & SBOM Gate, Secret Scanning Defense-in-Depth |
| **DIA-25 – DIA-32** | Banking Controls, Security, SRE, DR & Governed AI | Zero-Trust Auth & OIDC Federation, Maker-Checker State Machine, RBAC & Column Masking, OpenTelemetry Observability Pipeline, Multi-Region BCDR Failover, FinOps Cost Attribution, Governed AI HITL RAG Pipeline, Mainframe Strangler Fig Migration |

**Open Full Catalog:** [`diagrams_catalog.md`](diagrams_catalog.md) · **Canonical Visual Gallery:** [`../../../assets/whiteboards/README.md`](../../../assets/whiteboards/README.md)
