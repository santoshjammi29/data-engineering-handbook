"""Streaming & Event-Driven Recipes (22 runnable Kafka/window/watermark/DLQ patterns)."""

from __future__ import annotations

import hashlib
from collections import defaultdict, deque
from decimal import Decimal
from typing import Any


def recipe_partition_key_consistent_hash() -> dict[str, Any]:
    partitions = 12
    digest = int(hashlib.md5(b"ACC-1001", usedforsecurity=False).hexdigest(), 16)
    return {"partition": digest % partitions}


def recipe_tumbling_window_aggregator() -> dict[str, Any]:
    events = [(5, 10), (15, 20), (65, 30)]  # (sec, amt)
    windows: defaultdict[int, int] = defaultdict(int)
    for ts, amt in events:
        windows[ts // 60] += amt
    return {"windows": dict(windows)}


def recipe_sliding_window_velocity_check() -> dict[str, Any]:
    timestamps = [10, 20, 25, 29, 95]
    window_sec = 30
    dq: deque[int] = deque()
    max_burst = 0
    for ts in timestamps:
        dq.append(ts)
        while dq and ts - dq[0] > window_sec:
            dq.popleft()
        max_burst = max(max_burst, len(dq))
    return {"max_burst": max_burst}


def recipe_watermark_late_event_dropper() -> dict[str, Any]:
    watermark = 100
    allowed_lateness = 10
    events = [105, 95, 80]
    accepted = [e for e in events if e >= watermark - allowed_lateness]
    dropped = [e for e in events if e < watermark - allowed_lateness]
    return {"accepted": accepted, "dropped": dropped}


def recipe_idempotent_offset_dedup() -> dict[str, Any]:
    seen: set[str] = set()
    applied = []
    for eid in ("E1", "E2", "E1", "E3"):
        if eid not in seen:
            seen.add(eid)
            applied.append(eid)
    return {"applied": applied}


def recipe_dead_letter_topic_router() -> dict[str, Any]:
    msgs = [{"id": "1", "valid": True}, {"id": "2", "valid": False}]
    main = [m for m in msgs if m["valid"]]
    dlq = [m for m in msgs if not m["valid"]]
    return {"main": len(main), "dlq": len(dlq)}


def recipe_session_window_merger() -> dict[str, Any]:
    times = [0, 5, 12, 50, 55]
    gap = 15
    sessions: list[list[int]] = []
    for t in times:
        if not sessions or t - sessions[-1][-1] > gap:
            sessions.append([t])
        else:
            sessions[-1].append(t)
    return {"session_count": len(sessions)}


def recipe_backpressure_bounded_buffer() -> dict[str, Any]:
    buf: deque[int] = deque(maxlen=3)
    for i in range(5):
        buf.append(i)
    return {"buffered": list(buf)}


def recipe_event_envelope_schema() -> dict[str, Any]:
    env = {"event_id": "E1", "schema_version": "1.0", "partition_key": "ACC-1", "payload": {"amt": "50.00"}}
    return {"valid": all(k in env for k in ("event_id", "schema_version", "payload"))}


def recipe_out_of_order_sequence_guard() -> dict[str, Any]:
    seqs = [1, 3, 2, 4]
    applied = []
    high = 0
    for s in seqs:
        if s > high:
            high = s
            applied.append(s)
    return {"applied": applied}


def recipe_consumer_lag_calculator() -> dict[str, Any]:
    end_offsets = {0: 1000, 1: 850}
    committed = {0: 990, 1: 800}
    total_lag = sum(end_offsets[p] - committed[p] for p in end_offsets)
    return {"total_lag": total_lag}


def recipe_microbatch_flush_trigger() -> dict[str, Any]:
    batch_size = 3
    events = list(range(7))
    flushes = [events[i : i + batch_size] for i in range(0, len(events), batch_size)]
    return {"flush_count": len(flushes)}


def recipe_stream_enrichment_dimension_lookup() -> dict[str, Any]:
    dim = {"ACC-1": "RETAIL", "ACC-2": "CORPORATE"}
    ev = {"acct": "ACC-2", "amt": "500.00"}
    return {**ev, "segment": dim.get(ev["acct"], "UNKNOWN")}


def recipe_fraud_velocity_amount_alert() -> dict[str, Any]:
    txns = [Decimal("4000.00"), Decimal("4500.00"), Decimal("3000.00")]
    total = sum(txns, Decimal("0.00"))
    return {"alert": total > Decimal("10000.00"), "total": str(total)}


def recipe_compacted_topic_latest_state() -> dict[str, Any]:
    log = [("K1", "OPEN"), ("K2", "OPEN"), ("K1", "CLOSED")]
    compacted = dict(log)
    return {"state": compacted}


def recipe_tombstone_delete_handler() -> dict[str, Any]:
    state = {"K1": "ACTIVE", "K2": "ACTIVE"}
    for k, v in [("K1", None)]:
        if v is None:
            state.pop(k, None)
    return {"remaining": list(state.keys())}


def recipe_poison_pill_retry_budget() -> dict[str, Any]:
    max_retries = 3
    retries = 3
    action = "SEND_TO_DLQ" if retries >= max_retries else "RETRY"
    return {"action": action}


def recipe_checkpoint_offset_commit() -> dict[str, Any]:
    offsets = {0: 100, 1: 200}
    offsets[0] += 5
    return {"committed": offsets}


def recipe_schema_registry_version_check() -> dict[str, Any]:
    allowed = {1, 2}
    return {"compatible": 2 in allowed}


def recipe_cdc_heartbeat_monitor() -> dict[str, Any]:
    last_hb_age_sec = 45
    return {"healthy": last_hb_age_sec < 60}


def recipe_fanout_topic_dispatcher() -> dict[str, Any]:
    routes = {"PAYMENT": ["ledger", "fraud", "audit"]}
    return {"targets": routes["PAYMENT"]}


def recipe_exactly_once_sink_upsert() -> dict[str, Any]:
    sink: dict[str, Decimal] = {}
    for eid, amt in [("E1", Decimal("10.00")), ("E1", Decimal("10.00"))]:
        sink[eid] = amt
    return {"sum": str(sum(sink.values(), Decimal("0.00")))}
