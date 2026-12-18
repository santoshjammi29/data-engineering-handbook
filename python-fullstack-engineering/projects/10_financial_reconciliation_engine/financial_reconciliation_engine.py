"""Project 10: Financial Reconciliation Engine with Decimal Control Totals & Break Detection."""

from __future__ import annotations

import json
from dataclasses import dataclass
from decimal import ROUND_HALF_EVEN, Decimal


def _q(val: Decimal) -> Decimal:
    return val.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)


@dataclass(frozen=True)
class ReconciliationSummary:
    source_total: Decimal
    target_total: Decimal
    variance: Decimal
    status: str


def reconcile_batches(
    source_amounts: list[Decimal],
    target_amounts: list[Decimal],
    tolerance: Decimal = Decimal("0.00"),
) -> ReconciliationSummary:
    src = _q(sum(source_amounts, Decimal("0.00")))
    tgt = _q(sum(target_amounts, Decimal("0.00")))
    var = _q(src - tgt)
    status = "MATCHED" if abs(var) <= _q(abs(tolerance)) else "BREAK_DETECTED"
    return ReconciliationSummary(source_total=src, target_total=tgt, variance=var, status=status)


def run_demo() -> dict[str, object]:
    matched = reconcile_batches([Decimal("0.10"), Decimal("0.20")], [Decimal("0.30")])
    broken = reconcile_batches([Decimal("1000.05")], [Decimal("1000.00")])
    return {
        "project": "10_financial_reconciliation_engine",
        "matched_status": matched.status,
        "broken_status": broken.status,
        "broken_variance": str(broken.variance),
    }


if __name__ == "__main__":
    print(json.dumps(run_demo(), indent=2))
