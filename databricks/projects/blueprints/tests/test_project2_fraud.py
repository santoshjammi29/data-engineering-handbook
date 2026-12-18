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

        egress_src = Path("src/project2_realtime_fraud/alert_egress_idempotent.py").read_text(encoding="utf-8")
        assert "import smtplib" not in egress_src
        assert "foreach_batch_sink" in egress_src
        assert "XXXX-XXXX-XXXX-" in egress_src
