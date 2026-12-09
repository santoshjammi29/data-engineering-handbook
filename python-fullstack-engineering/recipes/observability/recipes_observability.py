"""Observability & Reliability Recipes (22 runnable logging/metrics/SLO/tracing recipes)."""

from __future__ import annotations

import json
import time
from datetime import UTC, datetime
from typing import Any


def recipe_structured_json_log_event() -> dict[str, Any]:
    event = {"ts": datetime.now(UTC).isoformat(), "level": "INFO", "event": "batch_done", "rows": 500}
    raw = json.dumps(event)
    return {"valid_json": json.loads(raw)["rows"] == 500}


def recipe_w3c_traceparent_parser() -> dict[str, Any]:
    hdr = "00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01"
    ver, trace_id, span_id, flags = hdr.split("-")
    return {"version": ver, "trace_id_len": len(trace_id), "span_id_len": len(span_id), "sampled": flags == "01"}


def recipe_percentile_p95_latency() -> dict[str, Any]:
    latencies = sorted([12, 15, 18, 22, 25, 30, 35, 40, 80, 120])
    p95_idx = int(0.95 * (len(latencies) - 1))
    return {"p95_ms": latencies[p95_idx]}


def recipe_error_budget_burn_rate() -> dict[str, Any]:
    slo = 0.999
    allowed_err = 1.0 - slo
    observed_err = 0.005
    burn_rate = round(observed_err / allowed_err, 2)
    return {"burn_rate": burn_rate, "alert": burn_rate > 2.0}


def recipe_golden_signals_snapshot() -> dict[str, Any]:
    return {"latency_ms": 28, "traffic_rps": 140, "error_rate": 0.001, "saturation_pct": 62}


def recipe_prometheus_metric_line_format() -> dict[str, Any]:
    line = 'payments_settled_total{currency="GBP"} 42'
    return {"formatted": line}


def recipe_healthcheck_dependency_aggregator() -> dict[str, Any]:
    deps = {"postgres": "UP", "redis": "UP", "kafka": "UP"}
    overall = "HEALTHY" if all(v == "UP" for v in deps.values()) else "DEGRADED"
    return {"status": overall}


def recipe_log_pii_scrubbing_processor() -> dict[str, Any]:
    record = {"msg": "user=alice@example.com", "email": "alice@example.com"}
    scrubbed = {k: ("[REDACTED]" if "email" in k else v) for k, v in record.items()}
    return {"scrubbed_email": scrubbed["email"]}


def recipe_span_duration_stopwatch() -> dict[str, Any]:
    t0 = time.perf_counter()
    _ = sum(range(100))
    elapsed_ms = (time.perf_counter() - t0) * 1000
    return {"elapsed_ms_nonneg": elapsed_ms >= 0.0}


def recipe_alert_dedup_fingerprint() -> dict[str, Any]:
    import hashlib

    fp = hashlib.sha256(b"ledger-api|high-latency|eu-west").hexdigest()[:12]
    return {"fingerprint": fp}


def recipe_slo_availability_calculator() -> dict[str, Any]:
    good, total = 9995, 10000
    avail = round((good / total) * 100, 4)
    return {"availability_pct": avail}


def recipe_dead_letter_growth_alarm() -> dict[str, Any]:
    prev, curr = 5, 55
    return {"alarm": (curr - prev) > 25}


def recipe_cardinality_label_guard() -> dict[str, Any]:
    labels = {"service": "ledger", "status": "200"}
    forbidden = {"user_id", "request_id", "iban"}
    return {"safe_cardinality": not (set(labels) & forbidden)}


def recipe_histogram_bucket_classifier() -> dict[str, Any]:
    buckets = [10, 50, 100, 500]
    val = 75
    matched = [b for b in buckets if val <= b]
    return {"bucket_le": matched[0]}


def recipe_runbook_link_enrichment() -> dict[str, Any]:
    alert = {"name": "ReconBreak", "runbook": "runbooks/recon_break.md"}
    return {"has_runbook": alert["runbook"].endswith(".md")}


def recipe_pipeline_lineage_emitter() -> dict[str, Any]:
    event = {"job": "silver_txns", "inputs": ["bronze_txns"], "outputs": ["silver_txns"]}
    return {"edges": len(event["inputs"]) + len(event["outputs"])}


def recipe_memory_footprint_check() -> dict[str, Any]:
    import sys

    size = sys.getsizeof(list(range(100)))
    return {"bytes_positive": size > 0}


def recipe_uptime_downtime_budget_minutes() -> dict[str, Any]:
    minutes_per_month = 30 * 24 * 60
    allowed_down = round(minutes_per_month * (1 - 0.999), 2)
    return {"allowed_downtime_min": allowed_down}


def recipe_log_sampling_deterministic() -> dict[str, Any]:
    sample_rate = 0.1
    sampled = [i for i in range(100) if (i % 10) == 0]
    return {"rate": sample_rate, "count": len(sampled)}


def recipe_synthetic_canary_probe_result() -> dict[str, Any]:
    probe = {"endpoint": "/health", "status": 200, "latency_ms": 14}
    return {"ok": probe["status"] == 200 and probe["latency_ms"] < 100}


def recipe_incident_mttr_calculator() -> dict[str, Any]:
    durations_min = [15, 25, 20]
    return {"mttr_min": sum(durations_min) / len(durations_min)}


def recipe_audit_correlation_chain() -> dict[str, Any]:
    hops = ["api-gateway", "payment-svc", "ledger-worker"]
    return {"hop_count": len(hops), "origin": hops[0]}
