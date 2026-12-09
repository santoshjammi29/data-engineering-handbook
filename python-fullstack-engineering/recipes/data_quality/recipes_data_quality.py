"""Data Quality & Governance Recipes (22 runnable DQ/contract/profiling recipes)."""

from __future__ import annotations

import re
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import Any


def recipe_not_null_completeness_check() -> dict[str, Any]:
    rows = [{"id": "1", "acct": "A1"}, {"id": "2", "acct": None}]
    nulls = sum(1 for r in rows if r["acct"] is None)
    return {"completeness": (len(rows) - nulls) / len(rows)}


def recipe_uniqueness_primary_key_check() -> dict[str, Any]:
    ids = ["T1", "T2", "T2", "T3"]
    return {"unique": len(ids) == len(set(ids)), "duplicates": len(ids) - len(set(ids))}


def recipe_accepted_values_currency_check() -> dict[str, Any]:
    allowed = {"USD", "EUR", "GBP"}
    vals = ["USD", "GBP", "XXX"]
    bad = [v for v in vals if v not in allowed]
    return {"invalid": bad}


def recipe_range_bounds_amount_check() -> dict[str, Any]:
    vals = [Decimal("10.00"), Decimal("500.00"), Decimal("-1.00")]
    violations = [str(v) for v in vals if v <= Decimal("0.00")]
    return {"violations": violations}


def recipe_referential_integrity_check() -> dict[str, Any]:
    dim_accts = {"A1", "A2"}
    fact_accts = ["A1", "A3"]
    orphans = [a for a in fact_accts if a not in dim_accts]
    return {"orphans": orphans}


def recipe_freshness_sla_check() -> dict[str, Any]:
    now = datetime.now(UTC)
    latest = now - timedelta(minutes=25)
    age_min = (now - latest).total_seconds() / 60
    return {"fresh": age_min <= 60}


def recipe_volume_anomaly_band_check() -> dict[str, Any]:
    baseline, actual = 1000, 1080
    pct_diff = abs(actual - baseline) / baseline
    return {"within_band": pct_diff <= 0.20}


def recipe_schema_contract_types_check() -> dict[str, Any]:
    contract = {"txn_id": str, "amount_cents": int}
    row = {"txn_id": "T1", "amount_cents": 500}
    ok = all(isinstance(row.get(k), t) for k, t in contract.items())
    return {"contract_valid": ok}


def recipe_regex_email_format_check() -> dict[str, Any]:
    pat = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    return {"ok": bool(pat.match("ops@example.com")), "bad": bool(pat.match("invalid-email"))}


def recipe_cross_column_date_order_check() -> dict[str, Any]:
    trade, settle = "2026-04-01", "2026-04-03"
    return {"valid_order": settle >= trade}


def recipe_control_total_parity_check() -> dict[str, Any]:
    src = sum((Decimal("10.00"), Decimal("20.00")), Decimal("0.00"))
    dst = sum((Decimal("30.00"),), Decimal("0.00"))
    return {"parity_ok": src == dst}


def recipe_quarantine_splitter() -> dict[str, Any]:
    rows = [{"id": "1", "amt": 10}, {"id": "2", "amt": -5}]
    good = [r for r in rows if r["amt"] > 0]
    bad = [r for r in rows if r["amt"] <= 0]
    return {"good": len(good), "bad": len(bad)}


def recipe_dq_scorecard_weighted() -> dict[str, Any]:
    scores = {"completeness": 1.0, "uniqueness": 0.98, "validity": 0.99}
    avg = round(sum(scores.values()) / len(scores), 4)
    return {"score": avg, "passes": avg >= 0.95}


def recipe_null_spike_drift_detector() -> dict[str, Any]:
    prev_null_pct, curr_null_pct = 0.01, 0.12
    return {"spike_detected": (curr_null_pct - prev_null_pct) > 0.05}


def recipe_enum_cardinality_guard() -> dict[str, Any]:
    observed = {"OPEN", "CLOSED", "FROZEN"}
    return {"cardinality_ok": len(observed) <= 5}


def recipe_pii_column_tag_scanner() -> dict[str, Any]:
    cols = ["txn_id", "customer_email", "iban", "amount"]
    pii = [c for c in cols if any(k in c for k in ("email", "iban", "ssn", "pan"))]
    return {"pii_columns": pii}


def recipe_duplicate_key_sample_collector() -> dict[str, Any]:
    keys = ["K1", "K2", "K1", "K3", "K2"]
    seen: set[str] = set()
    dups: set[str] = set()
    for k in keys:
        if k in seen:
            dups.add(k)
        seen.add(k)
    return {"duplicate_keys": sorted(dups)}


def recipe_numeric_precision_scale_check() -> dict[str, Any]:
    val = Decimal("123.45")
    exp = val.as_tuple().exponent
    return {"scale_ok": isinstance(exp, int) and abs(exp) <= 2}


def recipe_monotonically_increasing_seq_check() -> dict[str, Any]:
    seqs = [10, 11, 12, 13]
    ok = all(b > a for a, b in zip(seqs, seqs[1:], strict=False))
    return {"monotonic": ok}


def recipe_string_whitespace_hygiene_check() -> dict[str, Any]:
    vals = ["ACC-1", " ACC-2 "]
    dirty = [v for v in vals if v != v.strip()]
    return {"dirty_count": len(dirty)}


def recipe_lineage_metadata_completeness() -> dict[str, Any]:
    row = {"_batch_id": "B1", "_ingested_utc": "2026-04-01T00:00:00+00:00"}
    return {"complete": "_batch_id" in row and "_ingested_utc" in row}


def recipe_dq_gate_severity_router() -> dict[str, Any]:
    failures = [{"rule": "pk_unique", "severity": "CRITICAL"}]
    block = any(f["severity"] == "CRITICAL" for f in failures)
    return {"block_pipeline": block}
