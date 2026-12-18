"""Functional checks for the DataFrame Rosetta Stone and safe cast API."""

import ast
from datetime import date
from decimal import Decimal
from importlib.util import module_from_spec, spec_from_file_location
import json
import os
from pathlib import Path

import pytest

pytestmark = pytest.mark.spark


ROOT = Path(__file__).resolve().parents[1]


def load_example(path: Path):
    spec = spec_from_file_location(path.stem, path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def runtime():
    from pyspark.sql import SparkSession

    spark = (
        SparkSession.builder.master("local[2]")
        .appName("handbook-functional-tests")
        .config("spark.sql.ansi.enabled", "true")
        .config("spark.sql.session.timeZone", "UTC")
        .config("spark.sql.shuffle.partitions", "2")
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )
    try:
        yield spark
    finally:
        spark.stop()


def test_safe_cast_higher_order_and_overflow(runtime):
    from pyspark.sql import functions as F

    raw = runtime.createDataFrame(
        [(["42", "2147483648", "bad", None],)], "raw ARRAY<STRING>"
    )
    actual = raw.select(F.transform("raw", lambda value: value.try_cast("int")).alias("parsed"))
    assert actual.schema.simpleString() == "struct<parsed:array<int>>"
    assert actual.collect() == [([42, None, None, None],)]


def test_rosetta_stone_matches_spark_sql_and_expected_rows(runtime):
    from pyspark.testing import assertDataFrameEqual, assertSchemaEqual

    module = load_example(next((ROOT / "labs" / "01_foundations").glob("033_*.py")))
    attempt = os.environ.get("HANDBOOK_SPARK_ATTEMPT")
    submitted = load_example(Path(attempt)) if attempt else module

    orders = runtime.createDataFrame(
        [
            ("O-1", "C-1", "450.00", "2025-01-01 10:00:00", "PAID"),
            ("O-2", "C-1", "600.00", "2025-01-01 10:00:00", "PAID"),
            ("O-3", "C-2", "bad", "2025-01-02 10:00:00", "PAID"),
            ("O-4", "C-2", "900.00", "2025-01-03 10:00:00", "CANCELLED"),
            ("O-5", "C-3", "300.00", "2025-01-01 10:00:00", "PAID"),
            ("O-6", "C-4", "1000.00", "2025-01-01 10:00:00", "PAID"),
        ],
        module.ORDER_SCHEMA,
    )
    vip = runtime.createDataFrame([("C-1",), ("C-1",), ("C-2",), ("C-3",)], module.VIP_SCHEMA)
    orders.createOrReplaceTempView("raw_orders")
    vip.createOrReplaceTempView("vip")
    sql = runtime.sql("""
        WITH parsed AS (
            SELECT order_id, customer_id, TRY_CAST(raw_amount AS DOUBLE) AS amount,
                   TRY_TO_TIMESTAMP(order_ts) AS parsed_ts
            FROM raw_orders
            WHERE status <> 'CANCELLED'
        ), ranked AS (
            SELECT *, ROW_NUMBER() OVER (
                PARTITION BY customer_id ORDER BY parsed_ts DESC, order_id DESC
            ) AS rn
            FROM parsed WHERE amount IS NOT NULL
        ), eligible AS (
            SELECT CASE WHEN amount >= 500.0 THEN 'HIGH' ELSE 'STANDARD' END AS order_tier,
                   amount
            FROM ranked
            WHERE rn = 1 AND EXISTS (SELECT 1 FROM vip WHERE vip.customer_id = ranked.customer_id)
        )
        SELECT order_tier, COUNT(*) AS order_count, ROUND(SUM(amount), 2) AS total_revenue
        FROM eligible GROUP BY order_tier HAVING SUM(amount) >= 200.0
    """)
    actual = submitted.summarize_latest_vip_orders(orders, vip)
    expected = runtime.createDataFrame(
        [("HIGH", 1, 600.0), ("STANDARD", 1, 300.0)],
        "order_tier STRING, order_count LONG, total_revenue DOUBLE",
    )
    assertSchemaEqual(actual.schema, expected.schema)
    assertDataFrameEqual(actual, expected, rtol=0, atol=0)
    assertDataFrameEqual(actual, sql, rtol=0, atol=0)

    borderline = runtime.createDataFrame(
        [
            ("O-7", "C-1", "99.999", "2025-01-01 10:00:00", "PAID"),
            ("O-8", "C-3", "100.000", "2025-01-01 10:00:00", "PAID"),
            ("O-9", "C-3", "bad", "2025-02-01 10:00:00", "PAID"),
        ],
        module.ORDER_SCHEMA,
    )
    assert submitted.summarize_latest_vip_orders(borderline, vip).collect() == []


def test_bank_csv_date_and_numeric_parsing(runtime):
    module = load_example(next((ROOT / "labs" / "02_production_patterns").glob("044_*.py")))
    source = runtime.createDataFrame(
        [
            ("1", "A", "1.23", None, "2024-02-29", None),
            ("2", "B", "bad", None, "2024-02-30", None),
            ("3", "C", "9.00", None, None, None),
        ],
        module.BANK_CSV_SCHEMA,
    )
    actual = module.transform_parse_bank_csv(source).select("txn_id_num", "amount", "txn_date", "is_valid")
    assert actual.schema.simpleString() == "struct<txn_id_num:bigint,amount:decimal(14,2),txn_date:date,is_valid:boolean>"
    assert actual.orderBy("txn_id_num").collect() == [
        (1, Decimal("1.23"), date(2024, 2, 29), True),
        (2, None, None, False),
        (3, Decimal("9.00"), None, False),
    ]


def test_functions_alias_calls_exist_in_pinned_spark():
    from pyspark.sql import functions as F

    unsupported = []
    for path in sorted(ROOT.glob("0*/**/*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and isinstance(node.func.value, ast.Name)
                and node.func.value.id == "F"
                and not hasattr(F, node.func.attr)
            ):
                unsupported.append(f"{path.relative_to(ROOT)}:{node.lineno}: F.{node.func.attr}")
    assert not unsupported, "\n".join(unsupported)

def test_shared_activity_streaks(runtime):
    module = load_example(next((ROOT / "labs" / "01_foundations").glob("029_*.py")))
    fixture = json.loads((ROOT / "fixtures/shared/activity-streaks.json").read_text())
    events = [
        (event_id, player, date.fromisoformat(day), xp)
        for event_id, player, day, xp in fixture["events"]
    ]
    source = runtime.createDataFrame(
        events, "activity_id INT, player_id STRING, activity_date DATE, xp_earned INT"
    )
    result = module.activity_streaks(source)
    assert result.columns == fixture["output_columns"]
    assert result.schema.simpleString() == (
        "struct<player_id:string,streak_start_date:date,streak_end_date:date,"
        "streak_duration_days:bigint,total_streak_xp:bigint,reward_status:string>"
    )
    assert [[player, start.isoformat(), end.isoformat(), count, xp, reward]
            for player, start, end, count, xp, reward in result.collect()] == fixture["expected_rows"]
    assert module.activity_streaks(source.limit(0)).collect() == []
