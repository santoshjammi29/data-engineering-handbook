"""Level 05, Module 05: Idempotency, Rate Limiting, Structured Errors & Graceful Shutdown."""

from __future__ import annotations

import contextvars
import hashlib
import json
from dataclasses import dataclass
from typing import Any

CORRELATION_ID: contextvars.ContextVar[str] = contextvars.ContextVar("correlation_id", default="")


def example_idempotency_key_store() -> dict[str, Any]:
    """Enforce Idempotency-Key deduplication with payload-hash conflict detection."""
    store: dict[str, tuple[str, dict[str, Any]]] = {}

    def submit_payment(key: str, payload: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        digest = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
        if key in store:
            saved_digest, saved_resp = store[key]
            if saved_digest != digest:
                return 409, {"error": "idempotency_payload_mismatch"}
            return 200, {**saved_resp, "replayed": True}
        resp = {"payment_id": "PAY-9001", "replayed": False}
        store[key] = (digest, resp)
        return 201, resp

    s1, r1 = submit_payment("idem-001", {"amount": "500.00", "ccy": "GBP"})
    s2, r2 = submit_payment("idem-001", {"amount": "500.00", "ccy": "GBP"})
    s3, r3 = submit_payment("idem-001", {"amount": "999.00", "ccy": "GBP"})
    assert s1 == 201 and r1["replayed"] is False
    assert s2 == 200 and r2["replayed"] is True
    assert s3 == 409
    return {"first": s1, "replay": s2, "conflict": s3}


@dataclass
class TokenBucket:
    capacity: float
    refill_per_sec: float
    tokens: float
    last_ts: float

    def allow(self, now_ts: float) -> bool:
        elapsed = max(0.0, now_ts - self.last_ts)
        self.tokens = min(self.capacity, self.tokens + elapsed * self.refill_per_sec)
        self.last_ts = now_ts
        if self.tokens >= 1.0:
            self.tokens -= 1.0
            return True
        return False


def example_token_bucket_rate_limiter() -> dict[str, Any]:
    """Simulate a token-bucket rate limiter enforcing burst + sustained throughput."""
    bucket = TokenBucket(capacity=2.0, refill_per_sec=1.0, tokens=2.0, last_ts=100.0)
    decisions = [
        bucket.allow(100.0),  # True (1 left)
        bucket.allow(100.0),  # True (0 left)
        bucket.allow(100.0),  # False (429)
        bucket.allow(101.0),  # True (refilled 1)
    ]
    assert decisions == [True, True, False, True]
    return {"decisions": decisions}


def example_rfc9457_problem_details() -> dict[str, Any]:
    """Construct an RFC 9457 Problem Details error payload."""
    problem = {
        "type": "https://api.example.com/problems/insufficient-funds",
        "title": "Insufficient Available Balance",
        "status": 422,
        "detail": "Account ACC-100001 has insufficient cleared balance for this debit.",
        "instance": "/api/v1/payments/PAY-9002",
        "correlation_id": "corr-00000000-0000-0000-0000-000000000099",
    }
    assert problem["status"] == 422
    assert "traceback" not in problem
    return problem


def example_correlation_id_propagation() -> dict[str, str]:
    """Propagate X-Correlation-ID across downstream service hops via contextvars."""
    token = CORRELATION_ID.set("corr-abc-123")
    try:
        outbound_headers = {"X-Correlation-ID": CORRELATION_ID.get()}
        assert outbound_headers["X-Correlation-ID"] == "corr-abc-123"
        return outbound_headers
    finally:
        CORRELATION_ID.reset(token)


def example_graceful_shutdown_drain() -> dict[str, Any]:
    """Verify readiness transitions to 503 during SIGTERM while in-flight requests drain."""
    accepting_traffic = True
    in_flight = 3
    accepting_traffic = False  # SIGTERM received -> readiness probe fails
    readiness_status = 200 if accepting_traffic else 503
    while in_flight > 0:
        in_flight -= 1
    assert readiness_status == 503
    assert in_flight == 0
    return {"readiness_status": readiness_status, "remaining_in_flight": in_flight}


def run_all() -> dict[str, Any]:
    return {
        "idempotency_key_store": example_idempotency_key_store(),
        "token_bucket_rate_limiter": example_token_bucket_rate_limiter(),
        "rfc9457_problem_details": example_rfc9457_problem_details(),
        "correlation_id_propagation": example_correlation_id_propagation(),
        "graceful_shutdown_drain": example_graceful_shutdown_drain(),
    }


if __name__ == "__main__":
    results = run_all()
    print(f"Executed {len(results)} examples successfully.")
