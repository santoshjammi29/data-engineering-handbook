"""Key-salting skew balancer & imbalance ratio estimator for PySpark joins."""

from __future__ import annotations

import hashlib


def partition_imbalance_ratio(counts: list[int]) -> float:
    """Return max / median ratio; > 5.0 triggers AQE skew optimization threshold."""
    if not counts:
        return 0.0
    ordered = sorted(counts)
    mid = len(ordered) // 2
    median = ordered[mid] if len(ordered) % 2 == 1 else (ordered[mid - 1] + ordered[mid]) / 2.0
    if median == 0:
        return float("inf") if max(ordered) > 0 else 1.0
    return round(max(ordered) / median, 2)


def salt_skewed_key(key: str, row_id: str, salt_buckets: int = 8) -> str:
    """Deterministically spread a hot key across N buckets using SHA-256 (no random drift)."""
    if salt_buckets <= 1:
        return key
    digest = hashlib.sha256(f"{key}:{row_id}".encode()).digest()
    bucket = digest[0] % salt_buckets
    return f"{key}__s{bucket}"
