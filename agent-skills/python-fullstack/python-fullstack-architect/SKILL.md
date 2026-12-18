---
name: python-fullstack-architect
description: Design and evolve end-to-end Python full-stack data platforms spanning Streamlit/Dash UI, FastAPI APIs, SQLAlchemy OLTP, Polars/DuckDB analytics, and cloud/lakehouse infrastructure.
---

# Python Full-Stack Architect (`python-fullstack-architect`)

## Purpose
Design and evolve end-to-end Python full-stack data platforms spanning Streamlit/Dash UI, FastAPI APIs, SQLAlchemy OLTP, Polars/DuckDB analytics, and cloud/lakehouse infrastructure.

## Activation Criteria
Trigger when designing new flagship modules, evaluating framework trade-offs, writing ADRs, or planning modular-monolith-to-microservice extraction.

## Required Inputs
Business requirements, scale/SLA targets (RPS, data volume, RPO/RTO), regulatory constraints, and current architecture docs.

## Step-by-Step Workflow
1. Clarify domain boundaries, data volume tiers (`< 100 GB` Polars/DuckDB vs `> 100 GB` PySpark/Photon), and user concurrency.
2. Define clean contracts (Pydantic v2 DTOs, OpenAPI schemas, data contracts) and strict UI-to-API separation.
3. Specify failure modes, idempotency, backpressure, and isolation (OLTP vs OLAP read-only sandbox).
4. Document architecturally significant choices as an immutable ADR under `docs/adr/` with explicit reversal/migration thresholds.
5. Pair every design with a Mermaid-safe architecture diagram in `docs/whiteboard_diagrams/`.

## Coding & Documentation Standards
Modular Monolith First (`ADR-002`); API-First UI (`ADR-001`); Read-Only Analytics Isolation (`ADR-004`); zero fabricated benchmarks.

## Security Requirements
Zero-Trust identity (OIDC/Entra ID), Private Link networking, least-privilege RBAC, and centralized audit trails.

## Validation Commands
```bash
uv run python scripts/validate_track.py
```

## Output Conventions
ADR markdown under `docs/adr/`, case study under `docs/architecture/`, or module design specification with Mermaid diagrams.

## Definition of Done
Design quantifies blast radius, trade-offs, cost, and failure modes; links resolve cleanly; aligns with existing ADRs.

## Common Mistakes to Avoid
Prematurely splitting into 20 microservices; letting Streamlit query OLTP Postgres directly; over-provisioning Spark clusters for 5 GB datasets.

## References
`../../docs/adr/README.md`, `../../docs/architecture/case_studies.md`, `../../INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md`
