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


def test_cdc_equal_key_upsert_vs_delete_conflict_is_order_invariant() -> None:
    """Regression test for P0 CDC defect: equal (event_ts, seq) UPSERT vs DELETE."""
    ev_upsert = cdc.CdcEvent("P1", "2026-12-01T00:00:00Z", 5, "UPSERT", "PAID")
    ev_delete = cdc.CdcEvent("P1", "2026-12-01T00:00:00Z", 5, "DELETE", None)

    active_ab, q_ab = cdc.apply_cdc_replay([ev_upsert, ev_delete])
    active_ba, q_ba = cdc.apply_cdc_replay([ev_delete, ev_upsert])

    assert active_ab == {}
    assert active_ba == {}
    assert q_ab == q_ba
    assert len(q_ab) == 2
    assert {e.op for e in q_ab} == {"UPSERT", "DELETE"}


def test_cdc_equal_key_duplicates_are_idempotent() -> None:
    ev1 = cdc.CdcEvent("P1", "2026-12-01T00:00:00Z", 5, "UPSERT", "PAID")
    ev2 = cdc.CdcEvent("P1", "2026-12-01T00:00:00Z", 5, "UPSERT", "PAID")

    active, quarantine = cdc.apply_cdc_replay([ev1, ev2])
    assert active == {"P1": "PAID"}
    assert quarantine == []


def test_cdc_equal_key_conflicting_upserts_and_resolution_by_newer_key() -> None:
    import itertools

    ev_a = cdc.CdcEvent("P1", "2026-12-01T00:00:00Z", 5, "UPSERT", "PAID")
    ev_b = cdc.CdcEvent("P1", "2026-12-01T00:00:00Z", 5, "UPSERT", "REVERSED")
    ev_c = cdc.CdcEvent("P1", "2026-12-01T00:01:00Z", 6, "UPSERT", "SETTLED")

    # Without newer event: quarantined across all permutations
    for perm in itertools.permutations([ev_a, ev_b, ev_a]):
        active, q = cdc.apply_cdc_replay(list(perm))
        assert active == {}
        assert len(q) == 2

    # With strictly newer event: conflict is resolved across all permutations
    for perm in itertools.permutations([ev_a, ev_b, ev_c]):
        active, q = cdc.apply_cdc_replay(list(perm))
        assert active == {"P1": "SETTLED"}
        assert q == []


def test_cdc_timezone_normalization_and_invalid_events() -> None:
    ev_utc = cdc.CdcEvent("P1", "2026-12-01T00:00:00Z", 5, "UPSERT", "PAID")
    ev_ist_conflict = cdc.CdcEvent("P1", "2026-12-01T05:30:00+05:30", 5, "DELETE", None)
    ev_bad_ts = cdc.CdcEvent("P2", "not-a-timestamp", 1, "UPSERT", "PAID")
    ev_null_upsert = cdc.CdcEvent("P3", "2026-12-01T00:00:00Z", 1, "UPSERT", None)

    active, q = cdc.apply_cdc_replay([ev_utc, ev_ist_conflict, ev_bad_ts, ev_null_upsert])
    assert active == {}
    assert len(q) == 4


def test_cdc_rejects_whitespace_entity_id_bool_seq_and_normalizes_lowercase_z() -> None:
    ev_ws = cdc.CdcEvent("   ", "2026-12-01T00:00:00Z", 1, "UPSERT", "PAID")
    ev_bool_seq = cdc.CdcEvent("P1", "2026-12-01T00:00:00Z", True, "UPSERT", "PAID")
    ev_lower_z = cdc.CdcEvent("P2", "2026-12-01T00:00:00z", 2, "UPSERT", "SETTLED")

    active, q = cdc.apply_cdc_replay([ev_ws, ev_bool_seq, ev_lower_z])
    assert active == {"P2": "SETTLED"}
    assert q == [ev_ws, ev_bool_seq]


def test_cdc_cross_microbatch_replay_and_late_update_suppression() -> None:
    batch1 = [
        cdc.CdcEvent("P1", "2026-12-01T00:01:00Z", 1, "UPSERT", "CREATED"),
        cdc.CdcEvent("P2", "2026-12-01T00:02:00Z", 2, "UPSERT", "PAID"),
        cdc.CdcEvent("P2", "2026-12-01T00:03:00Z", 3, "DELETE", None),
    ]
    # Batch 2 contains a late update for deleted P2 plus a replay of batch 1
    batch2 = [
        cdc.CdcEvent("P2", "2026-12-01T00:02:30Z", 10, "UPSERT", "RESURRECTED"),
        cdc.CdcEvent("P1", "2026-12-01T00:01:00Z", 1, "UPSERT", "CREATED"),
    ]

    active_b1, q_b1 = cdc.apply_cdc_replay(batch1)
    assert active_b1 == {"P1": "CREATED"}
    assert q_b1 == []

    # Replaying accumulated batches in either order suppresses P2 resurrection
    active_fwd, q_fwd = cdc.apply_cdc_replay(batch1 + batch2)
    active_rev, q_rev = cdc.apply_cdc_replay(batch2 + batch1)
    assert active_fwd == {"P1": "CREATED"}
    assert active_rev == {"P1": "CREATED"}
    assert q_fwd == []
    assert q_rev == []
