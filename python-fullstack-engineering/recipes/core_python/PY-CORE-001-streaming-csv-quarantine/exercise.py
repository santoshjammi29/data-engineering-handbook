"""Exercise for PY-CORE-001: Quarantine ratio circuit breaker."""

from __future__ import annotations


def evaluate_quarantine_circuit_breaker(
    valid_count: int,
    quarantine_count: int,
    max_ratio: float = 0.05,
) -> bool:
    """Return True if quarantine_count / total <= max_ratio (or total == 0), else False."""
    raise NotImplementedError("Implement quarantine ratio circuit breaker")
