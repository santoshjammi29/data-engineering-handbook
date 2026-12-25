"""Tests for pure-Python skew estimator and PySpark skew benchmark contract."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

LAB_DIR = Path(__file__).resolve().parent.parent / "labs" / "e2e_skew_salting_benchmark"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


estimator = _load("imbalance_estimator", LAB_DIR / "imbalance_estimator.py")
spark_bench = _load("spark_skew_benchmark", LAB_DIR / "spark_skew_benchmark.py")


def test_imbalance_ratio_and_summary_edge_cases() -> None:
    assert estimator.partition_imbalance_ratio([]) == 0.0
    assert estimator.partition_imbalance_ratio([0, 0, 0]) == 1.0
    assert estimator.partition_imbalance_ratio([0, 0, 5]) == float("inf")
    assert estimator.partition_imbalance_ratio([10, 10, 10, 100]) == 10.0

    with pytest.raises(ValueError):
        estimator.partition_imbalance_ratio([1, -2, 3])

    summary = estimator.summarize_skew([10, 10, 10, 70])
    assert summary.total_rows == 100
    assert summary.hot_share == 0.7
    assert summary.imbalance_ratio == 7.0


def test_synthetic_counts_preserve_totals() -> None:
    for dist in ("uniform", "hot_key", "zipf"):
        counts = estimator.generate_synthetic_counts(num_keys=10, total_rows=1000, distribution=dist)
        assert len(counts) == 10
        assert sum(counts) == 1000
    with pytest.raises(ValueError):
        estimator.generate_synthetic_counts(distribution="unknown")


def test_benchmark_config_validation_and_deterministic_data() -> None:
    cfg = spark_bench.BenchmarkConfig(fact_rows=500, dim_keys=20, distribution="hot_key", seed=7)
    fact1, dim1 = spark_bench.build_synthetic_datasets(cfg)
    fact2, dim2 = spark_bench.build_synthetic_datasets(cfg)
    assert fact1 == fact2
    assert dim1 == dim2
    assert len(fact1) == 500
    assert len(dim1) == 20
    # Strict 1:1 dimension key uniqueness
    assert len({row[0] for row in dim1}) == len(dim1)

    with pytest.raises(ValueError):
        spark_bench.BenchmarkConfig(fact_rows=0).validate()
    with pytest.raises(ValueError):
        spark_bench.BenchmarkConfig(salt_buckets=1).validate()
    with pytest.raises(ValueError):
        spark_bench.BenchmarkConfig(distribution="bogus").validate()


def test_null_heavy_distribution_generates_null_keys() -> None:
    cfg = spark_bench.BenchmarkConfig(
        fact_rows=200, dim_keys=10, distribution="null_heavy", hot_key_fraction=0.75, seed=9
    )
    fact, _ = spark_bench.build_synthetic_datasets(cfg)
    null_count = sum(1 for row in fact if row[1] is None)
    assert null_count > 100


def test_assert_reconciled_catches_fanout_and_mismatch() -> None:
    spark_bench.assert_reconciled(
        expected_rows=100,
        actual_rows=100,
        expected_cents=10_000,
        actual_cents=10_000,
        distinct_payment_ids=100,
        strategy="ok",
    )
    with pytest.raises(AssertionError, match="Row count mismatch"):
        spark_bench.assert_reconciled(
            expected_rows=100,
            actual_rows=190,
            expected_cents=10_000,
            actual_cents=19_000,
            distinct_payment_ids=100,
            strategy="fanout",
        )
    with pytest.raises(AssertionError, match="Financial reconciliation mismatch"):
        spark_bench.assert_reconciled(
            expected_rows=100,
            actual_rows=100,
            expected_cents=10_000,
            actual_cents=9_900,
            distinct_payment_ids=100,
            strategy="cents",
        )
    with pytest.raises(AssertionError, match="Distinct payment_id mismatch"):
        spark_bench.assert_reconciled(
            expected_rows=100,
            actual_rows=100,
            expected_cents=10_000,
            actual_cents=10_000,
            distinct_payment_ids=99,
            strategy="dup",
        )
