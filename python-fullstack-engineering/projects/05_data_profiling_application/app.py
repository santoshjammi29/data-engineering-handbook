"""Project 05: Automated Banking Data Profiling Application."""

from __future__ import annotations

import csv
import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ColumnProfile:
    column: str
    total_rows: int
    null_or_empty: int
    distinct_values: int
    completeness_pct: float


def profile_csv(csv_path: Path) -> list[ColumnProfile]:
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
        fieldnames = reader.fieldnames or []

    total = len(rows)
    profiles: list[ColumnProfile] = []
    for col in fieldnames:
        vals = [(r.get(col) or "").strip() for r in rows]
        empty = sum(1 for v in vals if v == "")
        distinct = len({v for v in vals if v != ""})
        comp = round(((total - empty) / total) * 100.0, 2) if total else 100.0
        profiles.append(
            ColumnProfile(
                column=col,
                total_rows=total,
                null_or_empty=empty,
                distinct_values=distinct,
                completeness_pct=comp,
            )
        )
    return profiles


def run_demo() -> dict[str, object]:
    track_root = Path(__file__).resolve().parents[2]
    profiles = profile_csv(track_root / "datasets" / "synthetic" / "accounts.csv")
    return {
        "project": "05_data_profiling_application",
        "columns_profiled": len(profiles),
        "sample_column": profiles[0].__dict__ if profiles else {},
    }


if __name__ == "__main__":
    print(json.dumps(run_demo(), indent=2))
