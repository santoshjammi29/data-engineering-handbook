"""Exercise for PY-SEC-001: Dual-checker threshold enforcement."""

from __future__ import annotations

from decimal import Decimal


def requires_dual_checker(amount: Decimal, checker_ids: list[str]) -> bool:
    """Return True if approval requirements are satisfied.

    - For amounts < 100000.00: at least 1 distinct checker is required.
    - For amounts >= 100000.00: at least 2 distinct checkers are required.
    """
    raise NotImplementedError("Implement dual-checker approval validation")
