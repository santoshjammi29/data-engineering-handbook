"""Containerized Idempotent ETL Worker (Pure Stdlib).

Demonstrates deterministic deduplication, SQLite/Postgres-ready staging contract,
and structured JSON logging suitable for non-root Docker execution.
"""
from __future__ import annotations

import json
import math
import os
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from tempfile import gettempdir


@dataclass(frozen=True)
class OrderEvent:
    order_id: str
    region: str
    amount_usd: float
    version: int


SAMPLE_EVENTS: list[OrderEvent] = [
    OrderEvent("ORD-1001", "eu-west", 120.50, 1),
    OrderEvent("ORD-1001", "eu-west", 125.00, 2),
    OrderEvent("ORD-1002", "us-east", 89.00, 1),
    OrderEvent("ORD-1003", "eu-west", 210.00, 1),
    OrderEvent("ORD-1004", "ap-south", -15.00, 1),  # invalid negative amount -> quarantined
]


def transform_and_deduplicate(
    events: list[OrderEvent],
) -> tuple[list[OrderEvent], list[OrderEvent]]:
    """Keep latest version per order_id and quarantine invalid negative or non-finite amounts."""
    latest: dict[str, OrderEvent] = {}
    quarantine: list[OrderEvent] = []

    for ev in events:
        if not math.isfinite(ev.amount_usd) or ev.amount_usd <= 0:
            quarantine.append(ev)
            continue
        prev = latest.get(ev.order_id)
        if prev is None or ev.version > prev.version:
            latest[ev.order_id] = ev

    valid = sorted(latest.values(), key=lambda item: item.order_id)
    return valid, quarantine


def run_pipeline(
    output_dir: Path | None = None,
    events: list[OrderEvent] | None = None,
) -> dict[str, object]:
    """Run ETL deduplication and persist idempotent SQLite + JSON summary."""
    target_dir = output_dir or Path(
        os.environ.get("ETL_OUTPUT_DIR", str(Path(gettempdir()) / "de_docker_lab_out"))
    )
    target_dir.mkdir(parents=True, exist_ok=True)

    valid, quarantine = transform_and_deduplicate(SAMPLE_EVENTS if events is None else events)

    db_path = target_dir / "silver_orders.db"
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS silver_orders (
                order_id TEXT PRIMARY KEY,
                region TEXT NOT NULL,
                amount_usd REAL NOT NULL,
                version INTEGER NOT NULL
            )
            """
        )
        for ev in valid:
            conn.execute(
                """
                INSERT INTO silver_orders (order_id, region, amount_usd, version)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(order_id) DO UPDATE SET
                    region = excluded.region,
                    amount_usd = excluded.amount_usd,
                    version = excluded.version
                WHERE excluded.version > silver_orders.version
                """,
                (ev.order_id, ev.region, ev.amount_usd, ev.version),
            )
        conn.commit()
        rows = conn.execute(
            "SELECT region, COUNT(*), ROUND(SUM(amount_usd), 2) "
            "FROM silver_orders GROUP BY region ORDER BY region"
        ).fetchall()

    summary: dict[str, object] = {
        "valid_count": len(valid),
        "quarantined_count": len(quarantine),
        "by_region": [
            {"region": r, "orders": c, "revenue_usd": s} for r, c, s in rows
        ],
        "target_pg_host": os.environ.get("TARGET_PG_HOST", "localhost"),
    }
    (target_dir / "run_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    return summary


def main() -> None:
    summary = run_pipeline()
    print(json.dumps({"event": "etl_complete", **summary}))


if __name__ == "__main__":
    main()
