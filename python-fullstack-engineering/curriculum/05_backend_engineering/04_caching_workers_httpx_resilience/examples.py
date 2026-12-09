"""Level 05, Module 04: Caching, Workers, HTTPX & Resilience."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

import httpx
from tenacity import retry, stop_after_attempt


def example_cache_aside_with_ttl() -> dict[str, Any]:
    """Simulate a Redis cache-aside layer with TTL expiration and origin load tracking."""
    cache: dict[str, tuple[float, str]] = {}
    origin_loads = 0

    def get_fx_rate(pair: str, now_ts: float) -> str:
        nonlocal origin_loads
        entry = cache.get(pair)
        if entry is not None and entry[0] > now_ts:
            return entry[1]
        origin_loads += 1
        rate = "1.2745"
        cache[pair] = (now_ts + 60.0, rate)
        return rate

    r1 = get_fx_rate("GBP/USD", 1000.0)  # miss -> load
    r2 = get_fx_rate("GBP/USD", 1030.0)  # hit
    r3 = get_fx_rate("GBP/USD", 1065.0)  # expired -> reload
    assert r1 == r2 == r3 == "1.2745"
    assert origin_loads == 2
    return {"rate": r1, "origin_loads": origin_loads}


def example_httpx_mock_transport_client() -> dict[str, Any]:
    """Use httpx.Client with MockTransport and explicit connect/read timeouts."""
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/v1/sanctions/check":
            return httpx.Response(200, json={"entity": "ACME LTD", "match": False})
        return httpx.Response(404, json={"error": "not_found"})

    transport = httpx.MockTransport(handler)
    timeout = httpx.Timeout(connect=2.0, read=5.0, write=5.0, pool=2.0)
    with httpx.Client(base_url="https://compliance.example.com", transport=transport, timeout=timeout) as client:
        resp = client.get("/v1/sanctions/check")
        resp.raise_for_status()
        data = resp.json()

    assert data["match"] is False
    return data


def example_worker_queue_and_dlq() -> dict[str, Any]:
    """Simulate Celery/Azure Service Bus worker retries with Dead-Letter Queue routing."""
    queue = [
        {"msg_id": "M-1", "payload": {"amount": "100.00"}, "attempts": 0},
        {"msg_id": "M-2", "payload": {"amount": "CORRUPT"}, "attempts": 0},
    ]
    processed: list[str] = []
    dlq: list[dict[str, Any]] = []
    max_attempts = 3

    while queue:
        msg = queue.pop(0)
        msg["attempts"] = int(msg["attempts"]) + 1
        amount = str(msg["payload"]["amount"])
        if amount == "CORRUPT":
            if msg["attempts"] >= max_attempts:
                dlq.append({"msg_id": msg["msg_id"], "reason": "max_delivery_exceeded"})
            else:
                queue.append(msg)
        else:
            processed.append(str(msg["msg_id"]))

    assert processed == ["M-1"]
    assert len(dlq) == 1 and dlq[0]["msg_id"] == "M-2"
    return {"processed": processed, "dlq": dlq}


def example_sse_event_stream_framing() -> list[str]:
    """Format Server-Sent Event (SSE) frames for real-time job progress streaming."""
    events = [
        {"id": "1", "event": "job_progress", "data": {"job": "recon-eod", "pct": 50}},
        {"id": "2", "event": "job_complete", "data": {"job": "recon-eod", "pct": 100}},
    ]
    frames = [
        f"id: {e['id']}\nevent: {e['event']}\ndata: {json.dumps(e['data'])}\n\n"
        for e in events
    ]
    assert frames[0].startswith("id: 1\nevent: job_progress\n")
    assert frames[1].endswith("\n\n")
    return frames


@dataclass
class SimpleCircuitBreaker:
    failure_threshold: int = 2
    failures: int = 0
    state: str = field(default="CLOSED")

    def record_failure(self) -> None:
        self.failures += 1
        if self.failures >= self.failure_threshold:
            self.state = "OPEN"

    def record_success(self) -> None:
        self.failures = 0
        self.state = "CLOSED"


def example_tenacity_retry_and_circuit_breaker() -> dict[str, Any]:
    """Combine Tenacity retries for transient faults with a Circuit Breaker."""
    attempts = 0

    @retry(stop=stop_after_attempt(3))
    def flaky_call() -> str:
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            raise ConnectionError("transient upstream timeout")
        return "OK"

    outcome = flaky_call()
    cb = SimpleCircuitBreaker(failure_threshold=2)
    cb.record_failure()
    cb.record_failure()
    assert outcome == "OK" and attempts == 3
    assert cb.state == "OPEN"
    return {"retry_attempts": attempts, "outcome": outcome, "circuit_state": cb.state}


def run_all() -> dict[str, Any]:
    return {
        "cache_aside_with_ttl": example_cache_aside_with_ttl(),
        "httpx_mock_transport_client": example_httpx_mock_transport_client(),
        "worker_queue_and_dlq": example_worker_queue_and_dlq(),
        "sse_event_stream_framing": example_sse_event_stream_framing(),
        "tenacity_retry_and_circuit_breaker": example_tenacity_retry_and_circuit_breaker(),
    }


if __name__ == "__main__":
    results = run_all()
    print(f"Executed {len(results)} examples successfully.")
