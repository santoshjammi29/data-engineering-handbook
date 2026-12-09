"""PY-BK-001: Exact Decimal Ledger Reconciliation Engine."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_EVEN, Decimal
from typing import Any


@dataclass(frozen=True)
class ReconReport:
    matched_count: int
    missing_in_target: list[str]
    extra_in_target: list[str]
    amount_breaks: dict[str, Decimal]
    source_total: Decimal
    target_total: Decimal

    @property
    def is_clean(self) -> bool:
        return not (self.missing_in_target or self.extra_in_target or self.amount_breaks)


def reconcile_ledgers(
    source_rows: list[dict[str, Any]],
    target_rows: list[dict[str, Any]],
) -> ReconReport:
    def _to_dec(val: Any) -> Decimal:
        return Decimal(str(val)).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)

    src = {str(r["txn_id"]): _to_dec(r["amount"]) for r in source_rows}
    tgt = {str(r["txn_id"]): _to_dec(r["amount"]) for r in target_rows}

    missing = sorted(set(src) - set(tgt))
    extra = sorted(set(tgt) - set(src))
    breaks: dict[str, Decimal] = {}
    matched = 0
    for txn_id in sorted(set(src) & set(tgt)):
        diff = src[txn_id] - tgt[txn_id]
        if diff == Decimal("0.00"):
            matched += 1
        else:
            breaks[txn_id] = diff

    return ReconReport(
        matched_count=matched,
        missing_in_target=missing,
        extra_in_target=extra,
        amount_breaks=breaks,
        source_total=sum(src.values(), Decimal("0.00")),
        target_total=sum(tgt.values(), Decimal("0.00")),
    )
