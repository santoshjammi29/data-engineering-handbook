# ADR-002: Modular Monolith First Before Microservice Extraction

- **Status:** Accepted
- **Date:** 2026-04-01
- **Deciders:** Principal Data Platform Architect, Banking Core Engineering Lead
- **Related:** [ADR-001](ADR-001-frontend-framework-selection.md), [ADR-003](ADR-003-decimal-financial-ledger.md)

## Context

The flagship platform spans 20 operational domains (accounts, ledger, payments, FX, reconciliation, fraud scoring, KYC/AML, data quality, lineage, maker-checker, audit logs, analytics sandbox, and governed AI). Teams often prematurely split such domains into 15–20 microservices, introducing distributed transactions, network serialization latency, version skew, duplicated CI/CD pipelines, and complex local debugging before domain boundaries stabilize.

## Options Considered

1. **Big Ball of Mud Monolith:** Fast initial start, but cross-module ORM imports create tight coupling that makes future extraction impossible.
2. **Modular Monolith (Selected):** Single deployable Python package (`flagship-platform/src/banking_platform/`) organized into cohesive bounded modules with explicit service interfaces, domain DTOs, and a transactional outbox table.
3. **Day-1 Microservices:** Independent deployments from day one, but requires Kubernetes service mesh, distributed tracing, Saga orchestrators, and contract testing for every minor schema tweak.

## Decision

Implement the flagship platform as a **strictly bounded modular monolith**:
- Each domain module owns its Pydantic schemas, service layer, and database tables.
- Cross-module communication goes through **public Python service interfaces** or **domain events via the Transactional Outbox** — never by importing another module's internal ORM models directly.
- Asynchronous heavy workloads (batch reconciliation, Polars ingestion, streaming consumers) run as separate worker processes (`apps/workers/`) sharing the same versioned domain package.

### Extraction Criteria (When to Split a Service)

Extract a module into a standalone service only when one or more of the following holds:
1. **Independent Scaling Profile:** e.g., real-time fraud scoring needs 50x CPU/GPU pods during peak card spend while ledger admin runs on 2 pods.
2. **Regulatory / PCI Blast-Radius Isolation:** Cardholder Data Environment (CDE) or cryptographic HSM signing must live in a segregated VPC/VNet with restricted IAM.
3. **Team Autonomy & Release Cadence:** Organization grows beyond 3–4 independent squads experiencing merge contention on the monolith.

## Consequences

- **Positive:** Single-process ACID transactions where appropriate, deterministic `pytest` suite running in seconds, trivial local onboarding (`make demo`), and zero distributed-consensus overhead during domain discovery.
- **Negative:** Requires architectural discipline (enforced via import-linter / code review) to prevent module boundary erosion.
- **Mitigation:** Enforce module boundaries in CI and keep all domain events schema-versioned so extraction is a mechanical transport swap (in-process call to HTTP/Kafka) rather than a rewrite.
