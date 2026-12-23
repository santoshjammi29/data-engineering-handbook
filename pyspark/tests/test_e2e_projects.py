"""Tests for E2E PySpark reference projects (CDC Bronze->Gold & Skew Salting)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

LABS = Path(__file__).resolve().parent.parent / "labs"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


cdc = _load("cdc_pipeline", LABS / "e2e_streaming_cdc_bronze_gold" / "cdc_pipeline.py")
skew = _load("skew_benchmark", LABS / "e2e_skew_salting_benchmark" / "skew_benchmark.py")


def test_cdc_replay_is_order_invariant_and_handles_tombstones() -> None:
    events = [
        cdc.CdcEvent("A", "2026-12-23T10:00:00Z", 1, "UPSERT", "NEW"),
        cdc.CdcEvent("A", "2026-12-23T10:01:00Z", 2, "UPSERT", "PAID"),
        cdc.CdcEvent("B", "2026-12-23T10:00:00Z", 1, "UPSERT", "HELD"),
        cdc.CdcEvent("B", "2026-12-23T10:02:00Z", 2, "DELETE", None),
        cdc.CdcEvent("", "2026-12-23T10:03:00Z", 1, "UPSERT", "BAD"),
    ]
    active_fwd, dlq_fwd = cdc.apply_cdc_replay(events)
    active_rev, dlq_rev = cdc.apply_cdc_replay(list(reversed(events)))

    assert active_fwd == {"A": "PAID"}
    assert active_rev == active_fwd
    assert len(dlq_fwd) == 1 and len(dlq_rev) == 1


def test_skew_imbalance_and_deterministic_salting() -> None:
    assert skew.partition_imbalance_ratio([10, 10, 10, 10, 100]) == 10.0
    assert skew.partition_imbalance_ratio([10, 12, 11, 10]) < 5.0

    buckets = {skew.salt_skewed_key("NULL", f"row-{i}", salt_buckets=8) for i in range(200)}
    assert len(buckets) == 8
    assert skew.salt_skewed_key("NULL", "row-42", 8) == skew.salt_skewed_key("NULL", "row-42", 8)
