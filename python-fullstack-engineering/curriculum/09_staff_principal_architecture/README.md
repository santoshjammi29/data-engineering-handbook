# Level 09 — Staff & Principal Architecture

> **Navigation:** [Curriculum Index](../README.md) · [← Level 08](../08_production_engineering/README.md) · [Track Home](../../README.md)

## Level Overview

Level 09 addresses Staff, Principal, and Distinguished Architect decision-making: **distributed systems & DDD**, **multi-region / multi-tenancy / Data Mesh**, **enterprise governance, legacy modernization & ADRs**, and **governed AI, RAG, bounded agentic systems & Model Risk Management (MRM)**.

```mermaid
flowchart TB
    A["01 Distributed<br/>Architecture<br/>DDD / CAP / Outbox /<br/>Saga / CQRS"] --> B["02 Scale & Topology<br/>Multi-Region /<br/>Multi-Tenant / Mesh"]
    B --> C["03 Governance &<br/>Modernization<br/>Build vs Buy / Strangler<br/>Fig / ADRs / ORR"]
    C --> D["04 Governed AI & MRM<br/>RBAC RAG / Bounded<br/>Agents / HITL"]
```

## Modules

| # | Module | Key Topics | Runnable Examples |
| :--- | :--- | :--- | :--- |
| 01 | [Enterprise & Distributed Architecture](01_enterprise_and_distributed_architecture/README.md) | Modular monolith vs microservices, DDD, CAP/PACELC, Outbox, Saga, CQRS, Event Sourcing, EOS | [`examples.py`](01_enterprise_and_distributed_architecture/enterprise_and_distributed_architecture.py) |
| 02 | [Multi-Region, Multi-Tenancy & Data Mesh](02_multi_region_multitenancy_data_mesh/README.md) | Active-active vs active-passive, fault isolation, multi-tenancy, Data Mesh/Fabric/Lakehouse, control vs data plane | [`examples.py`](02_multi_region_multitenancy_data_mesh/multi_region_multitenancy_data_mesh.py) |
| 03 | [Governance, Legacy Modernization & ADRs](03_governance_modernization_adrs/README.md) | Build vs buy, exit strategies, risk assessment, Strangler Fig, ADRs, tech debt, ORR | [`examples.py`](03_governance_modernization_adrs/governance_modernization_adrs.py) |
| 04 | [Governed AI, RAG, Bounded Agents & MRM](04_governed_ai_rag_and_mrm/README.md) | Governed RAG, bounded tools, Model Risk Management, HITL, prompt-injection defense | [`examples.py`](04_governed_ai_rag_and_mrm/governed_ai_rag_and_mrm.py) |

## Verification

```bash
uv run pytest -q tests/test_curriculum_l4_l9.py -k "09_staff_principal_architecture"
```
