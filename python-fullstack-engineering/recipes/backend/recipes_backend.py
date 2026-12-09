"""Backend & API Engineering Recipes (22 runnable FastAPI/Pydantic/HTTP recipes)."""

from __future__ import annotations

import asyncio
import hashlib
import hmac
import time
from datetime import UTC, datetime
from decimal import ROUND_HALF_EVEN, Decimal
from typing import Any

from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field


def recipe_fastapi_health_endpoint() -> dict[str, Any]:
    app = FastAPI()

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    res = TestClient(app).get("/health")
    return {"status_code": res.status_code, "body": res.json()}


def recipe_pydantic_payment_request_schema() -> dict[str, Any]:
    class PaymentReq(BaseModel):
        account_id: str = Field(min_length=4)
        amount: Decimal = Field(gt=Decimal("0"), max_digits=14, decimal_places=2)
        currency: str = Field(pattern=r"^[A-Z]{3}$")

    req = PaymentReq(account_id="ACC-1001", amount=Decimal("120.50"), currency="GBP")
    return {"valid": True, "amount": str(req.amount)}


def recipe_correlation_id_propagation() -> dict[str, Any]:
    headers = {"X-Correlation-ID": "corr-abc-123"}
    return {"correlation_id": headers.get("X-Correlation-ID", "generated")}


def recipe_rfc7807_problem_details() -> dict[str, Any]:
    problem = {
        "type": "https://api.example.com/errors/insufficient-funds",
        "title": "Insufficient Funds",
        "status": 422,
        "detail": "Account ACC-1001 has insufficient available balance.",
    }
    return {"status": problem["status"], "title": problem["title"]}


def recipe_token_bucket_rate_limiter() -> dict[str, Any]:
    tokens = 2
    outcomes = []
    for _ in range(3):
        if tokens > 0:
            tokens -= 1
            outcomes.append("ALLOW")
        else:
            outcomes.append("RATE_LIMITED")
    return {"outcomes": outcomes}


def recipe_cursor_pagination_encoder() -> dict[str, Any]:
    import base64

    cursor = base64.urlsafe_b64encode(b"2026-04-01|TXN-100").decode("ascii")
    decoded = base64.urlsafe_b64decode(cursor.encode("ascii")).decode("ascii")
    return {"cursor": cursor, "decoded": decoded}


def recipe_hmac_webhook_signature() -> dict[str, Any]:
    secret = b"webhook-signing-secret"
    body = b'{"event":"payment.settled","id":"P1"}'
    sig = hmac.new(secret, body, hashlib.sha256).hexdigest()
    verified = hmac.compare_digest(sig, hmac.new(secret, body, hashlib.sha256).hexdigest())
    return {"verified": verified}


def recipe_etag_optimistic_concurrency() -> dict[str, Any]:
    payload = b'{"version":3,"balance":"500.00"}'
    etag = f'"{hashlib.sha256(payload).hexdigest()[:16]}"'
    return {"etag": etag, "matches": etag == etag}


def recipe_api_version_header_negotiation() -> dict[str, Any]:
    supported = {"2026-01", "2026-04"}
    requested = "2026-04"
    return {"accepted": requested in supported, "version": requested}


def recipe_dependency_injection_override() -> dict[str, Any]:
    app = FastAPI()

    def get_rate() -> str:
        return "1.08"

    @app.get("/rate")
    def rate() -> dict[str, str]:
        return {"rate": app.dependency_overrides.get(get_rate, get_rate)()}

    app.dependency_overrides[get_rate] = lambda: "1.10"
    return {"body": TestClient(app).get("/rate").json()}


def recipe_async_bounded_fanout() -> dict[str, Any]:
    async def run() -> list[int]:
        sem = asyncio.Semaphore(2)

        async def fetch(n: int) -> int:
            async with sem:
                await asyncio.sleep(0)
                return n * 10

        return list(await asyncio.gather(*(fetch(i) for i in range(4))))

    return {"results": asyncio.run(run())}


def recipe_circuit_breaker_http_guard() -> dict[str, Any]:
    failures = 3
    state = "OPEN" if failures >= 3 else "CLOSED"
    return {"state": state}


def recipe_request_size_guard() -> dict[str, Any]:
    max_bytes = 1024 * 1024
    incoming = 4096
    return {"allowed": incoming <= max_bytes}


def recipe_bulk_endpoint_partial_results() -> dict[str, Any]:
    items = [{"id": "1", "amt": "10.00"}, {"id": "2", "amt": "-5.00"}]
    ok = [i["id"] for i in items if Decimal(i["amt"]) > 0]
    failed = [i["id"] for i in items if Decimal(i["amt"]) <= 0]
    return {"succeeded": ok, "failed": failed}


def recipe_graceful_shutdown_drain_flag() -> dict[str, Any]:
    draining = True
    status = 503 if draining else 200
    return {"readiness_status": status}


def recipe_idempotency_key_header_check() -> dict[str, Any]:
    key = "idem-9981"
    return {"valid": bool(key and len(key) >= 4)}


def recipe_response_envelope_metadata() -> dict[str, Any]:
    return {"data": {"balance": "100.00"}, "meta": {"ts_utc": datetime.now(UTC).isoformat()}}


def recipe_content_type_strict_check() -> dict[str, Any]:
    ctype = "application/json; charset=utf-8"
    return {"is_json": ctype.split(";")[0].strip().lower() == "application/json"}


def recipe_retry_after_header_calc() -> dict[str, Any]:
    retry_after = max(1, int(time.time() % 5) + 1)
    return {"retry_after_seconds": retry_after}


def recipe_background_job_status_machine() -> dict[str, Any]:
    states = ["QUEUED", "RUNNING", "SUCCEEDED"]
    return {"terminal": states[-1], "steps": len(states)}


def recipe_decimal_json_serializer() -> dict[str, Any]:
    val = Decimal("123.456").quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
    return {"serialized": str(val)}


def recipe_cors_allowlist_origin_check() -> dict[str, Any]:
    allowlist = {"https://portal.example.com", "https://ops.example.com"}
    return {"allowed": "https://portal.example.com" in allowlist, "blocked_evil": "https://evil.example" not in allowlist}
