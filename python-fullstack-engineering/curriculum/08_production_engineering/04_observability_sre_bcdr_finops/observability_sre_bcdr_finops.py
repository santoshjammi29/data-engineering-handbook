"""Level 08, Module 04: Observability, SRE, BC/DR, Chaos Engineering & FinOps."""

from __future__ import annotations

import json
import secrets
from decimal import ROUND_HALF_EVEN, Decimal
from typing import Any

import structlog


def _redact_pii(_: Any, __: str, event_dict: dict[str, Any]) -> dict[str, Any]:
    for sensitive in ("pan", "iban", "authorization", "password"):
        if sensitive in event_dict:
            event_dict[sensitive] = "[REDACTED]"
    return event_dict


def example_structlog_pii_redaction_logger() -> dict[str, Any]:
    """Configure a real structlog JSON pipeline that redacts sensitive fields."""
    captured: list[str] = []

    class ListLogger:
        def msg(self, payload: str) -> None:
            captured.append(payload)

        info = msg

    logger = structlog.wrap_logger(
        ListLogger(),
        processors=[_redact_pii, structlog.processors.JSONRenderer()],
    )
    logger.info("payment_processed", tx_id="TX-99", iban="GB00EXAM00000000000000")
    parsed = json.loads(captured[0])
    assert parsed["iban"] == "[REDACTED]"
    assert parsed["tx_id"] == "TX-99"
    return parsed


def example_otel_traceparent_propagation() -> dict[str, str]:
    """Generate and parse a W3C Trace Context traceparent header."""
    trace_id = secrets.token_hex(16)
    span_id = secrets.token_hex(8)
    traceparent = f"00-{trace_id}-{span_id}-01"
    parts = traceparent.split("-")
    assert len(parts) == 4 and len(parts[1]) == 32 and len(parts[2]) == 16
    return {"traceparent": traceparent, "trace_id": trace_id, "span_id": span_id}


def example_slo_error_budget_and_burn_rate() -> dict[str, Any]:
    """Compute 30-day SLO error budget and multi-window burn rate."""
    slo_target = Decimal("0.999")  # 99.9% availability
    total_requests = 1_000_000
    failed_requests = 400
    allowed_errors = int(Decimal(total_requests) * (Decimal("1") - slo_target))
    budget_consumed_pct = (Decimal(failed_requests) / Decimal(allowed_errors) * Decimal("100")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_EVEN
    )
    assert allowed_errors == 1000
    assert budget_consumed_pct == Decimal("40.00")
    return {"allowed_errors": allowed_errors, "budget_consumed_pct": budget_consumed_pct}


def example_bcdr_rto_rpo_verifier() -> dict[str, Any]:
    """Verify DR failover drill measurements against Tier-1 RTO/RPO targets."""
    target = {"rto_minutes": 30, "rpo_minutes": 5}
    measured_drill = {"rto_minutes": 18, "rpo_minutes": 2}
    rto_ok = measured_drill["rto_minutes"] <= target["rto_minutes"]
    rpo_ok = measured_drill["rpo_minutes"] <= target["rpo_minutes"]
    assert rto_ok and rpo_ok
    return {"rto_compliant": rto_ok, "rpo_compliant": rpo_ok}


def example_chaos_fault_injection_and_finops() -> dict[str, Any]:
    """Simulate a controlled chaos fallback test and compute FinOps cost per 1M transactions."""
    def call_with_fallback(inject_fault: bool) -> str:
        try:
            if inject_fault:
                raise TimeoutError("chaos_injected_latency_spike")
            return "PRIMARY_OK"
        except TimeoutError:
            return "FALLBACK_CACHE_OK"

    chaos_result = call_with_fallback(inject_fault=True)
    assert chaos_result == "FALLBACK_CACHE_OK"

    monthly_cloud_cost_usd = Decimal("4250.00")
    monthly_txns_millions = Decimal("12.5")
    cost_per_million = (monthly_cloud_cost_usd / monthly_txns_millions).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_EVEN
    )
    assert cost_per_million == Decimal("340.00")
    return {"chaos_outcome": chaos_result, "cost_per_1m_txns_usd": cost_per_million}


def run_all() -> dict[str, Any]:
    return {
        "structlog_pii_redaction_logger": example_structlog_pii_redaction_logger(),
        "otel_traceparent_propagation": example_otel_traceparent_propagation(),
        "slo_error_budget_and_burn_rate": example_slo_error_budget_and_burn_rate(),
        "bcdr_rto_rpo_verifier": example_bcdr_rto_rpo_verifier(),
        "chaos_fault_injection_and_finops": example_chaos_fault_injection_and_finops(),
    }


if __name__ == "__main__":
    results = run_all()
    print(f"Executed {len(results)} examples successfully.")
