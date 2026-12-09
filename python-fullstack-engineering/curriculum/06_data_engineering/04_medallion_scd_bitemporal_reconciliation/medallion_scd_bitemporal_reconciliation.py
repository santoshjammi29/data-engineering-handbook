"""Level 06, Module 04: Medallion, SCD Type 1/2, Bitemporal Modeling & Reconciliation."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import polars as pl


def example_medallion_bronze_silver_gold() -> dict[str, Any]:
    """Execute a 3-layer Bronze -> Silver -> Gold Medallion transformation in Polars."""
    bronze = pl.DataFrame(
        {
            "tx_id": ["T1", "T1", "T2", "T3"],
            "account_id": ["ACC-1", "ACC-1", "ACC-2", "ACC-1"],
            "amount_minor": [10000, 10000, -500, 25000],
            "business_date": ["2026-01-15", "2026-01-15", "2026-01-15", "2026-01-15"],
        }
    )
    silver = bronze.unique(subset=["tx_id"], keep="first").filter(pl.col("amount_minor") > 0)
    gold = (
        silver.group_by("account_id")
        .agg(pl.len().alias("tx_count"), pl.col("amount_minor").sum().alias("net_minor"))
        .sort("account_id")
    )
    assert silver.height == 2
    assert gold.to_dicts() == [{"account_id": "ACC-1", "tx_count": 2, "net_minor": 35000}]
    return {"bronze_rows": bronze.height, "silver_rows": silver.height, "gold": gold.to_dicts()}


def example_scd_type1_vs_type2() -> dict[str, Any]:
    """Contrast SCD Type 1 overwrite against SCD Type 2 effective-dated history."""
    # Initial customer dimension
    scd1 = {"CUST-1": {"risk_tier": "LOW"}}
    scd2 = [
        {"cust_id": "CUST-1", "risk_tier": "LOW", "valid_from": date(2025, 1, 1), "valid_to": None, "is_current": True}
    ]

    # Change event on 2026-01-10: LOW -> HIGH
    change_date = date(2026, 1, 10)
    scd1["CUST-1"]["risk_tier"] = "HIGH"

    scd2[-1]["valid_to"] = date(2026, 1, 9)
    scd2[-1]["is_current"] = False
    scd2.append(
        {"cust_id": "CUST-1", "risk_tier": "HIGH", "valid_from": change_date, "valid_to": None, "is_current": True}
    )

    assert scd1["CUST-1"]["risk_tier"] == "HIGH"
    assert len(scd2) == 2
    assert scd2[0]["is_current"] is False and scd2[1]["is_current"] is True
    return {"scd1": scd1, "scd2_versions": len(scd2)}


def example_bitemporal_as_of_query() -> dict[str, Decimal | None]:
    """Query bitemporal records across business valid date AND system recorded_at date."""
    records = [
        # Original booking recorded Jan 11: rate 1.25 valid from Jan 10
        {"valid_from": date(2026, 1, 10), "valid_to": date(2026, 1, 31), "recorded_at": date(2026, 1, 11), "rate": Decimal("1.2500")},
        # Restatement recorded Jan 14: corrected rate 1.2650 retroactively valid from Jan 10
        {"valid_from": date(2026, 1, 10), "valid_to": date(2026, 1, 31), "recorded_at": date(2026, 1, 14), "rate": Decimal("1.2650")},
    ]

    def query_as_of(business_dt: date, knowledge_dt: date) -> Decimal | None:
        eligible = [
            r for r in records
            if r["valid_from"] <= business_dt <= r["valid_to"] and r["recorded_at"] <= knowledge_dt
        ]
        if not eligible:
            return None
        latest = max(eligible, key=lambda r: r["recorded_at"])
        return Decimal(str(latest["rate"]))

    as_of_jan12 = query_as_of(date(2026, 1, 10), date(2026, 1, 12))
    as_of_jan15 = query_as_of(date(2026, 1, 10), date(2026, 1, 15))
    assert as_of_jan12 == Decimal("1.2500")
    assert as_of_jan15 == Decimal("1.2650")
    return {"as_of_jan12": as_of_jan12, "as_of_jan15": as_of_jan15}


def example_financial_ledger_reconciliation() -> dict[str, Any]:
    """Reconcile internal ledger entries against external clearing house feed."""
    internal = {"TX-1": Decimal("100.00"), "TX-2": Decimal("250.50"), "TX-3": Decimal("75.00")}
    external = {"TX-1": Decimal("100.00"), "TX-2": Decimal("250.00"), "TX-4": Decimal("40.00")}

    breaks: list[dict[str, Any]] = []
    for key in sorted(set(internal) | set(external)):
        lhs = internal.get(key)
        rhs = external.get(key)
        if lhs is None:
            breaks.append({"tx_id": key, "type": "MISSING_INTERNAL", "diff": -rhs})
        elif rhs is None:
            breaks.append({"tx_id": key, "type": "MISSING_EXTERNAL", "diff": lhs})
        elif lhs != rhs:
            breaks.append({"tx_id": key, "type": "AMOUNT_MISMATCH", "diff": lhs - rhs})

    assert len(breaks) == 3
    assert breaks[0] == {"tx_id": "TX-2", "type": "AMOUNT_MISMATCH", "diff": Decimal("0.50")}
    return {"break_count": len(breaks), "breaks": breaks}


def example_etl_vs_elt_decision_model() -> dict[str, str]:
    """Select ETL vs ELT based on PII compliance and warehouse compute elasticity."""
    workloads = [
        {"name": "pci_pan_tokenization_before_landing", "requires_pre_land_masking": True},
        {"name": "bronze_to_gold_sql_aggregations", "requires_pre_land_masking": False},
    ]
    decisions = {
        w["name"]: ("ETL_pre_load_transform" if w["requires_pre_land_masking"] else "ELT_in_lakehouse")
        for w in workloads
    }
    assert decisions["pci_pan_tokenization_before_landing"] == "ETL_pre_load_transform"
    assert decisions["bronze_to_gold_sql_aggregations"] == "ELT_in_lakehouse"
    return decisions


def run_all() -> dict[str, Any]:
    return {
        "medallion_bronze_silver_gold": example_medallion_bronze_silver_gold(),
        "scd_type1_vs_type2": example_scd_type1_vs_type2(),
        "bitemporal_as_of_query": example_bitemporal_as_of_query(),
        "financial_ledger_reconciliation": example_financial_ledger_reconciliation(),
        "etl_vs_elt_decision_model": example_etl_vs_elt_decision_model(),
    }


if __name__ == "__main__":
    results = run_all()
    print(f"Executed {len(results)} examples successfully.")
