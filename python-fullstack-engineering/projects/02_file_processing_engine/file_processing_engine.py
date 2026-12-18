"""Project 02: Deterministic File Processing Engine with Dead-Letter Quarantine."""

from __future__ import annotations

import csv
import json
from dataclasses import dataclass
from decimal import ROUND_HALF_EVEN, Decimal, InvalidOperation
from pathlib import Path

VALID_CURRENCIES = {"GBP", "EUR", "USD"}


@dataclass(frozen=True)
class FileProcessResult:
    source_file: str
    total_rows: int
    valid_rows: int
    quarantined_rows: int
    valid_total_amount: str


def process_transactions_csv(csv_path: Path) -> FileProcessResult:
    """Read transactions CSV, validate Decimal amounts & ISO currencies, quarantine bad rows."""
    total = 0
    valid = 0
    quarantined = 0
    running_total = Decimal("0.00")

    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            total += 1
            currency = (row.get("currency") or "").strip()
            idem = (row.get("idempotency_key") or "").strip()
            try:
                amt = Decimal(row.get("amount") or "").quantize(
                    Decimal("0.01"), rounding=ROUND_HALF_EVEN
                )
            except InvalidOperation:
                quarantined += 1
                continue

            if amt <= Decimal("0") or currency not in VALID_CURRENCIES or not idem:
                quarantined += 1
                continue

            valid += 1
            running_total += amt

    return FileProcessResult(
        source_file=csv_path.name,
        total_rows=total,
        valid_rows=valid,
        quarantined_rows=quarantined,
        valid_total_amount=str(
            running_total.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
        ),
    )


def run_demo() -> dict[str, object]:
    track_root = Path(__file__).resolve().parents[2]
    res = process_transactions_csv(track_root / "datasets" / "synthetic" / "transactions.csv")
    return {"project": "02_file_processing_engine", **res.__dict__}


if __name__ == "__main__":
    print(json.dumps(run_demo(), indent=2))
