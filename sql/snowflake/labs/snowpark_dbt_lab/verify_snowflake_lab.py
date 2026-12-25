"""Deterministic verification suite for the Snowpark + dbt-Snowflake lab."""

from __future__ import annotations

import sys
from pathlib import Path

LAB_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB_DIR))

from pipeline import (  # noqa: E402
    estimate_warehouse_cost,
    normalize_and_deduplicate_orders,
    simulate_dbt_incremental_merge,
)


def verify_pipeline() -> None:
    raw_batch_1 = [
        {
            "order_id": "ORD-100",
            "customer_id": "C-1",
            "status": "pending",
            "quantity": 2,
            "unit_price": 50.0,
            "currency": "USD",
            "updated_at": "2026-06-01T10:00:00Z",
            "ingestion_seq": 1,
        },
        {
            "order_id": "ORD-100",
            "customer_id": "C-1",
            "status": "paid",
            "quantity": 2,
            "unit_price": 50.0,
            "currency": "USD",
            "updated_at": "2026-06-01T10:05:00Z",
            "ingestion_seq": 2,
        },
        {
            "order_id": "ORD-101",
            "customer_id": "C-2",
            "status": "paid",
            "quantity": 1,
            "unit_price": 100.0,
            "currency": "EUR",
            "updated_at": "2026-06-01T10:06:00Z",
            "ingestion_seq": 3,
        },
        {
            "order_id": "ORD-BAD",
            "customer_id": "C-3",
            "status": "paid",
            "quantity": -4,
            "unit_price": 10.0,
            "currency": "USD",
            "updated_at": "2026-06-01T10:07:00Z",
            "ingestion_seq": 4,
        },
    ]

    res1 = normalize_and_deduplicate_orders(raw_batch_1)
    assert len(res1.valid_records) == 2
    assert len(res1.quarantined_records) == 1
    assert res1.valid_records[0]["status"] == "PAID"
    assert res1.valid_records[1]["amount_usd"] == 110.0

    # Batch 2: updates ORD-100, skips stale ORD-101 replay, inserts ORD-102
    raw_batch_2 = [
        {
            "order_id": "ORD-100",
            "customer_id": "C-1",
            "status": "shipped",
            "quantity": 2,
            "unit_price": 50.0,
            "currency": "USD",
            "updated_at": "2026-06-01T11:00:00Z",
            "ingestion_seq": 5,
        },
        {
            "order_id": "ORD-101",
            "customer_id": "C-2",
            "status": "pending",
            "quantity": 1,
            "unit_price": 100.0,
            "currency": "EUR",
            "updated_at": "2026-06-01T09:00:00Z",
            "ingestion_seq": 1,
        },
        {
            "order_id": "ORD-102",
            "customer_id": "C-4",
            "status": "paid",
            "quantity": 4,
            "unit_price": 20.0,
            "currency": "GBP",
            "updated_at": "2026-06-01T11:05:00Z",
            "ingestion_seq": 6,
        },
    ]

    merged = simulate_dbt_incremental_merge(res1.valid_records, raw_batch_2)
    assert merged["inserted"] == 1
    assert merged["updated"] == 1
    assert merged["skipped_stale"] == 1
    assert len(merged["rows"]) == 3
    by_id = {r["order_id"]: r for r in merged["rows"]}
    assert by_id["ORD-100"]["status"] == "SHIPPED"
    assert by_id["ORD-101"]["status"] == "PAID"
    assert by_id["ORD-102"]["amount_usd"] == 100.0


def verify_finops_and_sql_spec() -> None:
    cost_300 = estimate_warehouse_cost(
        size="L",
        active_seconds_per_run=45.0,
        runs_per_day=12,
        auto_suspend_seconds=300,
        credit_price_usd=3.0,
    )
    cost_60 = estimate_warehouse_cost(
        size="L",
        active_seconds_per_run=45.0,
        runs_per_day=12,
        auto_suspend_seconds=60,
        credit_price_usd=3.0,
    )
    assert cost_300["monthly_usd"] > cost_60["monthly_usd"]
    assert cost_300["idle_waste_usd"] > 0.0
    assert cost_60["idle_waste_usd"] == 0.0

    sql_text = (LAB_DIR / "models_spec.sql").read_text(encoding="utf-8")
    for required_token in (
        "incremental_strategy='merge'",
        "is_incremental()",
        "QUALIFY ROW_NUMBER()",
        "CREATE OR REPLACE DYNAMIC TABLE",
        "TARGET_LAG",
    ):
        assert required_token in sql_text, f"Missing SQL contract token: {required_token}"


def verify_boundary_inputs() -> None:
    malformed_rows = [
        {
            "order_id": "ORD-NONE-QTY",
            "customer_id": "C-10",
            "status": "paid",
            "quantity": None,
            "unit_price": 25.0,
            "currency": "USD",
            "updated_at": "2026-06-01T12:00:00Z",
            "ingestion_seq": 1,
        },
        {
            "order_id": "ORD-STR-QTY",
            "customer_id": "C-11",
            "status": "paid",
            "quantity": "abc",
            "unit_price": 25.0,
            "currency": "USD",
            "updated_at": "2026-06-01T12:01:00Z",
            "ingestion_seq": 2,
        },
        {
            "order_id": "ORD-NAN-PRICE",
            "customer_id": "C-12",
            "status": "paid",
            "quantity": 2,
            "unit_price": float("nan"),
            "currency": "USD",
            "updated_at": "2026-06-01T12:02:00Z",
            "ingestion_seq": 3,
        },
        {
            "order_id": "ORD-INF-PRICE",
            "customer_id": "C-13",
            "status": "paid",
            "quantity": 2,
            "unit_price": float("inf"),
            "currency": "USD",
            "updated_at": "2026-06-01T12:03:00Z",
            "ingestion_seq": 4,
        },
        {
            "order_id": "ORD-BOOL-QTY",
            "customer_id": "C-14",
            "status": "paid",
            "quantity": True,
            "unit_price": 10.0,
            "currency": "USD",
            "updated_at": "2026-06-01T12:04:00Z",
            "ingestion_seq": 5,
        },
        {
            "order_id": "ORD-GOOD",
            "customer_id": "C-15",
            "status": "paid",
            "quantity": 3,
            "unit_price": 10.0,
            "currency": "USD",
            "updated_at": "2026-06-01T12:05:00Z",
            "ingestion_seq": 6,
        },
    ]

    res = normalize_and_deduplicate_orders(malformed_rows)
    assert len(res.valid_records) == 1
    assert res.valid_records[0]["order_id"] == "ORD-GOOD"
    assert len(res.quarantined_records) == 5
    reasons = {r["order_id"]: r["quarantine_reason"] for r in res.quarantined_records}
    assert reasons["ORD-NONE-QTY"] == "invalid_numeric_fields"
    assert reasons["ORD-STR-QTY"] == "invalid_numeric_fields"
    assert reasons["ORD-NAN-PRICE"] == "non_positive_or_non_finite_values"
    assert reasons["ORD-INF-PRICE"] == "non_positive_or_non_finite_values"
    assert reasons["ORD-BOOL-QTY"] == "invalid_numeric_fields"

    bad_cost_calls = [
        ("4XL", float("nan"), 10, {}),
        ("4XL", float("inf"), 10, {}),
        ("4XL", 60.0, 10, {"credit_price_usd": float("nan")}),
        ("4XL", 60.0, 10, {"credit_price_usd": -1.0}),
        ("4XL", 60.0, 10, {"auto_suspend_seconds": float("inf")}),
        ("4XL", 60.0, 10, {"clusters": 0}),
    ]
    for size, active, runs, kwargs in bad_cost_calls:
        raised = False
        try:
            estimate_warehouse_cost(size, active, runs, **kwargs)
        except ValueError:
            raised = True
        assert raised, f"Expected ValueError for {(size, active, runs, kwargs)}"


def main() -> int:
    verify_pipeline()
    verify_finops_and_sql_spec()
    verify_boundary_inputs()
    print("✓ Snowpark Python + dbt-Snowflake lab verification passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
