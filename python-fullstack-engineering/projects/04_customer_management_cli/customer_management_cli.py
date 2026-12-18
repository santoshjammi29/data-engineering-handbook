"""Project 04: Customer Management CLI with Pydantic Validation & PII Masking."""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

from pydantic import BaseModel

_EMAIL_RE = re.compile(r"\b([A-Za-z0-9._%+-]{2})[A-Za-z0-9._%+-]*(@[A-Za-z0-9.-]+\.[A-Za-z]{2,})\b")


def mask_email(email: str) -> str:
    return _EMAIL_RE.sub(r"\1***\2", email)


class CustomerSummary(BaseModel):
    customer_id: str
    full_name: str
    masked_email: str
    segment: str
    kyc_status: str


def search_customers(csv_path: Path, segment: str | None = None) -> list[CustomerSummary]:
    results: list[CustomerSummary] = []
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            if segment and row["segment"] != segment:
                continue
            results.append(
                CustomerSummary(
                    customer_id=row["customer_id"],
                    full_name=row["full_name"],
                    masked_email=mask_email(row["email"]),
                    segment=row["segment"],
                    kyc_status=row["kyc_status"],
                )
            )
    return results


def run_demo() -> dict[str, object]:
    track_root = Path(__file__).resolve().parents[2]
    premier = search_customers(
        track_root / "datasets" / "synthetic" / "customers.csv",
        segment="PREMIER",
    )
    return {
        "project": "04_customer_management_cli",
        "premier_count": len(premier),
        "sample_masked_email": premier[0].masked_email if premier else "",
    }


if __name__ == "__main__":
    print(json.dumps(run_demo(), indent=2))
