# 09.01 — Enterprise & Distributed Architecture

> **Navigation:** [Level 09](../README.md) · [Next: Multi-Region & Data Mesh →](../02_multi_region_multitenancy_data_mesh/README.md)

## Objectives
- Decide between a **modular monolith** and **microservices** using team topology and transactional boundaries (**DDD Bounded Contexts** + Anti-Corruption Layers).
- Apply **CAP** and **PACELC** theorems to choose strong consistency (CP/PC-EC) for financial ledgers vs low-latency availability (AP/PA-EL) for read-heavy analytics.
- Eliminate dual-write bugs via the **Transactional Outbox** pattern and coordinate cross-service workflows with **Saga** compensating transactions.
- Separate write/read models via **CQRS** + **Event Sourcing** with idempotent **effectively-once (EOS)** consumers.

## Runnable Examples

```bash
uv run python curriculum/09_staff_principal_architecture/01_enterprise_and_distributed_architecture/enterprise_and_distributed_architecture.py
```

Functions in [`enterprise_and_distributed_architecture.py`](enterprise_and_distributed_architecture.py):
1. `example_ddd_anti_corruption_layer` — Translates legacy mainframe payment payloads into a clean Domain-Driven Design bounded context.
2. `example_cap_pacelc_tradeoff_evaluator` — Maps banking workloads to CP/PC-EC vs AP/PA-EL consistency profiles.
3. `example_transactional_outbox_relay` — Persists ledger mutation + outbox event atomically and relays with idempotent deduplication.
4. `example_saga_orchestrator_with_compensation` — Runs a 3-step payment saga and executes compensating rollbacks when settlement fails.
5. `example_cqrs_event_sourcing_projection` — Rebuilds an account read-model balance deterministically from an append-only event log.
