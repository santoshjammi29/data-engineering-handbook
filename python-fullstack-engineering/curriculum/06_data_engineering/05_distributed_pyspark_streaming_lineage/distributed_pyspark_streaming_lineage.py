"""Level 06, Module 05: Distributed PySpark, Streaming Checkpoints & OpenLineage."""

from __future__ import annotations

from collections import Counter
from datetime import UTC, date, datetime, timedelta
from typing import Any


def example_skew_detection_and_salting() -> dict[str, Any]:
    """Detect a hot partition key and apply deterministic N-bucket salting."""
    keys = ["HOT_MERCHANT"] * 80 + [f"MERCH_{i}" for i in range(20)]
    raw_counts = Counter(keys)
    max_share = max(raw_counts.values()) / len(keys)
    assert max_share >= 0.80

    salt_buckets = 4
    salted_keys = [
        f"{k}_{idx % salt_buckets}" if k == "HOT_MERCHANT" else f"{k}_0"
        for idx, k in enumerate(keys)
    ]
    salted_counts = Counter(salted_keys)
    salted_max_share = max(salted_counts.values()) / len(salted_keys)
    assert salted_max_share == 0.20
    return {"raw_max_share": max_share, "salted_max_share": salted_max_share}


def example_broadcast_vs_sort_merge_join_planner() -> dict[str, str]:
    """Select Broadcast Hash Join (BHJ) vs Sort-Merge Join (SMJ) by dimension footprint."""
    broadcast_threshold_mb = 64
    joins = [
        {"name": "txns_x_currency_dim", "right_table_mb": 2},
        {"name": "txns_x_customer_ledger", "right_table_mb": 4200},
    ]
    plans = {
        j["name"]: ("BROADCAST_HASH_JOIN" if j["right_table_mb"] <= broadcast_threshold_mb else "SORT_MERGE_JOIN")
        for j in joins
    }
    assert plans["txns_x_currency_dim"] == "BROADCAST_HASH_JOIN"
    assert plans["txns_x_customer_ledger"] == "SORT_MERGE_JOIN"
    return plans


def example_streaming_watermark_late_data_router() -> dict[str, Any]:
    """Simulate Structured Streaming watermark advancement and late-data side-output routing."""
    delay_threshold = timedelta(minutes=10)
    events = [
        {"offset": 1, "event_time": datetime(2026, 1, 15, 12, 0, tzinfo=UTC)},
        {"offset": 2, "event_time": datetime(2026, 1, 15, 12, 15, tzinfo=UTC)},
        {"offset": 3, "event_time": datetime(2026, 1, 15, 11, 55, tzinfo=UTC)},  # late!
    ]
    max_event_time = events[0]["event_time"]
    accepted: list[int] = []
    late_side_output: list[int] = []
    checkpoint_offset = 0

    for ev in events:
        et = ev["event_time"]
        watermark = max_event_time - delay_threshold
        if et < watermark:
            late_side_output.append(int(ev["offset"]))
        else:
            accepted.append(int(ev["offset"]))
            if et > max_event_time:
                max_event_time = et
        checkpoint_offset = int(ev["offset"])

    assert accepted == [1, 2]
    assert late_side_output == [3]
    assert checkpoint_offset == 3
    return {"accepted": accepted, "late_side_output": late_side_output, "checkpoint_offset": checkpoint_offset}


def example_idempotent_backfill_window_planner() -> list[dict[str, str]]:
    """Generate idempotent daily replaceWhere backfill partitions for a date range."""
    start = date(2026, 1, 10)
    days = 4
    windows = [
        {
            "business_date": (start + timedelta(days=i)).isoformat(),
            "replace_where": f"business_date = '{(start + timedelta(days=i)).isoformat()}'",
        }
        for i in range(days)
    ]
    assert len(windows) == 4
    assert windows[0]["business_date"] == "2026-01-10"
    assert windows[-1]["business_date"] == "2026-01-13"
    return windows


def example_openlineage_run_event_emitter() -> dict[str, Any]:
    """Emit a structured OpenLineage COMPLETE RunEvent for Bronze -> Silver lineage."""
    event = {
        "eventType": "COMPLETE",
        "eventTime": datetime.now(UTC).isoformat(),
        "run": {"runId": "00000000-0000-0000-0000-000000000101"},
        "job": {"namespace": "banking-lakehouse", "name": "silver_ledger_merge"},
        "inputs": [{"namespace": "abfss://bronze@storage.example.com", "name": "core_ledger_raw"}],
        "outputs": [{"namespace": "unity://prod_catalog", "name": "silver.ledger_posted"}],
        "producer": "https://github.com/santoshjammi29/data-engineering-handbook",
    }
    assert event["eventType"] == "COMPLETE"
    assert len(event["inputs"]) == 1 and len(event["outputs"]) == 1
    return event


def run_all() -> dict[str, Any]:
    return {
        "skew_detection_and_salting": example_skew_detection_and_salting(),
        "broadcast_vs_sort_merge_join_planner": example_broadcast_vs_sort_merge_join_planner(),
        "streaming_watermark_late_data_router": example_streaming_watermark_late_data_router(),
        "idempotent_backfill_window_planner": example_idempotent_backfill_window_planner(),
        "openlineage_run_event_emitter": example_openlineage_run_event_emitter(),
    }


if __name__ == "__main__":
    results = run_all()
    print(f"Executed {len(results)} examples successfully.")
