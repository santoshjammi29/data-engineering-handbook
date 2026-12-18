"""
Project 2: Idempotent Alert Egress Handler & Lakeflow SDP Foreach-Batch Sink
============================================================================
Production Guardrails:
  1. Never call `df.collect()` + synchronous SMTP inside `foreachBatch` /
     `@dp.foreach_batch_sink` in high-throughput production streams (blocks the
     Spark driver, risks Driver OOM on alert storms, and breaks micro-batch SLAs).
     Instead, publish masked, deterministically keyed payloads asynchronously to
     Azure Event Hubs / Service Bus / Event Grid for downstream notification workers.
  2. Always mask PAN / card numbers to the last 4 digits (`XXXX-XXXX-XXXX-1234`)
     before external egress to maintain PCI-DSS scope isolation.
  3. Generate a deterministic SHA-256 `dedup_key` so retries after micro-batch
     failures are idempotent at downstream consumers.
"""

from __future__ import annotations

import hashlib
import re
from typing import Any

from pyspark.sql import DataFrame
from pyspark.sql import functions as F


def mask_card_number(card_number: str | None) -> str:
    """Mask a payment card PAN to its last 4 digits (PCI-DSS safe)."""
    if not card_number:
        return "XXXX-XXXX-XXXX-XXXX"
    digits = re.sub(r"[^0-9]", "", card_number)
    if len(digits) < 4:
        return "XXXX-XXXX-XXXX-XXXX"
    return f"XXXX-XXXX-XXXX-{digits[-4:]}"


def compute_alert_dedup_key(account_id: str, event_time: str, rule_name: str) -> str:
    """Compute a deterministic SHA-256 deduplication key for idempotent egress."""
    payload = f"{account_id}||{event_time}||{rule_name}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def write_idempotent_alerts_to_event_hub(
    micro_batch_df: DataFrame,
    batch_id: int,
    event_hubs_egress_conf: dict[str, Any] | None = None,
) -> None:
    """Publish PCI-masked, deterministically keyed fraud alerts asynchronously.

    Designed for use both in Structured Streaming `.foreachBatch(...)` and in
    Lakeflow Spark Declarative Pipelines `@dp.foreach_batch_sink`.
    """
    if micro_batch_df.isEmpty():
        return

    masked_df = micro_batch_df
    if "card_number" in micro_batch_df.columns:
        digits_only = F.regexp_replace(F.col("card_number"), r"[^0-9]", "")
        masked_df = masked_df.withColumn(
            "card_number_masked",
            F.when(
                F.length(digits_only) >= 4,
                F.concat(F.lit("XXXX-XXXX-XXXX-"), F.substring(digits_only, -4, 4)),
            ).otherwise(F.lit("XXXX-XXXX-XXXX-XXXX")),
        ).drop("card_number")

    alerts = (
        masked_df.withColumn("batch_id", F.lit(batch_id))
        .withColumn(
            "dedup_key",
            F.sha2(
                F.concat_ws(
                    "||",
                    F.col("account_id").cast("string"),
                    F.col("event_time").cast("string"),
                    F.col("rule_name").cast("string"),
                ),
                256,
            ),
        )
        .select(
            F.col("dedup_key").alias("partitionKey"),
            F.to_json(F.struct("*")).alias("body"),
        )
    )

    (
        alerts.write.format("azureEventHubs")
        .options(**(event_hubs_egress_conf or {}))
        .save()
    )


# ---------------------------------------------------------------------------
# Lakeflow Spark Declarative Pipelines (`pyspark.pipelines`) Reference Wiring
# ---------------------------------------------------------------------------
LAKEFLOW_FOREACH_BATCH_SINK_TEMPLATE = """
from pyspark import pipelines as dp

@dp.foreach_batch_sink(name="fraud_alert_egress_sink")
def fraud_alert_egress(batch_df, batch_id):
    # Asynchronous distributed write (never df.collect() + synchronous SMTP)
    write_idempotent_alerts_to_event_hub(batch_df, batch_id, event_hubs_egress_conf)

@dp.append_flow(target="fraud_alert_egress_sink")
def route_fraud_alerts():
    return spark.readStream.table("prod_lakehouse.gold.gold_fraud_alerts")
""".strip()
