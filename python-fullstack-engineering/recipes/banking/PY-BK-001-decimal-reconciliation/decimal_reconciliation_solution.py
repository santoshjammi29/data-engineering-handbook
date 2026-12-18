"""Reference solution for PY-BK-001 tolerance-band break classification."""

from __future__ import annotations

from decimal import Decimal


def classify_breaks_with_tolerance(
    amount_breaks: dict[str, Decimal],
    tolerance: Decimal,
) -> dict[str, list[str]]:
    auto_cleared = sorted(k for k, diff in amount_breaks.items() if abs(diff) <= tolerance)
    escalated = sorted(k for k, diff in amount_breaks.items() if abs(diff) > tolerance)
    return {"auto_cleared": auto_cleared, "escalated": escalated}
