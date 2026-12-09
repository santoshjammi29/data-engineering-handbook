# Architecture Case Studies (26 Production Scenarios)

> In-depth, Staff-to-Distinguished architecture case studies grounded in Python full-stack engineering, banking ledgers, lakehouses, streaming, Zero Trust security, and governed AI.

## Reading Guide

Every case study in [`case_studies.md`](case_studies.md) follows a standardized Architecture Review Board (ARB) template:
1. **Context** — Business problem, scale, and regulatory/operational stakes.
2. **Design Decisions** — Concrete architecture, Python/data stack choices, and invariants.
3. **Alternatives Considered** — Realistic competing designs and why they were rejected.
4. **Constraints** — Latency, consistency, compliance (BCBS 239, DORA, PCI-DSS, GDPR), and budget bounds.
5. **Failure Scenarios** — Concrete failure modes and deterministic blast-radius containment.
6. **Cost & Trade-Offs** — FinOps, engineering complexity, and operational overhead.
7. **Recommendation** — Clear Staff/Principal guidance on when to adopt vs. avoid.

## Quick Index

- **Case Studies 01–06 (Core Python, Full-Stack & Frontend):** Modular Monolith Banking Platform, Streamlit-to-React Migration Boundary, FastAPI Async vs. Sync Concurrency, Pydantic v2 Strict Financial Contracts, Read-Only DuckDB Analytics Sandbox, Multi-Tenant Rate Limiting & Quota Control.
- **Case Studies 07–12 (Ledger, Databases & Distributed Transactions):** Immutable Double-Entry `Decimal` Ledger, Transactional Outbox & Kafka Relay, Saga Pattern for Cross-Border FX Settlement, Zero-Downtime Expand-and-Contract Migrations, High-Contention Hot-Account Sharding, Redis Cache Stampede & Consistency.
- **Case Studies 13–18 (Data Engines, Lakehouse & Streaming):** Polars vs. PySpark Single-Node-First Ingestion, Medallion Lakehouse with WAP & Quarantine, Bitemporal SCD2 Regulatory Reporting (BCBS 239), Real-Time Card Fraud Scoring (Kafka + Flink/Python), CDC Debezium to Delta Lakehouse, Automated GL-to-Subledger Reconciliation Engine.
- **Case Studies 19–26 (Cloud, Security, Resilience & Governed AI):** Zero-Trust OIDC & Keyless Azure/Databricks Platform, Maker-Checker & Dual-Control Approval Engine, Multi-Region Active-Passive vs. Active-Active Banking DR (DORA), Enterprise FinOps & Lakehouse Chargeback, DevSecOps Supply-Chain Hardening (SLSA/SBOM), Data Mesh Domain Federation with Unity Catalog, Governed AI Reconciliation Copilot with HITL, Legacy Mainframe Core-Banking Strangler Fig Modernization.

**Open Full Compendium:** [`case_studies.md`](case_studies.md) · **Related:** [ADRs](../adr/README.md) · [32 Architecture Diagrams](../whiteboard_diagrams/diagrams_catalog.md)
