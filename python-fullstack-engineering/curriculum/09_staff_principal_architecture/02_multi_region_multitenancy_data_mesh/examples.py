"""Level 09, Module 02: Multi-Region, Multi-Tenancy, Data Mesh & Control vs Data Plane."""

from __future__ import annotations

from typing import Any


def example_active_active_vs_active_passive_router() -> dict[str, str]:
    """Simulate active-passive primary failover when UK-South becomes unhealthy."""
    regions = {"uk-south": {"role": "primary", "healthy": False}, "uk-west": {"role": "secondary", "healthy": True}}
    active_region = next((r for r, cfg in regions.items() if cfg["healthy"]), "NONE")
    assert active_region == "uk-west"
    return {"routed_region": active_region, "failover_mode": "active_passive_promoted"}


def example_multitenant_isolation_tier_planner() -> dict[str, str]:
    """Assign tenant isolation tiers (Silo, Bridge, Pool+RLS) by regulatory sensitivity."""
    tenants = [
        {"name": "retail_sme", "sovereign_dedicated": False, "dedicated_schema": False},
        {"name": "corporate_bank", "sovereign_dedicated": False, "dedicated_schema": True},
        {"name": "sovereign_wealth", "sovereign_dedicated": True, "dedicated_schema": True},
    ]
    plan = {}
    for t in tenants:
        if t["sovereign_dedicated"]:
            plan[str(t["name"])] = "SILO_DEDICATED_ACCOUNT_AND_KMS"
        elif t["dedicated_schema"]:
            plan[str(t["name"])] = "BRIDGE_DEDICATED_SCHEMA"
        else:
            plan[str(t["name"])] = "POOL_SHARED_WITH_RLS"
    assert plan["sovereign_wealth"].startswith("SILO")
    assert plan["retail_sme"].startswith("POOL")
    return plan


def example_data_mesh_product_contract_validator() -> dict[str, Any]:
    """Validate a Data Mesh federated Data Product specification."""
    product = {
        "product_id": "dp-payments-settlement-v2",
        "domain": "payments",
        "owner": "payments-data-product-team@example.com",
        "output_port": "unity://prod_banking.payments_dp.daily_settlement",
        "freshness_slo_minutes": 15,
        "quality_slo_pct": 99.95,
    }
    required = {"product_id", "domain", "owner", "output_port", "freshness_slo_minutes", "quality_slo_pct"}
    assert required <= set(product.keys())
    return {"product_id": product["product_id"], "contract_valid": True}


def example_control_plane_vs_data_plane_boundary() -> dict[str, str]:
    """Classify platform APIs into Control Plane vs Data Plane responsibilities."""
    operations = {
        "create_unity_catalog_grant": "control_plane",
        "schedule_lakeflow_job": "control_plane",
        "scan_10tb_delta_parquet": "data_plane",
        "decrypt_customer_vault_row": "data_plane",
    }
    assert operations["create_unity_catalog_grant"] == "control_plane"
    assert operations["scan_10tb_delta_parquet"] == "data_plane"
    return operations


def example_lakehouse_mesh_fabric_decision_scorer() -> dict[str, str]:
    """Recommend Lakehouse, Data Mesh, or Data Fabric based on domain scale."""
    def choose(domain_teams: int, federated_platform_team: bool) -> str:
        if domain_teams >= 8 and federated_platform_team:
            return "LAKEHOUSE_FOUNDATION_WITH_DATA_MESH_OPERATING_MODEL"
        return "CENTRALIZED_MEDALLION_LAKEHOUSE"

    small_org = choose(domain_teams=2, federated_platform_team=False)
    global_bank = choose(domain_teams=15, federated_platform_team=True)
    assert small_org == "CENTRALIZED_MEDALLION_LAKEHOUSE"
    assert "DATA_MESH" in global_bank
    return {"small_org": small_org, "global_bank": global_bank}


def run_all() -> dict[str, Any]:
    return {
        "active_active_vs_active_passive_router": example_active_active_vs_active_passive_router(),
        "multitenant_isolation_tier_planner": example_multitenant_isolation_tier_planner(),
        "data_mesh_product_contract_validator": example_data_mesh_product_contract_validator(),
        "control_plane_vs_data_plane_boundary": example_control_plane_vs_data_plane_boundary(),
        "lakehouse_mesh_fabric_decision_scorer": example_lakehouse_mesh_fabric_decision_scorer(),
    }


if __name__ == "__main__":
    results = run_all()
    print(f"Executed {len(results)} examples successfully.")
