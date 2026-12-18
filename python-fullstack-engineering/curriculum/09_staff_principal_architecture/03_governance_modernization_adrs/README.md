# 09.03 — Governance, Legacy Modernization, ADRs & Operational Readiness Reviews

> **Navigation:** [Level 09](../README.md) · [← Multi-Region & Data Mesh](../02_multi_region_multitenancy_data_mesh/README.md) · [Next: Governed AI & MRM →](../04_governed_ai_rag_and_mrm/README.md)

## Objectives
- Evaluate **Build vs Buy** with 3-year Total Cost of Ownership (`Decimal`) and mandatory **cloud/vendor exit strategies** (DORA concentration risk).
- Score **Architecture Risk Assessments** and track end-to-end **regulatory lineage**.
- Execute zero-downtime legacy modernization via the **Strangler Fig** pattern with shadow-traffic parity comparison.
- Author and lint **Architecture Decision Records (ADRs)** and pass **Operational Readiness Reviews (ORRs)** before go-live.

## Runnable Examples

```bash
uv run python curriculum/09_staff_principal_architecture/03_governance_modernization_adrs/governance_modernization_adrs.py
```

Functions in [`governance_modernization_adrs.py`](governance_modernization_adrs.py):
1. `example_build_vs_buy_tco_and_exit_strategy` — Computes 3-year TCO in `Decimal` and checks open-format portability (Parquet/Delta/Iceberg) for exit readiness.
2. `example_architecture_risk_assessment_matrix` — Scores likelihood x impact across vendor lock-in, single-region SPOF, and schema drift.
3. `example_strangler_fig_shadow_parity_router` — Routes canary traffic to the modernized Python service while asserting exact `Decimal` parity with legacy output.
4. `example_adr_linter_validator` — Verifies an ADR contains required sections (`Context`, `Decision`, `Consequences`, `Alternatives Considered`).
5. `example_operational_readiness_review_gate` — Evaluates production go-live ORR checklist (runbooks, SLOs, DR drill, security sign-off).
