"""Project 06: Interactive Financial Dashboard KPI Aggregator (Multi-Currency Decimal)."""

from __future__ import annotations

import csv
import json
from collections import defaultdict
from decimal import ROUND_HALF_EVEN, Decimal, InvalidOperation
from pathlib import Path


def compute_currency_kpis(csv_path: Path) -> dict[str, dict[str, str]]:
    """Aggregate gross credits, gross debits, and net flow per currency with Decimal precision."""
    credits: dict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
    debits: dict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))

    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            ccy = (row.get("currency") or "").strip()
            if ccy not in {"GBP", "EUR", "USD"}:
                continue
            try:
                amt = Decimal(row["amount"]).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
            except (InvalidOperation, KeyError):
                continue
            if amt <= Decimal("0"):
                continue
            if row.get("tx_type") == "CREDIT":
                credits[ccy] += amt
            else:
                debits[ccy] += amt

    kpis: dict[str, dict[str, str]] = {}
    for ccy in sorted(set(credits) | set(debits)):
        net = (credits[ccy] - debits[ccy]).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
        kpis[ccy] = {
            "credits": str(credits[ccy].quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)),
            "debits": str(debits[ccy].quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)),
            "net_flow": str(net),
        }
    return kpis


def run_demo() -> dict[str, object]:
    track_root = Path(__file__).resolve().parents[2]
    kpis = compute_currency_kpis(track_root / "datasets" / "synthetic" / "transactions.csv")
    return {"project": "06_interactive_financial_dashboard", "currencies": kpis}


if __name__ == "__main__":
    print(json.dumps(run_demo(), indent=2))
