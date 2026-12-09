# Architecture Decision Records (ADRs)

> Lightweight, immutable records of architecturally significant decisions made for the **Banking Data Engineering & Intelligence Platform** (`flagship-platform/`) and the `python-fullstack-engineering` track.

## ADR Register

| ID | Title | Status | Key Decision |
| :--- | :--- | :---: | :--- |
| [ADR-001](ADR-001-frontend-framework-selection.md) | Frontend Framework Selection | Accepted | Select **Streamlit** for the internal Banking Control Centre with an explicit migration threshold to **React/TypeScript** for public-facing or high-concurrency consumer banking portals. |
| [ADR-002](ADR-002-modular-monolith-first.md) | Modular Monolith First | Accepted | Build the flagship platform as a **strictly bounded modular monolith** (20 domain modules) before extracting microservices only when independent scaling or compliance isolation demands it. |
| [ADR-003](ADR-003-decimal-financial-ledger.md) | Decimal Financial Ledger & Double-Entry Accounting | Accepted | Mandate `decimal.Decimal` (or integer minor units) with `ROUND_HALF_EVEN` and immutable double-entry postings; prohibit binary `float` for all monetary math. |
| [ADR-004](ADR-004-readonly-duckdb-analytics-sandbox.md) | Read-Only DuckDB Analytics Sandbox | Accepted | Isolate ad-hoc SQL exploration and Polars/Parquet analytics in a **read-only, memory-capped, timeout-bounded DuckDB sandbox** separated from the OLTP ledger database. |
| [ADR-005](ADR-005-governed-ai-hitl-architecture.md) | Governed AI & Human-in-the-Loop (HITL) Architecture | Accepted | Enforce PII redaction, grounded retrieval, structured citation schemas, prompt-injection guards, and mandatory human approval for all AI-assisted banking workflows. |

## ADR Lifecycle Policy

1. **Proposed** — Drafted during architecture review; requires security and data-governance sign-off for regulated domains.
2. **Accepted** — Active architectural invariant enforced in CI, code review, and production controls.
3. **Superseded** — Never deleted; linked forward to the replacing ADR to preserve audit traceability (BCBS 239 / DORA).
