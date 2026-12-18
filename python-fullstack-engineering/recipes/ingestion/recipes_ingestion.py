"""Data Ingestion Recipes (22 runnable batch/API/file/CDC ingestion recipes)."""

from __future__ import annotations

import csv
import gzip
import hashlib
import io
import json
from datetime import UTC, date, datetime
from decimal import Decimal
from typing import Any


def recipe_csv_schema_header_check() -> dict[str, Any]:
    required = {"txn_id", "amount", "currency"}
    header = {"txn_id", "amount", "currency", "ts"}
    return {"valid": required.issubset(header)}


def recipe_ndjson_streaming_reader() -> dict[str, Any]:
    raw = '{"id":"1","amt":"10.00"}\n{"id":"2","amt":"25.00"}\n'
    rows = [json.loads(line) for line in raw.splitlines() if line.strip()]
    return {"count": len(rows)}


def recipe_gzip_compressed_payload_read() -> dict[str, Any]:
    blob = gzip.compress(b"id,amt\n1,50.00\n")
    text = gzip.decompress(blob).decode("utf-8")
    return {"rows": len(list(csv.DictReader(io.StringIO(text))))}


def recipe_file_sha256_manifest_checksum() -> dict[str, Any]:
    payload = b"txn_id,amount\nT1,100.00\n"
    digest = hashlib.sha256(payload).hexdigest()
    return {"sha256_len": len(digest), "prefix": digest[:12]}


def recipe_watermark_incremental_extract() -> dict[str, Any]:
    last_wm = 100
    incoming = [{"id": 1, "ts": 95}, {"id": 2, "ts": 105}, {"id": 3, "ts": 120}]
    delta = [r for r in incoming if r["ts"] > last_wm]
    return {"delta_count": len(delta), "new_watermark": max(r["ts"] for r in delta)}


def recipe_cdc_operation_router() -> dict[str, Any]:
    events = [{"op": "c", "id": 1}, {"op": "u", "id": 1}, {"op": "d", "id": 2}]
    counts = {op: sum(1 for e in events if e["op"] == op) for op in ("c", "u", "d")}
    return {"counts": counts}


def recipe_paginated_api_harvester() -> dict[str, Any]:
    pages = {1: [{"id": "A"}, {"id": "B"}], 2: [{"id": "C"}]}
    collected = []
    page = 1
    while page in pages:
        collected.extend(pages[page])
        page += 1
    return {"total": len(collected)}


def recipe_fixed_width_mainframe_parser() -> dict[str, Any]:
    line = "ACC001000012500GBP"
    rec = {"account": line[0:6], "cents": int(line[6:15]), "currency": line[15:18]}
    return rec


def recipe_schema_drift_column_detector() -> dict[str, Any]:
    expected = {"id", "amount", "currency"}
    actual = {"id", "amount", "currency", "merchant_mcc"}
    return {"added": sorted(actual - expected), "missing": sorted(expected - actual)}


def recipe_dead_letter_envelope_builder() -> dict[str, Any]:
    dlq = {"raw": "bad,row", "reason": "PARSE_ERROR", "ingested_at": datetime.now(UTC).isoformat()}
    return {"has_reason": bool(dlq["reason"])}


def recipe_dedup_batch_by_business_key() -> dict[str, Any]:
    rows = [{"id": "T1", "v": 1}, {"id": "T1", "v": 2}, {"id": "T2", "v": 1}]
    dedup = {r["id"]: r for r in rows}
    return {"unique_count": len(dedup), "t1_ver": dedup["T1"]["v"]}


def recipe_partition_path_generator() -> dict[str, Any]:
    bdate = date(2026, 4, 15)
    path = f"bronze/payments/year={bdate.year}/month={bdate.month:02d}/day={bdate.day:02d}/part-000.parquet"
    return {"path": path}


def recipe_rate_limited_batch_slicer() -> dict[str, Any]:
    items = list(range(10))
    slices = [items[i : i + 4] for i in range(0, len(items), 4)]
    return {"slice_count": len(slices)}


def recipe_encoding_bom_stripper() -> dict[str, Any]:
    raw = "\ufefftxn_id,amount\nT1,10.00"
    cleaned = raw.lstrip("\ufeff")
    return {"starts_clean": cleaned.startswith("txn_id")}


def recipe_control_trailer_row_verifier() -> dict[str, Any]:
    data_rows = [Decimal("10.00"), Decimal("20.50")]
    trailer = {"count": 2, "sum": Decimal("30.50")}
    ok = len(data_rows) == trailer["count"] and sum(data_rows, Decimal("0.00")) == trailer["sum"]
    return {"trailer_valid": ok}


def recipe_sftp_filename_date_extractor() -> dict[str, Any]:
    fname = "core_ledger_20260415_01.csv"
    dt = fname.split("_")[2]
    return {"business_date": f"{dt[:4]}-{dt[4:6]}-{dt[6:8]}"}


def recipe_idempotent_file_registry_check() -> dict[str, Any]:
    processed_hashes = {"abc123"}
    incoming = "abc123"
    return {"skip_duplicate": incoming in processed_hashes}


def recipe_backfill_date_range_generator() -> dict[str, Any]:
    start = date(2026, 4, 1)
    days = [(start.replace(day=start.day + i)).isoformat() for i in range(5)]
    return {"days": len(days)}


def recipe_webhook_batch_normalizer() -> dict[str, Any]:
    raw = {"event_id": "E1", "Amount": "42.00", "Currency": "gbp"}
    norm = {"event_id": raw["event_id"], "amount": str(Decimal(raw["Amount"])), "currency": raw["Currency"].upper()}
    return norm


def recipe_null_sentinel_cleaner() -> dict[str, Any]:
    sentinels = {"", "NULL", "N/A", "null"}
    vals = ["100.00", "N/A", "NULL", "50.00"]
    cleaned = [None if v in sentinels else v for v in vals]
    return {"nulls": cleaned.count(None)}


def recipe_multifile_manifest_validator() -> dict[str, Any]:
    manifest = {"files": ["p1.parquet", "p2.parquet"], "expected_count": 2}
    return {"complete": len(manifest["files"]) == manifest["expected_count"]}


def recipe_bronze_metadata_enrichment() -> dict[str, Any]:
    row = {"txn_id": "T1", "amount": "15.00"}
    enriched = {**row, "_source": "core_api", "_ingested_utc": datetime.now(UTC).isoformat()}
    return {"has_lineage": "_source" in enriched and "_ingested_utc" in enriched}
