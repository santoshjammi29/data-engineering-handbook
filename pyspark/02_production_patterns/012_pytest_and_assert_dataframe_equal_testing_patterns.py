"""Pytest Unit Testing with assertDataFrameEqual & assertSchemaEqual (PySpark 4.0+).

Scenario & Scale:
    An enterprise platform enforces automated CI/CD unit tests across 200+
    PySpark pipelines. Tests must complete in under 30 seconds locally without
    external storage, heavy test harnesses, or fragile `.collect()` comparisons.
"""

from collections.abc import Callable, Iterator
from datetime import datetime, timezone
from decimal import Decimal
from unittest.mock import Mock

import pytest
from pyspark.sql import DataFrame, SparkSession, functions as F, types as T
from pyspark.testing import assertDataFrameEqual, assertSchemaEqual


# ---------------------------------------------------------------------------
# Anti-Pattern
# ---------------------------------------------------------------------------
# ❌ Bad Practice: Comparing sorted `.collect()` lists manually or writing to
# live storage during unit tests without schema/nullability assertions.
# Otherwise: Driver OOM on larger fixtures, flaky row-order failures, hidden
# schema drift (e.g. INT vs BIGINT), and slow, non-hermetic CI runs.
def assert_orders_bad(actual_df: DataFrame, expected_rows: list) -> None:
    assert actual_df.collect() == expected_rows  # Fragile order & no schema check


# ---------------------------------------------------------------------------
# ANSI-Safe PySpark 4.0+ Fix
# ---------------------------------------------------------------------------
# ✅ Good Practice: Pure transformation functions tested via pytest fixtures,
# `assertDataFrameEqual`, `assertSchemaEqual`, and dependency injection/mocking.
ORDER_SCHEMA = T.StructType([
    T.StructField("order_id", T.StringType(), nullable=True),
    T.StructField("amount", T.DecimalType(12, 2), nullable=True),
    T.StructField("order_ts", T.TimestampType(), nullable=True),
])


def transform_cleanse_orders(df: DataFrame) -> DataFrame:
    """Normalize order records safely under PySpark 4.0 ANSI mode."""
    # Filtering a nullable key does not change its declared Spark schema.
    # Cast in the lazy projection so malformed and overflowing values become NULL.
    return (
        df.filter(F.col("order_id").isNotNull())
        .withColumn("amount", F.col("raw_amount").try_cast(T.DecimalType(12, 2)))
        .withColumn("order_ts", F.try_to_timestamp(F.col("raw_ts"), F.lit("yyyy-MM-dd HH:mm:ss")))
        .select("order_id", "amount", "order_ts")
    )


def run_order_pipeline(
    reader_fn: Callable[[], DataFrame],
) -> DataFrame:
    """Decoupled pipeline entrypoint accepting an injectable reader boundary."""
    return transform_cleanse_orders(reader_fn())


@pytest.fixture(scope="session")
def spark() -> Iterator[SparkSession]:
    """Lightweight session-scoped SparkSession with ANSI mode enabled."""
    session = (
        SparkSession.builder.appName("pytest_pyspark_unit_suite")
        .master("local[2]")
        .config("spark.sql.shuffle.partitions", "1")
        .config("spark.sql.ansi.enabled", "true")
        .config("spark.sql.session.timeZone", "UTC")
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )
    try:
        yield session
    finally:
        session.stop()


def test_transform_cleanse_orders_ansi_safe(spark: SparkSession) -> None:
    """Verify ANSI-safe casting turns malformed inputs to NULL and drops null keys."""
    input_df = spark.createDataFrame(
        [
            ("ORD-1", "125.50", "2025-01-15 10:30:00"),
            ("ORD-2", "BAD_NUM", "not-a-timestamp"),
            ("ORD-2", "BAD_NUM", "not-a-timestamp"),
            ("ORD-3", "10000000000.00", None),
            (None, "50.00", "2025-01-15 11:00:00"),
        ],
        "order_id STRING, raw_amount STRING, raw_ts STRING",
    )

    actual_df = transform_cleanse_orders(input_df)

    expected_df = spark.createDataFrame(
        [
            ("ORD-1", Decimal("125.50"), datetime(2025, 1, 15, 10, 30, tzinfo=timezone.utc)),
            ("ORD-2", None, None),
            ("ORD-2", None, None),
            ("ORD-3", None, None),
        ],
        ORDER_SCHEMA,
    )

    assertSchemaEqual(actual_df.schema, expected_df.schema, ignoreNullable=False)
    assertDataFrameEqual(actual_df, expected_df, checkRowOrder=False, rtol=0, atol=0)


@pytest.mark.parametrize("rows", [[], [("ORD-9", "42.00", "2025-02-01 00:00:00")]])
def test_run_order_pipeline_with_mocked_reader(spark: SparkSession, rows: list[tuple]) -> None:
    """Mock the I/O boundary and check the full result for empty and single-row inputs."""
    sample_df = spark.createDataFrame(rows, "order_id STRING, raw_amount STRING, raw_ts STRING")
    reader = Mock(return_value=sample_df)
    expected = [
        ("ORD-9", Decimal("42.00"), datetime(2025, 2, 1, tzinfo=timezone.utc))
    ] if rows else []

    result = run_order_pipeline(reader)
    reader.assert_called_once_with()
    expected_df = spark.createDataFrame(expected, ORDER_SCHEMA)
    assertSchemaEqual(result.schema, expected_df.schema, ignoreNullable=False)
    assertDataFrameEqual(result, expected_df, rtol=0, atol=0)


# ---------------------------------------------------------------------------
# explain("formatted") / Spark UI Diagnostic Notes
# ---------------------------------------------------------------------------
# - Disable Spark UI (`spark.ui.enabled=false`) and set `shuffle.partitions=1`
#   to avoid opening a UI port and keep test shuffles small.
# - `assertDataFrameEqual` prints unified row-diff tables on mismatch without
#   forcing manual `.collect()` sorting logic in user test code.


# ---------------------------------------------------------------------------
# Production & Interview Gotchas
# ---------------------------------------------------------------------------
# 1. Always pin `spark.sql.session.timeZone = UTC` and `spark.sql.ansi.enabled = true`
#    in test fixtures so CI matches production Spark 4.0 runtime behavior.
# 2. Use explicit expected schemas and compare nullability when downstream
#    readers rely on the schema. A filter can remove null values without
#    changing the nullable flag.
# 3. Pass `checkRowOrder=False` unless testing an explicit `orderBy()` contract;
#    distributed shuffles make row order non-deterministic across partitions.
