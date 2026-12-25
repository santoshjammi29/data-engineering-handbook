"""Reproducible PySpark join skew & AQE benchmark with reconciliation checks.

This module executes real Spark SQL joins when PySpark and a compatible Java
runtime are installed. It NEVER fabricates timings or metrics when Spark is
unavailable.

Supported strategies:
- ``naive_smj``: SortMergeJoin with AQE disabled (baseline).
- ``aqe_skew_join``: SortMergeJoin with AQE and skewJoin optimization enabled.
- ``salted_smj``: Deterministic key salting on fact + exploded dimension keys.
- ``isolated_hot_key_broadcast``: Isolate hot key(s), broadcast their dimension
  slice, and join cold keys normally (avoids shuffling the hot key).

Usage:
    python3 spark_skew_benchmark.py --rows 20000 --distribution hot_key
"""

from __future__ import annotations

import argparse
import json
import random
import time
from dataclasses import asdict, dataclass
from typing import Any


VALID_DISTRIBUTIONS = ("uniform", "hot_key", "null_heavy")
VALID_STRATEGIES = (
    "naive_smj",
    "aqe_skew_join",
    "salted_smj",
    "isolated_hot_key_broadcast",
)


@dataclass(frozen=True)
class BenchmarkConfig:
    """Configuration for a reproducible skew join benchmark."""

    fact_rows: int = 20_000
    dim_keys: int = 200
    distribution: str = "hot_key"
    hot_key_fraction: float = 0.80
    salt_buckets: int = 8
    shuffle_partitions: int = 16
    seed: int = 42
    amount_cents_per_row: int = 100

    def validate(self) -> None:
        if self.fact_rows <= 0:
            raise ValueError("fact_rows must be > 0")
        if self.dim_keys <= 0:
            raise ValueError("dim_keys must be > 0")
        if self.distribution not in VALID_DISTRIBUTIONS:
            raise ValueError(
                f"distribution must be one of {VALID_DISTRIBUTIONS}, got {self.distribution!r}"
            )
        if not (0.0 <= self.hot_key_fraction <= 1.0):
            raise ValueError("hot_key_fraction must be in [0.0, 1.0]")
        if self.salt_buckets < 2:
            raise ValueError("salt_buckets must be >= 2")
        if self.shuffle_partitions < 1:
            raise ValueError("shuffle_partitions must be >= 1")
        if self.amount_cents_per_row < 0:
            raise ValueError("amount_cents_per_row must be >= 0")


@dataclass(frozen=True)
class BenchmarkResult:
    """Measured result of a single strategy run (never fabricated)."""

    strategy: str
    distribution: str
    fact_rows: int
    expected_rows: int
    actual_rows: int
    expected_cents: int
    actual_cents: int
    distinct_payment_ids: int
    reconciled: bool
    elapsed_seconds: float
    spark_version: str
    aqe_enabled: bool
    skew_join_enabled: bool
    plan_excerpt: str


def build_synthetic_datasets(config: BenchmarkConfig) -> tuple[list[tuple[Any, ...]], list[tuple[Any, ...]]]:
    """Build deterministic (fact_rows, dim_rows) tuples for Spark ingestion.

    Each fact row is ``(payment_id, merchant_key, amount_cents)``.
    Each dimension row is ``(merchant_key, merchant_tier)`` — strictly 1 row per
    merchant key so a correct join must never fan out.
    """
    config.validate()
    rng = random.Random(config.seed)

    if config.distribution == "null_heavy":
        hot_key: str | None = None
        dim_keys: list[str] = [f"M{i:04d}" for i in range(config.dim_keys)]
    else:
        hot_key = "M0000"
        dim_keys = [f"M{i:04d}" for i in range(config.dim_keys)]

    fact: list[tuple[Any, ...]] = []
    for idx in range(config.fact_rows):
        if config.distribution == "uniform":
            key = dim_keys[idx % len(dim_keys)]
        else:
            if rng.random() < config.hot_key_fraction:
                key = hot_key
            else:
                key = dim_keys[rng.randrange(1 if hot_key == "M0000" and len(dim_keys) > 1 else 0, len(dim_keys))]
        fact.append((f"P{idx:07d}", key, config.amount_cents_per_row))

    dim = [(k, "ENTERPRISE" if k == "M0000" else "STANDARD") for k in dim_keys]
    return fact, dim


def assert_reconciled(
    *,
    expected_rows: int,
    actual_rows: int,
    expected_cents: int,
    actual_cents: int,
    distinct_payment_ids: int,
    strategy: str,
) -> None:
    """Assert exact row count, financial cent total, and payment_id uniqueness."""
    if actual_rows != expected_rows:
        raise AssertionError(
            f"[{strategy}] Row count mismatch: expected {expected_rows}, got {actual_rows}"
        )
    if actual_cents != expected_cents:
        raise AssertionError(
            f"[{strategy}] Financial reconciliation mismatch: expected {expected_cents} cents, got {actual_cents} cents"
        )
    if distinct_payment_ids != expected_rows:
        raise AssertionError(
            f"[{strategy}] Distinct payment_id mismatch (possible join fan-out or drop): "
            f"expected {expected_rows}, got {distinct_payment_ids}"
        )


def _import_pyspark():
    try:
        from pyspark.sql import SparkSession, functions as F
    except ImportError as exc:
        raise RuntimeError(
            "PySpark is not installed in this Python environment. "
            "Install pyspark and ensure a JDK (e.g. openjdk@17) is available via JAVA_HOME "
            "to execute real Spark benchmarks."
        ) from exc
    return SparkSession, F


def run_benchmark(
    config: BenchmarkConfig,
    strategies: tuple[str, ...] = VALID_STRATEGIES,
    spark=None,
) -> list[BenchmarkResult]:
    """Execute real Spark joins for each requested strategy and reconcile outputs."""
    config.validate()
    for s in strategies:
        if s not in VALID_STRATEGIES:
            raise ValueError(f"Unsupported strategy {s!r}; expected one of {VALID_STRATEGIES}")

    SparkSession, F = _import_pyspark()
    owns_spark = spark is None
    if owns_spark:
        spark = (
            SparkSession.builder.master("local[*]")
            .appName("e2e-skew-salting-benchmark")
            .config("spark.sql.shuffle.partitions", str(config.shuffle_partitions))
            .config("spark.ui.enabled", "false")
            .getOrCreate()
        )

    try:
        fact_rows, dim_rows = build_synthetic_datasets(config)
        fact_df = spark.createDataFrame(fact_rows, ["payment_id", "merchant_key", "amount_cents"])
        dim_df = spark.createDataFrame(dim_rows, ["merchant_key", "merchant_tier"])

        # For null_heavy, left join keeps NULL merchant_key rows in the output so
        # reconciliation validates we never silently drop unmatched NULL keys.
        expected_rows = config.fact_rows
        expected_cents = config.fact_rows * config.amount_cents_per_row
        join_type = "left" if config.distribution == "null_heavy" else "inner"

        results: list[BenchmarkResult] = []
        for strategy in strategies:
            # Force SortMergeJoin for non-broadcast strategies by disabling auto-broadcast
            if strategy == "naive_smj":
                spark.conf.set("spark.sql.autoBroadcastJoinThreshold", "-1")
                spark.conf.set("spark.sql.adaptive.enabled", "false")
                spark.conf.set("spark.sql.adaptive.skewJoin.enabled", "false")
                aqe_enabled, skew_enabled = False, False
                joined = fact_df.join(dim_df, on="merchant_key", how=join_type)
            elif strategy == "aqe_skew_join":
                spark.conf.set("spark.sql.autoBroadcastJoinThreshold", "-1")
                spark.conf.set("spark.sql.adaptive.enabled", "true")
                spark.conf.set("spark.sql.adaptive.skewJoin.enabled", "true")
                spark.conf.set("spark.sql.adaptive.advisoryPartitionSizeInBytes", "1m")
                aqe_enabled, skew_enabled = True, True
                joined = fact_df.join(dim_df, on="merchant_key", how=join_type)
            elif strategy == "salted_smj":
                spark.conf.set("spark.sql.autoBroadcastJoinThreshold", "-1")
                spark.conf.set("spark.sql.adaptive.enabled", "false")
                spark.conf.set("spark.sql.adaptive.skewJoin.enabled", "false")
                aqe_enabled, skew_enabled = False, False
                salted_fact = fact_df.withColumn(
                    "salt_bucket",
                    F.pmod(F.xxhash64(F.col("payment_id")), F.lit(config.salt_buckets)),
                )
                salted_dim = dim_df.withColumn(
                    "salt_bucket",
                    F.explode(F.sequence(F.lit(0), F.lit(config.salt_buckets - 1))),
                )
                joined = salted_fact.join(
                    salted_dim,
                    on=["merchant_key", "salt_bucket"],
                    how=join_type,
                ).drop("salt_bucket")
            else:  # isolated_hot_key_broadcast
                spark.conf.set("spark.sql.autoBroadcastJoinThreshold", "-1")
                spark.conf.set("spark.sql.adaptive.enabled", "true")
                spark.conf.set("spark.sql.adaptive.skewJoin.enabled", "true")
                aqe_enabled, skew_enabled = True, True
                if config.distribution == "null_heavy":
                    hot_fact = fact_df.filter(F.col("merchant_key").isNull())
                    cold_fact = fact_df.filter(F.col("merchant_key").isNotNull())
                    hot_joined = hot_fact.withColumn("merchant_tier", F.lit(None).cast("string"))
                    cold_joined = cold_fact.join(dim_df, on="merchant_key", how="inner")
                    joined = cold_joined.unionByName(hot_joined)
                else:
                    hot_fact = fact_df.filter(F.col("merchant_key") == F.lit("M0000"))
                    cold_fact = fact_df.filter(F.col("merchant_key") != F.lit("M0000"))
                    hot_dim = F.broadcast(dim_df.filter(F.col("merchant_key") == F.lit("M0000")))
                    cold_dim = dim_df.filter(F.col("merchant_key") != F.lit("M0000"))
                    hot_joined = hot_fact.join(hot_dim, on="merchant_key", how="inner")
                    cold_joined = cold_fact.join(cold_dim, on="merchant_key", how="inner")
                    joined = cold_joined.unionByName(hot_joined)

            t0 = time.perf_counter()
            agg_df = joined.agg(
                F.count(F.lit(1)).alias("row_count"),
                F.coalesce(F.sum("amount_cents"), F.lit(0)).alias("total_cents"),
                F.countDistinct("payment_id").alias("distinct_payments"),
            )
            agg = agg_df.collect()[0]
            elapsed = time.perf_counter() - t0

            plan_text = str(agg_df._jdf.queryExecution().executedPlan().toString())
            plan_excerpt = " | ".join(line.strip() for line in plan_text.splitlines()[:6])

            actual_rows = int(agg["row_count"])
            actual_cents = int(agg["total_cents"])
            distinct_payments = int(agg["distinct_payments"])
            assert_reconciled(
                expected_rows=expected_rows,
                actual_rows=actual_rows,
                expected_cents=expected_cents,
                actual_cents=actual_cents,
                distinct_payment_ids=distinct_payments,
                strategy=strategy,
            )

            results.append(
                BenchmarkResult(
                    strategy=strategy,
                    distribution=config.distribution,
                    fact_rows=config.fact_rows,
                    expected_rows=expected_rows,
                    actual_rows=actual_rows,
                    expected_cents=expected_cents,
                    actual_cents=actual_cents,
                    distinct_payment_ids=distinct_payments,
                    reconciled=True,
                    elapsed_seconds=round(elapsed, 4),
                    spark_version=spark.version,
                    aqe_enabled=aqe_enabled,
                    skew_join_enabled=skew_enabled,
                    plan_excerpt=plan_excerpt,
                )
            )
        return results
    finally:
        if owns_spark:
            spark.stop()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run reproducible PySpark skew join benchmark.")
    parser.add_argument("--rows", type=int, default=20_000)
    parser.add_argument("--dim-keys", type=int, default=200)
    parser.add_argument("--distribution", choices=VALID_DISTRIBUTIONS, default="hot_key")
    parser.add_argument("--hot-key-fraction", type=float, default=0.80)
    parser.add_argument("--salt-buckets", type=int, default=8)
    parser.add_argument("--shuffle-partitions", type=int, default=16)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args(argv)

    config = BenchmarkConfig(
        fact_rows=args.rows,
        dim_keys=args.dim_keys,
        distribution=args.distribution,
        hot_key_fraction=args.hot_key_fraction,
        salt_buckets=args.salt_buckets,
        shuffle_partitions=args.shuffle_partitions,
        seed=args.seed,
    )
    results = run_benchmark(config)
    print(json.dumps([asdict(r) for r in results], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
