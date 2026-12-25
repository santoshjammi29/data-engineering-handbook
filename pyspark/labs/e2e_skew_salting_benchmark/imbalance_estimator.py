"""Pure-Python skew imbalance estimator and deterministic key salter.

This module intentionally has ZERO PySpark or JVM dependencies. It provides
lightweight analytical helpers for inspecting key frequency skew and computing
deterministic SHA-256 salt suffixes. For actual Spark join execution and AQE
benchmarks, see `spark_skew_benchmark.py`.
"""

from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass


@dataclass(frozen=True)
class SkewSummary:
    """Summary statistics describing key or partition count imbalance."""

    partition_count: int
    total_rows: int
    min_rows: int
    median_rows: float
    max_rows: int
    imbalance_ratio: float
    hot_share: float


def partition_imbalance_ratio(counts: list[int]) -> float:
    """Return max / median ratio; > 5.0 is Spark AQE's default skew factor."""
    if not counts:
        return 0.0
    if any(c < 0 for c in counts):
        raise ValueError("Partition counts must be non-negative")
    ordered = sorted(counts)
    mid = len(ordered) // 2
    median = (
        float(ordered[mid])
        if len(ordered) % 2 == 1
        else (ordered[mid - 1] + ordered[mid]) / 2.0
    )
    if median == 0.0:
        return float("inf") if ordered[-1] > 0 else 1.0
    return round(ordered[-1] / median, 2)


def summarize_skew(counts: list[int]) -> SkewSummary:
    """Compute descriptive skew statistics over partition or key row counts."""
    if not counts:
        return SkewSummary(
            partition_count=0,
            total_rows=0,
            min_rows=0,
            median_rows=0.0,
            max_rows=0,
            imbalance_ratio=0.0,
            hot_share=0.0,
        )
    if any(c < 0 for c in counts):
        raise ValueError("Partition counts must be non-negative")
    ordered = sorted(counts)
    mid = len(ordered) // 2
    median = (
        float(ordered[mid])
        if len(ordered) % 2 == 1
        else (ordered[mid - 1] + ordered[mid]) / 2.0
    )
    total = sum(ordered)
    hot_share = (ordered[-1] / total) if total > 0 else 0.0
    ratio = partition_imbalance_ratio(ordered)
    return SkewSummary(
        partition_count=len(ordered),
        total_rows=total,
        min_rows=ordered[0],
        median_rows=median,
        max_rows=ordered[-1],
        imbalance_ratio=ratio,
        hot_share=round(hot_share, 4),
    )


def salt_skewed_key(key: str, row_id: str, salt_buckets: int = 8) -> str:
    """Deterministically spread a hot key across N buckets using SHA-256."""
    if salt_buckets <= 1:
        return key
    digest = hashlib.sha256(f"{key}:{row_id}".encode()).digest()
    bucket = digest[0] % salt_buckets
    return f"{key}__s{bucket}"


def generate_synthetic_counts(
    num_keys: int = 16,
    total_rows: int = 1000,
    distribution: str = "hot_key",
    hot_key_fraction: float = 0.80,
) -> list[int]:
    """Generate deterministic per-key row counts for offline skew analysis."""
    if num_keys <= 0 or total_rows < 0:
        raise ValueError("num_keys must be > 0 and total_rows must be >= 0")
    if not (0.0 <= hot_key_fraction <= 1.0):
        raise ValueError("hot_key_fraction must be between 0.0 and 1.0")
    if distribution == "uniform":
        base, rem = divmod(total_rows, num_keys)
        return [base + (1 if i < rem else 0) for i in range(num_keys)]
    if distribution == "hot_key":
        if num_keys == 1:
            return [total_rows]
        hot = int(round(total_rows * hot_key_fraction))
        remaining = total_rows - hot
        base, rem = divmod(remaining, num_keys - 1)
        return [hot] + [base + (1 if i < rem else 0) for i in range(num_keys - 1)]
    if distribution == "zipf":
        weights = [1.0 / (i + 1) for i in range(num_keys)]
        total_w = sum(weights)
        raw = [int(math.floor(total_rows * w / total_w)) for w in weights]
        rem = total_rows - sum(raw)
        for i in range(rem):
            raw[i % num_keys] += 1
        return raw
    raise ValueError(f"Unsupported distribution: {distribution!r}")
