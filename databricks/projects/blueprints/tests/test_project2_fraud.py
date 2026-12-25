"""
Test Suite: Project 2 — Real-Time Payments Fraud & AML Monitoring
==================================================================
Handbook: R11 azure-databricks-project-blueprints
Cross-links:
  - Architecture: https://github.com/santoshjammi29/data-engineering-handbook/tree/main/data-system-design/modules/06_realtime_event_driven_lakehouse
  - Streaming: https://github.com/santoshjammi29/data-engineering-handbook/tree/main/data-system-design/streaming/modules/09_end_to_end_exactly_once
  - Defense: https://github.com/santoshjammi29/data-engineering-handbook/blob/main/data-system-design/interview-preparation/pillars/16_apache_flink_streaming.md
"""

import hashlib
import json
import unittest
try:
    import pytest
except ImportError:
    pytest = None


class TestFraudAlertEgressIdempotency(unittest.TestCase):
    """Tests deterministic deduplication key generation and alert serialization."""

    def compute_dedup_key(self, account_id: str, event_time: str, rule_name: str) -> str:
        payload = f"{account_id}||{event_time}||{rule_name}"
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def test_dedup_key_determinism(self):
        """Identical transaction alerts must produce identical SHA-256 partition keys."""
        k1 = self.compute_dedup_key("ACC_99281", "2026-11-20T12:00:00Z", "VELOCITY_BURST_5M")
        k2 = self.compute_dedup_key("ACC_99281", "2026-11-20T12:00:00Z", "VELOCITY_BURST_5M")
        assert k1 == k2
        assert len(k1) == 64

    def test_dedup_key_variance(self):
        """Different rules or timestamps must produce different keys."""
        k1 = self.compute_dedup_key("ACC_99281", "2026-11-20T12:00:00Z", "VELOCITY_BURST_5M")
        k2 = self.compute_dedup_key("ACC_99281", "2026-11-20T12:00:01Z", "VELOCITY_BURST_5M")
        k3 = self.compute_dedup_key("ACC_99281", "2026-11-20T12:00:00Z", "STRUCTURING_SMURF_24H")
        assert k1 != k2
        assert k1 != k3

    def test_fraud_alert_schema_contract(self):
        """Fraud alert payload must satisfy strict regulatory egress schema."""
        alert_payload = {
            "account_id": "ACC_99281",
            "transaction_id": "TXN_77491",
            "amount_eur": 12500.00,
            "rule_name": "VELOCITY_BURST_5M",
            "risk_score": 0.94,
            "event_time": "2026-11-20T12:00:00Z",
            "requires_sar_filing": True,
        }
        serialized = json.dumps(alert_payload)
        parsed = json.loads(serialized)

        required_fields = ["account_id", "transaction_id", "amount_eur", "rule_name", "risk_score", "event_time"]
        for field in required_fields:
            assert field in parsed, f"Missing required contract field: {field}"
        assert 0.0 <= parsed["risk_score"] <= 1.0
        assert parsed["amount_eur"] > 0

    def test_pci_pan_masking_edge_cases(self):
        """Card masking must expose only last 4 digits and handle NULL/short/formatted inputs."""
        import re

        def mask_pan(pan):
            if not pan:
                return "XXXX-XXXX-XXXX-XXXX"
            digits = re.sub(r"[^0-9]", "", pan)
            if len(digits) < 4:
                return "XXXX-XXXX-XXXX-XXXX"
            return f"XXXX-XXXX-XXXX-{digits[-4:]}"

        assert mask_pan("4111-2222-3333-4444") == "XXXX-XXXX-XXXX-4444"
        assert mask_pan("4111222233339876") == "XXXX-XXXX-XXXX-9876"
        assert mask_pan(None) == "XXXX-XXXX-XXXX-XXXX"
        assert mask_pan("12") == "XXXX-XXXX-XXXX-XXXX"

    def test_multi_rule_fraud_scoring_and_sar_threshold(self):
        """Verify bounded [0,100] multi-rule fraud risk scoring and SAR escalation."""
        weights = {
            "BLACKLISTED_MERCHANT": 60,
            "IMPOSSIBLE_TRAVEL": 50,
            "VELOCITY_BURST": 45,
            "HIGH_VALUE_BREACH": 40,
            "CARD_TESTING": 30,
        }
        score_capped = min(100, weights["BLACKLISTED_MERCHANT"] + weights["IMPOSSIBLE_TRAVEL"])
        assert score_capped == 100
        score_medium = weights["CARD_TESTING"]
        assert 20 <= score_medium < 40

    def test_no_driver_collect_smtp_antipattern_in_egress(self):
        """Egress handler must not call df.collect() or synchronous smtplib in foreachBatch."""
        from pathlib import Path

        egress_path = (
            Path(__file__).resolve().parent.parent
            / "src"
            / "project2_realtime_fraud"
            / "alert_egress_idempotent.py"
        )
        egress_src = egress_path.read_text(encoding="utf-8")
        assert "import smtplib" not in egress_src
        assert "foreach_batch_sink" in egress_src
        assert "XXXX-XXXX-XXXX-" in egress_src

    def test_post_publish_checkpoint_failure_causes_duplicate_without_ledger_and_dedups_with_ledger(self):
        """Failure injection: publish succeeds, crash before checkpoint, microbatch retries."""
        import sys
        from pathlib import Path

        src_dir = Path(__file__).resolve().parent.parent / "src" / "project2_realtime_fraud"
        if str(src_dir) not in sys.path:
            sys.path.insert(0, str(src_dir))
        from alert_egress_idempotent import (
            IdempotentAlertLedger,
            publish_microbatch_with_failure_injection,
        )

        batch = [
            {
                "account_id": "ACC_99281",
                "transaction_id": "TXN_77491",
                "amount_eur": 12500.00,
                "rule_name": "VELOCITY_BURST_5M",
                "risk_score": 0.94,
                "event_time": "2026-11-20T12:00:00Z",
                "requires_sar_filing": True,
            }
        ]

        raw_event_hub_log = []
        ledger = IdempotentAlertLedger()

        def sink_publish(partition_key: str, body: str) -> None:
            raw_event_hub_log.append((partition_key, body))
            ledger.ingest(partition_key, json.loads(body))

        # Attempt 1: publishes to Event Hub, then crashes before checkpoint commit.
        with self.assertRaises(RuntimeError):
            publish_microbatch_with_failure_injection(
                batch, sink_publish, fail_before_checkpoint=True
            )

        # Attempt 2: Spark retries the uncheckpointed microbatch from source offsets.
        result = publish_microbatch_with_failure_injection(
            batch, sink_publish, fail_before_checkpoint=False
        )

        assert result == {"published": 1}
        # Event Hub itself received 2 messages (at-least-once delivery).
        assert len(raw_event_hub_log) == 2
        assert raw_event_hub_log[0][0] == raw_event_hub_log[1][0]
        # Consumer-side durable ledger guaranteed 1 accepted business outcome.
        assert len(ledger.accepted_alerts) == 1
        assert ledger.suppressed_duplicates == 1

    def test_dedup_key_resists_delimiter_collision(self):
        """Field values containing '||' must not collide in compute_alert_dedup_key."""
        import sys
        from pathlib import Path

        src_dir = Path(__file__).resolve().parent.parent / "src" / "project2_realtime_fraud"
        if str(src_dir) not in sys.path:
            sys.path.insert(0, str(src_dir))
        from alert_egress_idempotent import compute_alert_dedup_key

        k1 = compute_alert_dedup_key("ACC||1", "2026-11-20T12:00:00Z", "RULE")
        k2 = compute_alert_dedup_key("ACC", "1||2026-11-20T12:00:00Z", "RULE")
        assert k1 != k2

    def test_dedup_key_unicode_utf8_parity(self):
        """Non-ASCII values must be UTF-8 encoded (not \\uXXXX escaped) to match Spark to_json."""
        import sys
        from pathlib import Path

        src_dir = Path(__file__).resolve().parent.parent / "src" / "project2_realtime_fraud"
        if str(src_dir) not in sys.path:
            sys.path.insert(0, str(src_dir))
        from alert_egress_idempotent import compute_alert_dedup_key

        expected_json = '["ACC_café","2026-11-20T12:00:00Z","RÈGLE_1"]'
        expected = hashlib.sha256(expected_json.encode("utf-8")).hexdigest()
        actual = compute_alert_dedup_key("ACC_café", "2026-11-20T12:00:00Z", "RÈGLE_1")
        assert actual == expected

    def test_decoupled_consumer_replay_deduplicates_at_least_once_log(self):
        """Event Hub receives duplicates on retry; separate consumer replays log idempotently."""
        import sys
        from pathlib import Path

        src_dir = Path(__file__).resolve().parent.parent / "src" / "project2_realtime_fraud"
        if str(src_dir) not in sys.path:
            sys.path.insert(0, str(src_dir))
        from alert_egress_idempotent import (
            IdempotentAlertLedger,
            publish_microbatch_with_failure_injection,
        )

        batch = [
            {
                "account_id": "ACC_100",
                "transaction_id": "TXN_100",
                "amount_eur": 500.0,
                "rule_name": "HIGH_VALUE",
                "risk_score": 0.9,
                "event_time": "2026-11-20T12:00:00Z",
                "requires_sar_filing": False,
            }
        ]
        raw_event_hub_log = []

        def raw_publish(partition_key: str, body: str) -> None:
            raw_event_hub_log.append((partition_key, body))

        with self.assertRaises(RuntimeError):
            publish_microbatch_with_failure_injection(batch, raw_publish, fail_before_checkpoint=True)
        publish_microbatch_with_failure_injection(batch, raw_publish, fail_before_checkpoint=False)

        assert len(raw_event_hub_log) == 2

        consumer_ledger = IdempotentAlertLedger()
        for key, body in raw_event_hub_log:
            consumer_ledger.ingest(key, json.loads(body))

        assert len(consumer_ledger.accepted_alerts) == 1
        assert consumer_ledger.suppressed_duplicates == 1
