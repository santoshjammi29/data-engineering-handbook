"""Level 06, Module 02: File Formats & Metadata-Driven Ingestion."""

from __future__ import annotations

import hashlib
import json
import tempfile
from pathlib import Path
from typing import Any

import pyarrow as pa
import pyarrow.parquet as pq


def example_csv_and_json_strict_ingestion() -> dict[str, int]:
    """Ingest NDJSON records with strict required-field validation."""
    ndjson = (
        '{"tx_id": "TX-1", "account_id": "ACC-1", "amount_minor": 5000}\n'
        '{"tx_id": "TX-2", "account_id": "ACC-2", "amount_minor": 12500}\n'
    )
    required = {"tx_id", "account_id", "amount_minor"}
    valid_rows = []
    for line in ndjson.strip().splitlines():
        rec = json.loads(line)
        assert required <= set(rec.keys())
        valid_rows.append(rec)
    assert len(valid_rows) == 2
    return {"ingested_rows": len(valid_rows)}


def example_parquet_zstd_projection_and_filter() -> dict[str, Any]:
    """Write ZSTD-compressed Parquet and read back with column projection & predicate pushdown."""
    table = pa.table(
        {
            "tx_id": ["TX-1", "TX-2", "TX-3"],
            "currency": ["GBP", "EUR", "GBP"],
            "amount_minor": [10000, 25000, 30000],
        }
    )
    with tempfile.TemporaryDirectory() as tmpdir:
        out_path = Path(tmpdir) / "ledger.parquet"
        pq.write_table(table, out_path, compression="zstd")
        filtered = pq.read_table(
            out_path,
            columns=["tx_id", "amount_minor"],
            filters=[("currency", "=", "GBP")],
        )
        assert filtered.column_names == ["tx_id", "amount_minor"]
        assert filtered.num_rows == 2
        return {"projected_columns": filtered.column_names, "filtered_rows": filtered.num_rows}


def example_avro_vs_parquet_vs_delta_matrix() -> dict[str, dict[str, Any]]:
    """Compare Avro, Parquet, and Delta Lake across engineering dimensions."""
    formats = {
        "avro": {"layout": "row", "acid": False, "best_for": "Kafka streaming & schema-registry events"},
        "parquet": {"layout": "columnar", "acid": False, "best_for": "immutable analytical snapshots & predicate pushdown"},
        "delta": {"layout": "columnar_plus_tx_log", "acid": True, "best_for": "lakehouse Bronze/Silver/Gold MERGE & time travel"},
    }
    assert formats["delta"]["acid"] is True
    return formats


def example_paginated_api_and_sftp_ingestor() -> dict[str, Any]:
    """Simulate paginated REST ingestion plus SFTP SHA-256 manifest verification."""
    pages = {
        1: {"items": [{"id": "A1"}, {"id": "A2"}], "next_page": 2},
        2: {"items": [{"id": "A3"}], "next_page": None},
    }
    collected: list[dict[str, str]] = []
    page: int | None = 1
    while page is not None:
        resp = pages[page]
        collected.extend(resp["items"])
        page = resp["next_page"]

    sftp_bytes = b"ACC-1,GBP,100.00\n"
    expected_sha256 = hashlib.sha256(sftp_bytes).hexdigest()
    actual_sha256 = hashlib.sha256(sftp_bytes).hexdigest()
    assert len(collected) == 3
    assert actual_sha256 == expected_sha256
    return {"api_records": len(collected), "sftp_checksum_ok": True}


def example_metadata_driven_ingestion_runner() -> list[dict[str, str]]:
    """Execute a metadata-driven ingestion spec across heterogeneous sources."""
    catalog = [
        {"source_id": "core_ledger_pg", "kind": "rdbms", "target_bronze": "bronze.core_ledger", "mode": "incremental"},
        {"source_id": "fx_rates_api", "kind": "rest_api", "target_bronze": "bronze.fx_rates", "mode": "full_snapshot"},
        {"source_id": "swift_sftp", "kind": "sftp_csv", "target_bronze": "bronze.swift_mt103", "mode": "append"},
    ]
    execution_plan = [
        {"source_id": entry["source_id"], "status": "PLANNED", "target": entry["target_bronze"]}
        for entry in catalog
    ]
    assert len(execution_plan) == 3
    return execution_plan


def run_all() -> dict[str, Any]:
    return {
        "csv_and_json_strict_ingestion": example_csv_and_json_strict_ingestion(),
        "parquet_zstd_projection_and_filter": example_parquet_zstd_projection_and_filter(),
        "avro_vs_parquet_vs_delta_matrix": example_avro_vs_parquet_vs_delta_matrix(),
        "paginated_api_and_sftp_ingestor": example_paginated_api_and_sftp_ingestor(),
        "metadata_driven_ingestion_runner": example_metadata_driven_ingestion_runner(),
    }


if __name__ == "__main__":
    results = run_all()
    print(f"Executed {len(results)} examples successfully.")
