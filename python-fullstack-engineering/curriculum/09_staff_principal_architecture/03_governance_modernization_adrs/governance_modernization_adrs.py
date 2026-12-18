"""Level 09, Module 03: Governance, Legacy Modernization, ADRs & Operational Readiness Reviews."""

from __future__ import annotations

from decimal import Decimal
from typing import Any


def example_build_vs_buy_tco_and_exit_strategy() -> dict[str, Any]:
    """Compare 3-year Build vs Buy TCO using Decimal and verify open-format exit readiness."""
    build_3yr = Decimal("450000.00") + Decimal("120000.00") * Decimal("3")  # build + ops
    buy_3yr = Decimal("220000.00") * Decimal("3") + Decimal("80000.00")  # license + integration
    exit_checks = {
        "open_table_format": True,  # Delta / Iceberg / Parquet
        "iac_portable": True,  # Terraform / OpenTofu
        "export_tested_days": 14,
    }
    assert build_3yr == Decimal("810000.00")
    assert buy_3yr == Decimal("740000.00")
    assert exit_checks["open_table_format"] is True
    return {"build_3yr_usd": build_3yr, "buy_3yr_usd": buy_3yr, "exit_ready": True}


def example_architecture_risk_assessment_matrix() -> list[dict[str, Any]]:
    """Score architectural risks (likelihood 1-5 x impact 1-5) and flag critical items >= 15."""
    risks = [
        {"id": "RISK-01", "title": "Single-region ledger SPOF", "likelihood": 3, "impact": 5},
        {"id": "RISK-02", "title": "Non-critical UI styling drift", "likelihood": 2, "impact": 1},
    ]
    scored = [
        {**r, "score": r["likelihood"] * r["impact"], "critical": r["likelihood"] * r["impact"] >= 15}
        for r in risks
    ]
    assert scored[0]["critical"] is True and scored[1]["critical"] is False
    return scored


def example_strangler_fig_shadow_parity_router() -> dict[str, Any]:
    """Compare legacy mainframe and new Python microservice outputs in shadow mode."""
    legacy_out = {"account": "ACC-100001", "interest": Decimal("142.35")}
    modern_out = {"account": "ACC-100001", "interest": Decimal("142.35")}
    parity_match = legacy_out == modern_out
    canary_pct = 10 if parity_match else 0
    assert parity_match is True and canary_pct == 10
    return {"parity_match": parity_match, "canary_traffic_pct": canary_pct}


def example_adr_linter_validator() -> dict[str, Any]:
    """Validate that an Architecture Decision Record contains all mandatory sections."""
    adr_markdown = (
        "# ADR-0012: Adopt Polars & DuckDB for Sub-50GB Batch Reconciliation\n"
        "## Status\nAccepted\n"
        "## Context\nLegacy single-threaded scripts exceeded the 30-minute SLA.\n"
        "## Decision\nUse Polars + DuckDB for single-node workloads under 50GB.\n"
        "## Alternatives Considered\nAlways-on Spark cluster (higher idle cost).\n"
        "## Consequences\nSub-minute latency; Spark reserved for multi-TB lakehouse jobs.\n"
    )
    required = ["## Status", "## Context", "## Decision", "## Alternatives Considered", "## Consequences"]
    missing = [sec for sec in required if sec not in adr_markdown]
    assert missing == []
    return {"adr_valid": True, "missing_sections": missing}


def example_operational_readiness_review_gate() -> dict[str, Any]:
    """Score a production Operational Readiness Review (ORR) go-live checklist."""
    orr_items = {
        "oncall_runbooks_tested": True,
        "slos_and_alerts_live": True,
        "dr_failover_drill_passed": True,
        "security_pen_test_closed": True,
        "rollback_plan_verified": True,
    }
    go_live_approved = all(orr_items.values())
    assert go_live_approved is True
    return {"go_live_approved": go_live_approved, "passed_controls": sum(orr_items.values())}


def run_all() -> dict[str, Any]:
    return {
        "build_vs_buy_tco_and_exit_strategy": example_build_vs_buy_tco_and_exit_strategy(),
        "architecture_risk_assessment_matrix": example_architecture_risk_assessment_matrix(),
        "strangler_fig_shadow_parity_router": example_strangler_fig_shadow_parity_router(),
        "adr_linter_validator": example_adr_linter_validator(),
        "operational_readiness_review_gate": example_operational_readiness_review_gate(),
    }


if __name__ == "__main__":
    results = run_all()
    print(f"Executed {len(results)} examples successfully.")
