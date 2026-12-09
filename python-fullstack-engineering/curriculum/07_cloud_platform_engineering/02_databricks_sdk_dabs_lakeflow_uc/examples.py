"""Level 07, Module 02: Databricks SDK, DABs, Lakeflow, Unity Catalog & System Tables."""

from __future__ import annotations

from collections import defaultdict
from decimal import ROUND_HALF_EVEN, Decimal
from typing import Any

import yaml


def example_dabs_bundle_yaml_validator() -> dict[str, Any]:
    """Parse and validate a Databricks Asset Bundle (databricks.yml) multi-target spec."""
    raw_yaml = """
bundle:
  name: banking-lakehouse-etl
targets:
  dev:
    mode: development
    default: true
    workspace:
      host: https://adb-dev.example.com
  staging:
    mode: production
    run_as:
      service_principal_name: sp-bdeip-staging
    workspace:
      host: https://adb-staging.example.com
  prod:
    mode: production
    run_as:
      service_principal_name: sp-bdeip-prod
    workspace:
      host: https://adb-prod.example.com
"""
    cfg = yaml.safe_load(raw_yaml)
    for env in ("staging", "prod"):
        assert cfg["targets"][env]["mode"] == "production"
        assert "service_principal_name" in cfg["targets"][env]["run_as"]
    return {"bundle": cfg["bundle"]["name"], "targets": list(cfg["targets"].keys())}


def example_unity_catalog_three_level_grants() -> list[str]:
    """Generate least-privilege Unity Catalog SQL GRANT statements."""
    catalog, schema, table = "prod_banking", "gold", "daily_liquidity_summary"
    principal = "`grp_treasury_analysts`"
    grants = [
        f"GRANT USE CATALOG ON CATALOG {catalog} TO {principal};",
        f"GRANT USE SCHEMA ON SCHEMA {catalog}.{schema} TO {principal};",
        f"GRANT SELECT ON TABLE {catalog}.{schema}.{table} TO {principal};",
    ]
    assert len(grants) == 3
    assert all("ALL PRIVILEGES" not in g for g in grants)
    return grants


def example_lakeflow_sdp_expectations_spec() -> dict[str, Any]:
    """Define a Lakeflow Jobs / Spark Declarative Pipeline spec with data quality expectations."""
    pipeline = {
        "pipeline_name": "banking_medallion_sdp",
        "serverless": True,
        "catalog": "prod_banking",
        "target_schema": "silver",
        "expectations": [
            {"name": "valid_tx_id", "constraint": "tx_id IS NOT NULL", "action": "drop"},
            {"name": "positive_amount", "constraint": "amount_minor > 0", "action": "quarantine"},
        ],
    }
    assert pipeline["serverless"] is True
    assert len(pipeline["expectations"]) == 2
    return pipeline


def example_dbsql_parameterized_query_builder() -> dict[str, Any]:
    """Construct a safely parameterized Databricks SQL Connector query (no f-string SQLi)."""
    query = (
        "SELECT account_id, SUM(amount_minor) AS total_minor "
        "FROM prod_banking.gold.ledger_daily "
        "WHERE business_date = :business_date AND currency = :currency "
        "GROUP BY account_id"
    )
    params = {"business_date": "2026-01-15", "currency": "GBP"}
    assert ":business_date" in query and ":currency" in query
    return {"query": query, "params": params}


def example_system_tables_dbu_finops_analyzer() -> dict[str, Decimal]:
    """Analyze synthetic system.billing.usage records using Decimal precision."""
    usage_rows = [
        {"sku": "JOBS_SERVERLESS", "dbus": Decimal("42.5"), "rate_usd": Decimal("0.35")},
        {"sku": "JOBS_SERVERLESS", "dbus": Decimal("57.5"), "rate_usd": Decimal("0.35")},
        {"sku": "SQL_SERVERLESS", "dbus": Decimal("120.0"), "rate_usd": Decimal("0.70")},
    ]
    cost_by_sku: dict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
    for row in usage_rows:
        cost = (row["dbus"] * row["rate_usd"]).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
        cost_by_sku[str(row["sku"])] += cost
    result = dict(sorted(cost_by_sku.items()))
    assert result == {"JOBS_SERVERLESS": Decimal("35.00"), "SQL_SERVERLESS": Decimal("84.00")}
    return result


def run_all() -> dict[str, Any]:
    return {
        "dabs_bundle_yaml_validator": example_dabs_bundle_yaml_validator(),
        "unity_catalog_three_level_grants": example_unity_catalog_three_level_grants(),
        "lakeflow_sdp_expectations_spec": example_lakeflow_sdp_expectations_spec(),
        "dbsql_parameterized_query_builder": example_dbsql_parameterized_query_builder(),
        "system_tables_dbu_finops_analyzer": example_system_tables_dbu_finops_analyzer(),
    }


if __name__ == "__main__":
    results = run_all()
    print(f"Executed {len(results)} examples successfully.")
