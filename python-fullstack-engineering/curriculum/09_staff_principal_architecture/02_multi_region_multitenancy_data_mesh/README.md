# 09.02 — Multi-Region, Multi-Tenancy, Data Mesh & Control vs Data Plane

> **Navigation:** [Level 09](../README.md) · [← Distributed Architecture](../01_enterprise_and_distributed_architecture/README.md) · [Next: Governance & ADRs →](../03_governance_modernization_adrs/README.md)

## Objectives
- Design **active-active** vs **active-passive** multi-region topologies with cell-based fault isolation and clear RPO/RTO trade-offs.
- Select **multi-tenancy** isolation models (**Silo**, **Bridge**, **Pool + RLS**) aligned with regulatory blast-radius constraints.
- Define **Data Mesh** federated Data Products with machine-readable SLAs, ownership, and output ports, and compare **Data Mesh**, **Data Fabric**, and **Lakehouse**.
- Strictly separate **Control Plane** (metadata, IAM, orchestration) from **Data Plane** (high-throughput compute and encrypted storage).

## Runnable Examples

```bash
uv run python curriculum/09_staff_principal_architecture/02_multi_region_multitenancy_data_mesh/multi_region_multitenancy_data_mesh.py
```

Functions in [`multi_region_multitenancy_data_mesh.py`](multi_region_multitenancy_data_mesh.py):
1. `example_active_active_vs_active_passive_router` — Routes traffic across regions with health-checked failover and zero-split-brain fencing.
2. `example_multitenant_isolation_tier_planner` — Maps customer tiers (Retail, Corporate, Sovereign) to Pool/RLS, Bridge, and Silo topologies.
3. `example_data_mesh_product_contract_validator` — Validates a federated Data Product descriptor (owner, SLA, schema port, Unity Catalog lineage).
4. `example_control_plane_vs_data_plane_boundary` — Classifies platform operations into Control Plane vs Data Plane to enforce least blast radius.
5. `example_lakehouse_mesh_fabric_decision_scorer` — Evaluates organizational maturity and domain count to recommend Lakehouse, Mesh, or Fabric.
