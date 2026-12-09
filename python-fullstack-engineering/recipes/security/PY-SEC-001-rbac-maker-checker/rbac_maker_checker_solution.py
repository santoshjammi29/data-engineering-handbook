"""Reference solution for PY-SEC-001 dual-checker threshold enforcement."""

from __future__ import annotations

from decimal import Decimal


def requires_dual_checker(amount: Decimal, checker_ids: list[str]) -> bool:
    distinct_checkers = {cid for cid in checker_ids if cid}
    needed = 2 if amount >= Decimal("100000.00") else 1
    return len(distinct_checkers) >= needed
