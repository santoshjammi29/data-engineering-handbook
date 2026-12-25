"""Backward-compatible entry point for the pure-Python skew estimator.

Historically this file held only `partition_imbalance_ratio` and
`salt_skewed_key`. It now delegates to `imbalance_estimator.py` while keeping
those exports intact. For the real PySpark join benchmark, run
`spark_skew_benchmark.py`.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

try:
    from .imbalance_estimator import (
        SkewSummary,
        generate_synthetic_counts,
        partition_imbalance_ratio,
        salt_skewed_key,
        summarize_skew,
    )
except ImportError:
    _mod_name = "_e2e_skew_imbalance_estimator"
    _spec = importlib.util.spec_from_file_location(
        _mod_name,
        Path(__file__).resolve().parent / "imbalance_estimator.py",
    )
    assert _spec and _spec.loader
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules[_mod_name] = _mod
    _spec.loader.exec_module(_mod)
    SkewSummary = _mod.SkewSummary
    generate_synthetic_counts = _mod.generate_synthetic_counts
    partition_imbalance_ratio = _mod.partition_imbalance_ratio
    salt_skewed_key = _mod.salt_skewed_key
    summarize_skew = _mod.summarize_skew

__all__ = [
    "SkewSummary",
    "generate_synthetic_counts",
    "partition_imbalance_ratio",
    "salt_skewed_key",
    "summarize_skew",
]
