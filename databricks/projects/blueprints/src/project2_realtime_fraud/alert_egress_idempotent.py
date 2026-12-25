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
  3. Delivery-guarantee contract: setting `partitionKey` to a deterministic
     SHA-256 `dedup_key` ONLY controls Event Hubs partition routing and key-level
     ordering. It does NOT suppress duplicate messages on producer retries,
     microbatch retries, or crashes between external publication and Spark
     checkpoint commit. Therefore, `write_idempotent_alerts_to_event_hub` alone
     provides **at-least-once delivery**, NOT exactly-once delivery. To achieve
     **idempotent business effects**, downstream consumers (or a transactional
     egress boundary) MUST check and record `dedup_key` in a durable idempotency
     store before executing side effects (modeled locally by
     `IdempotentAlertLedger`).
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from pyspark.sql import DataFrame


def mask_card_number(card_number: str | None) -> str:
    """Mask a payment card PAN to its last 4 digits (PCI-DSS safe)."""
    if not card_number:
        return "XXXX-XXXX-XXXX-XXXX"
    digits = re.sub(r"[^0-9]", "", card_number)
    if len(digits) < 4:
        return "XXXX-XXXX-XXXX-XXXX"
    return f"XXXX-XXXX-XXXX-{digits[-4:]}"


def compute_alert_dedup_key(account_id: str, event_time: str, rule_name: str) -> str:
    """Return a collision-free deterministic SHA-256 business key.

    Uses canonical UTF-8 JSON array encoding (instead of ``||`` string
    concatenation) so delimiter characters inside field values cannot collide
    and output matches Spark ``F.to_json(F.array(...))``.
    """
    payload = json.dumps(
        [account_id, event_time, rule_name],
        separators=(",", ":"),
        ensure_ascii=False,
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


@dataclass
class IdempotentAlertLedger:
    """Reference consumer-side durable deduplication ledger (local model).

    In production this must be backed by a transactional store (e.g., Delta MERGE,
    PostgreSQL/Cosmos unique constraint, or Redis with durability & TTL policy).
    """

    processed_keys: set[str] = field(default_factory=set)
    accepted_alerts: list[dict[str, Any]] = field(default_factory=list)
    suppressed_duplicates: int = 0

    def ingest(self, dedup_key: str, alert_body: dict[str, Any]) -> bool:
        """Accept an alert once per ``dedup_key``; return False if duplicate."""
        if dedup_key in self.processed_keys:
            self.suppressed_duplicates += 1
            return False
        self.processed_keys.add(dedup_key)
        self.accepted_alerts.append(alert_body)
        return True


def publish_microbatch_with_failure_injection(
    alerts: list[dict[str, Any]],
    sink_publish: Callable[[str, str], None],
    fail_before_checkpoint: bool = False,
) -> dict[str, int]:
    """Simulate Spark foreachBatch egress with optional post-publish crash.

    Demonstrates why at-least-once publication without a consumer idempotency
    ledger produces duplicates when a driver fails before checkpoint commit.
    """
    published = 0
    for alert in alerts:
        key = compute_alert_dedup_key(
            alert["account_id"], alert["event_time"], alert["rule_name"]
        )
        sink_publish(key, json.dumps(alert, sort_keys=True))
        published += 1

    if fail_before_checkpoint:
        raise RuntimeError(
            "Simulated driver failure after external publication and before checkpoint commit"
        )
    return {"published": published}


def write_idempotent_alerts_to_event_hub(
    micro_batch_df: DataFrame,
    batch_id: int,
    event_hubs_egress_conf: dict[str, Any] | None = None,
) -> None:
    """Publish PCI-masked, deterministically keyed fraud alerts asynchronously.

    NOTE: This function alone guarantees **at-least-once** delivery. Downstream
    consumers MUST deduplicate on ``dedup_key`` (``partitionKey``) using a
    durable store to prevent duplicate fraud alerts after microbatch retries.

    Designed for use both in Structured Streaming `.foreachBatch(...)` and in
    Lakeflow Spark Declarative Pipelines `@dp.foreach_batch_sink`.
    """
    from pyspark.sql import functions as F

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

    # Collision-free deterministic key used for partition routing AND downstream consumer dedup.
    alerts = (
        masked_df.withColumn("batch_id", F.lit(batch_id))
        .withColumn(
            "dedup_key",
            F.sha2(
                F.to_json(
                    F.array(
                        F.col("account_id").cast("string"),
                        F.col("event_time").cast("string"),
                        F.col("rule_name").cast("string"),
                    )
                ),
                256,
            ),
        )
        .select(
            F.col("dedup_key").alias("partitionKey"),
            F.to_json(F.struct("*")).alias("body"),
        )
    )

    # At-least-once publish to external Event Hub / queue.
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
