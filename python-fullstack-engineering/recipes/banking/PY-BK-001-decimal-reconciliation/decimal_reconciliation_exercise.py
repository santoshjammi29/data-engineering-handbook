"""Exercise for PY-BK-001: Tolerance-band break classification."""

from __future__ import annotations

from decimal import Decimal


def classify_breaks_with_tolerance(
    amount_breaks: dict[str, Decimal],
    tolerance: Decimal,
) -> dict[str, list[str]]:
    """Partition break IDs into `auto_cleared` (abs(diff) <= tolerance) and `escalated`."""
    raise NotImplementedError("Implement tolerance-based break classification")
