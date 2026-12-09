"""Level 01, Module 04: Files, CSV, JSON, XML & Pathlib.

Demonstrates pathlib operations, CSV DictReader/DictWriter, JSON/NDJSON
serialization with exact Decimals, XML ISO 20022-style parsing, streaming reads,
and atomic file replacement inside hermetic temporary directories.
"""

from __future__ import annotations

import csv
import json
import tempfile
import xml.etree.ElementTree as ET
from decimal import Decimal
from pathlib import Path


def example_pathlib_partition_layout() -> dict[str, object]:
    """Construct date-partitioned lakehouse paths cleanly with pathlib.Path."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "bronze" / "payments" / "business_date=2026-03-15"
        root.mkdir(parents=True, exist_ok=True)
        target = root / "batch_001.csv"
        target.write_text("txn_id,amount\nTXN-1,10.00\n", encoding="utf-8")

        info = {
            "exists": target.exists(),
            "stem": target.stem,
            "suffix": target.suffix,
            "parent_name": target.parent.name,
        }
        assert info == {
            "exists": True,
            "stem": "batch_001",
            "suffix": ".csv",
            "parent_name": "business_date=2026-03-15",
        }
        return info


def example_csv_settlement_roundtrip() -> dict[str, object]:
    """Write and read a synthetic CSV settlement batch with exact Decimal totals."""
    rows = [
        {"txn_id": "TXN-001", "account": "ACC-SYN-01", "ccy": "GBP", "amount": "125.50"},
        {"txn_id": "TXN-002", "account": "ACC-SYN-02", "ccy": "GBP", "amount": "74.50"},
    ]
    with tempfile.TemporaryDirectory() as tmp:
        csv_path = Path(tmp) / "settlement.csv"
        with csv_path.open("w", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=["txn_id", "account", "ccy", "amount"])
            writer.writeheader()
            writer.writerows(rows)

        total = Decimal("0.00")
        count = 0
        with csv_path.open("r", encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                total += Decimal(row["amount"])
                count += 1

    assert count == 2 and total == Decimal("200.00")
    return {"row_count": count, "control_total": str(total)}


def example_json_and_ndjson_decimal_safe() -> dict[str, object]:
    """Serialize Decimal ledger records safely as strings in NDJSON format."""
    events = [
        {"txn_id": "TXN-10", "amount": str(Decimal("49.99")), "ccy": "EUR"},
        {"txn_id": "TXN-11", "amount": str(Decimal("50.01")), "ccy": "EUR"},
    ]
    with tempfile.TemporaryDirectory() as tmp:
        ndjson_path = Path(tmp) / "events.ndjson"
        with ndjson_path.open("w", encoding="utf-8") as fh:
            for ev in events:
                fh.write(json.dumps(ev, sort_keys=True) + "\n")

        restored_total = Decimal("0.00")
        with ndjson_path.open("r", encoding="utf-8") as fh:
            for line in fh:
                payload = json.loads(line)
                restored_total += Decimal(payload["amount"])

    assert restored_total == Decimal("100.00")
    return {"event_count": len(events), "restored_total": str(restored_total)}


def example_xml_iso20022_style_parse() -> list[dict[str, str]]:
    """Parse a simplified ISO 20022-style XML payment message with ElementTree."""
    xml_doc = """<?xml version="1.0" encoding="UTF-8"?>
    <Document>
      <CstmrCdtTrfInitn>
        <CdtTrfTxInf>
          <EndToEndId>E2E-SYN-001</EndToEndId>
          <Amt Ccy="GBP">310.25</Amt>
        </CdtTrfTxInf>
        <CdtTrfTxInf>
          <EndToEndId>E2E-SYN-002</EndToEndId>
          <Amt Ccy="GBP">89.75</Amt>
        </CdtTrfTxInf>
      </CstmrCdtTrfInitn>
    </Document>
    """
    root = ET.fromstring(xml_doc)
    parsed: list[dict[str, str]] = []
    for tx in root.findall(".//CdtTrfTxInf"):
        e2e = tx.findtext("EndToEndId", default="")
        amt_el = tx.find("Amt")
        assert amt_el is not None and amt_el.text is not None
        parsed.append({"e2e_id": e2e, "ccy": amt_el.attrib["Ccy"], "amount": amt_el.text})

    total = sum((Decimal(p["amount"]) for p in parsed), start=Decimal("0.00"))
    assert total == Decimal("400.00")
    return parsed


def example_streaming_line_by_line_filter() -> dict[str, object]:
    """Stream a synthetic log file in O(1) memory to count ERROR lines."""
    lines = [
        "INFO|TXN-1|SETTLED",
        "ERROR|TXN-2|INSUFFICIENT_FUNDS",
        "INFO|TXN-3|SETTLED",
        "ERROR|TXN-4|TIMEOUT",
    ]
    with tempfile.TemporaryDirectory() as tmp:
        log_path = Path(tmp) / "gateway.log"
        log_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

        error_ids: list[str] = []
        with log_path.open("r", encoding="utf-8") as fh:
            for line in fh:
                level, txn_id, _reason = line.strip().split("|")
                if level == "ERROR":
                    error_ids.append(txn_id)

    assert error_ids == ["TXN-2", "TXN-4"]
    return {"error_count": len(error_ids), "error_ids": error_ids}


def example_atomic_file_replace() -> dict[str, object]:
    """Write a report to a temp sibling file and atomically replace the target."""
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp) / "daily_control_total.json"
        staging = Path(tmp) / "daily_control_total.json.tmp"

        payload = {"business_date": "2026-03-15", "control_total": "15420.00"}
        staging.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        staging.replace(target)

        loaded = json.loads(target.read_text(encoding="utf-8"))
        assert target.exists() and not staging.exists()
        assert loaded["control_total"] == "15420.00"
        return loaded


def main() -> None:
    """Execute all module examples and print deterministic summaries."""
    examples = [
        example_pathlib_partition_layout,
        example_csv_settlement_roundtrip,
        example_json_and_ndjson_decimal_safe,
        example_xml_iso20022_style_parse,
        example_streaming_line_by_line_filter,
        example_atomic_file_replace,
    ]
    for fn in examples:
        print(f"[{fn.__name__}] -> {fn()}")


if __name__ == "__main__":
    main()
