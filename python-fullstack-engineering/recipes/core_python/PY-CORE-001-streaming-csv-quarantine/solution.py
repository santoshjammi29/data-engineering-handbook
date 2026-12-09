"""Reference solution for PY-CORE-001 quarantine ratio circuit breaker."""

from __future__ import annotations


def evaluate_quarantine_circuit_breaker(
    valid_count: int,
    quarantine_count: int,
    max_ratio: float = 0.05,
) -> bool:
    total = valid_count + quarantine_count
    if total == 0:
        return True
    return (quarantine_count / total) <= max_ratio
