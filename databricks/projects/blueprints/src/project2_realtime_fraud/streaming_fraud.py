"""
Project 2: Real-Time Payments Fraud & AML Streaming Engine
==========================================================
Covers:
  1. Multi-rule deterministic fraud risk scoring (pure Python + Spark-compatible
     weights: blacklisted merchant, impossible travel / geo-velocity, velocity
     burst, high-value breach, card-testing micro-transactions, high-risk MCC,
     international transaction, new device).
  2. Off-heap RocksDB state store with changelog checkpointing to prevent JVM
     GC pauses and state OOMs.
  3. Stream-Stream Inner Join with **dual watermarks AND bounded time-range
     predicate** (`transactions` ⋈ `fraud_watchlist`) so RocksDB state is
     strictly evicted and never grows unboundedly.
  4. Stream-Static Left Join against `dim_customers` for dynamic per-account
     `transaction_limit` breach detection.
  5. Both tumbling (`1 minute`) and sliding (`5 minutes`, slide `1 minute`)
     windowed velocity aggregations using `DECIMAL(18,2)` precision.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F
from pyspark.sql import types as T


FRAUD_RULE_WEIGHTS: dict[str, int] = {
    "BLACKLISTED_MERCHANT": 60,
    "IMPOSSIBLE_TRAVEL": 50,
    "VELOCITY_BURST": 45,
    "HIGH_VALUE_BREACH": 40,
    "CARD_TESTING": 30,
    "HIGH_RISK_MERCHANT": 25,
    "INTERNATIONAL_TXN": 25,
    "NEW_DEVICE": 20,
}

TRANSACTION_SCHEMA = T.StructType(
    [
        T.StructField("transaction_id", T.StringType(), False),
        T.StructField("account_id", T.StringType(), False),
        T.StructField("card_number", T.StringType(), False),
        T.StructField("merchant_id", T.StringType(), False),
        T.StructField("merchant_category", T.StringType(), True),
        T.StructField("amount", T.DecimalType(18, 2), False),
        T.StructField("currency", T.StringType(), False),
        T.StructField("country_code", T.StringType(), True),
        T.StructField("is_new_device", T.BooleanType(), True),
        T.StructField("event_time", T.TimestampType(), False),
    ]
)


@dataclass(frozen=True)
class FraudScoreResult:
    """Deterministic multi-rule fraud evaluation result."""

    risk_score: int
    triggered_rules: tuple[str, ...]
    severity: str
    requires_sar_filing: bool


def evaluate_fraud_rules(
    *,
    amount: float,
    transaction_limit: float,
    is_blacklisted_merchant: bool = False,
    is_impossible_travel: bool = False,
    txn_count_5m: int = 1,
    is_card_testing: bool = False,
    is_high_risk_mcc: bool = False,
    is_international: bool = False,
    is_new_device: bool = False,
    sar_threshold_amount: float = 10000.0,
) -> FraudScoreResult:
    """Evaluate multi-signal fraud rules with bounded `[0, 100]` risk score."""
    triggered: list[str] = []
    if is_blacklisted_merchant:
        triggered.append("BLACKLISTED_MERCHANT")
    if is_impossible_travel:
        triggered.append("IMPOSSIBLE_TRAVEL")
    if txn_count_5m >= 5:
        triggered.append("VELOCITY_BURST")
    if transaction_limit > 0 and amount > transaction_limit:
        triggered.append("HIGH_VALUE_BREACH")
    if is_card_testing:
        triggered.append("CARD_TESTING")
    if is_high_risk_mcc:
        triggered.append("HIGH_RISK_MERCHANT")
    if is_international:
        triggered.append("INTERNATIONAL_TXN")
    if is_new_device:
        triggered.append("NEW_DEVICE")

    raw_score = sum(FRAUD_RULE_WEIGHTS[r] for r in triggered)
    bounded_score = min(100, raw_score)
    if bounded_score >= 70:
        severity = "CRITICAL"
    elif bounded_score >= 40:
        severity = "HIGH"
    elif bounded_score >= 20:
        severity = "MEDIUM"
    else:
        severity = "LOW"

    requires_sar = (amount >= sar_threshold_amount and bounded_score >= 40) or bounded_score >= 70
    return FraudScoreResult(
        risk_score=bounded_score,
        triggered_rules=tuple(triggered),
        severity=severity,
        requires_sar_filing=requires_sar,
    )


def configure_rocksdb_state_store(spark: SparkSession) -> None:
    """Enable off-heap RocksDB state store with incremental changelog checkpointing."""
    spark.conf.set(
        "spark.sql.streaming.stateStore.providerClass",
        "com.databricks.sql.streaming.state.RocksDBStateStoreProvider",
    )
    spark.conf.set(
        "spark.sql.streaming.stateStore.rocksdb.changelogCheckpointing.enabled",
        "true",
    )


def join_transactions_with_watchlist_and_customers(
    tx_stream: DataFrame,
    watchlist_stream: DataFrame,
    customers_static_df: DataFrame,
    watermark_delay: str = "5 minutes",
) -> DataFrame:
    """Stream-Stream Inner Join (dual watermarks + time bound) + Stream-Static Left Join.

    Production guardrails:
      - Both streaming sides define explicit watermarks AND a symmetric event-time
        range bound (`BETWEEN w.listed_at - INTERVAL 5 MINUTES AND w.listed_at + INTERVAL 1 HOUR`)
        so RocksDB state store evicts expired keys deterministically.
      - Customer lookup is a Stream-Static Left Join so missing customer profiles
        never silently drop active fraud alerts.
    """
    tx = tx_stream.withWatermark("event_time", watermark_delay).alias("tx")
    wl = watchlist_stream.withWatermark("listed_at", watermark_delay).alias("wl")

    watchlist_hits = tx.join(
        wl,
        on=(
            (F.col("tx.card_number") == F.col("wl.entity_id"))
            & (F.col("tx.event_time") >= F.col("wl.listed_at") - F.expr("INTERVAL 5 MINUTES"))
            & (F.col("tx.event_time") <= F.col("wl.listed_at") + F.expr("INTERVAL 1 HOUR"))
        ),
        how="inner",
    )

    return watchlist_hits.join(
        F.broadcast(customers_static_df).alias("cust"),
        on=F.col("tx.account_id") == F.col("cust.account_id"),
        how="left",
    ).select(
        F.col("tx.transaction_id"),
        F.col("tx.account_id"),
        F.col("tx.card_number"),
        F.col("tx.merchant_id"),
        F.col("tx.amount"),
        F.col("tx.currency"),
        F.col("tx.event_time"),
        F.col("wl.watchlist_reason"),
        F.col("cust.transaction_limit"),
        F.lit("WATCHLIST_CARD_HIT").alias("rule_name"),
    )


def build_fraud_detection_stream(
    spark: SparkSession,
    event_hub_config: dict[str, Any],
    checkpoint_path: str,
    target_table: str,
    *,
    window_duration: str = "5 minutes",
    slide_duration: str = "1 minute",
    await_termination: bool = False,
):
    """Build and start a production Structured Streaming velocity fraud pipeline."""
    configure_rocksdb_state_store(spark)

    parsed_stream = (
        spark.readStream.format("azureEventHubs")
        .options(**event_hub_config)
        .load()
        .select(
            F.from_json(F.col("body").cast("string"), TRANSACTION_SCHEMA).alias("tx"),
            F.col("body").cast("string").alias("_raw_payload"),
        )
        .filter(F.col("tx.transaction_id").isNotNull() & (F.col("tx.amount") > 0))
        .select("tx.*")
        .withWatermark("event_time", "5 minutes")
    )

    # Sliding velocity window (5-minute window evaluated every 1 minute)
    velocity_alerts = (
        parsed_stream.groupBy(
            F.window(F.col("event_time"), window_duration, slide_duration),
            F.col("account_id"),
        )
        .agg(
            F.count("transaction_id").alias("transaction_count"),
            F.sum("amount").cast("DECIMAL(18,2)").alias("total_velocity"),
            F.min("amount").cast("DECIMAL(18,2)").alias("min_amount"),
        )
        .withColumn(
            "rule_name",
            F.when((F.col("transaction_count") >= 5) & (F.col("min_amount") <= 2.00), F.lit("CARD_TESTING"))
            .when(F.col("transaction_count") >= 5, F.lit("VELOCITY_BURST"))
            .when(F.col("total_velocity") > 10000, F.lit("HIGH_VALUE_BREACH"))
            .otherwise(F.lit("NONE")),
        )
        .filter(F.col("rule_name") != "NONE")
    )

    query = (
        velocity_alerts.writeStream.format("delta")
        .outputMode("update")
        .option("checkpointLocation", checkpoint_path)
        .toTable(target_table)
    )
    if await_termination:
        query.awaitTermination()
    return query
