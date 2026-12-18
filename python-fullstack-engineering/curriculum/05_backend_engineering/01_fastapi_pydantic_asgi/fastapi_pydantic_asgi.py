"""Level 05, Module 01: FastAPI, Pydantic v2, Settings & ASGI."""

from __future__ import annotations

import time
from datetime import UTC, date, datetime
from decimal import ROUND_HALF_EVEN, Decimal
from typing import Any

from fastapi import APIRouter, FastAPI, Request, Response, status
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class PaymentCreateRequest(BaseModel):
    account_id: str = Field(pattern=r"^ACC-\d{6}$")
    business_date: date
    currency: str = Field(pattern=r"^(GBP|EUR|USD)$")
    amount: Decimal = Field(gt=Decimal("0.00"))


class PaymentResponse(BaseModel):
    payment_id: str
    account_id: str
    business_date: date
    currency: str
    amount: Decimal
    processed_at: datetime


class BankingServiceSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="BANK_", extra="ignore")
    service_name: str = "ledger-api"
    environment: str = "dev"
    max_transfer_gbp: Decimal = Decimal("500000.00")
    db_pool_size: int = Field(default=10, ge=1, le=100)


def _build_app() -> FastAPI:
    app = FastAPI(title="Banking Ledger API", version="1.0.0")

    @app.middleware("http")
    async def add_timing_header(request: Request, call_next: Any) -> Response:
        start = time.perf_counter()
        response: Response = await call_next(request)
        elapsed_ms = (time.perf_counter() - start) * 1000
        response.headers["X-Process-Time-Ms"] = f"{elapsed_ms:.2f}"
        return response

    v1 = APIRouter(prefix="/api/v1")

    @v1.post("/payments", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
    def create_payment(payload: PaymentCreateRequest) -> PaymentResponse:
        quantized = payload.amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
        return PaymentResponse(
            payment_id="PAY-00000001",
            account_id=payload.account_id,
            business_date=payload.business_date,
            currency=payload.currency,
            amount=quantized,
            processed_at=datetime.now(UTC),
        )

    app.include_router(v1)
    return app


def example_fastapi_versioned_payment_endpoint() -> dict[str, Any]:
    """Exercise a real FastAPI v1 POST endpoint with valid and invalid payloads."""
    client = TestClient(_build_app())
    ok = client.post(
        "/api/v1/payments",
        json={
            "account_id": "ACC-100001",
            "business_date": "2026-01-15",
            "currency": "GBP",
            "amount": "1250.555",
        },
    )
    bad = client.post(
        "/api/v1/payments",
        json={
            "account_id": "INVALID",
            "business_date": "2026-01-15",
            "currency": "GBP",
            "amount": "-5.00",
        },
    )
    assert ok.status_code == 201
    assert ok.json()["amount"] == "1250.56"  # ROUND_HALF_EVEN
    assert bad.status_code == 422
    return {"created_status": ok.status_code, "invalid_status": bad.status_code}


def example_pydantic_settings_config() -> dict[str, Any]:
    """Validate typed service configuration via Pydantic Settings."""
    settings = BankingServiceSettings(environment="staging", db_pool_size=20)
    assert settings.service_name == "ledger-api"
    assert settings.db_pool_size == 20
    return settings.model_dump()


def example_openapi_schema_contract() -> dict[str, Any]:
    """Inspect the auto-generated OpenAPI 3.1 contract."""
    app = _build_app()
    schema = app.openapi()
    assert "/api/v1/payments" in schema["paths"]
    assert "post" in schema["paths"]["/api/v1/payments"]
    return {"openapi_version": schema["openapi"], "paths": list(schema["paths"].keys())}


def example_asgi_timing_middleware() -> dict[str, str]:
    """Verify ASGI HTTP middleware attaches X-Process-Time-Ms to responses."""
    client = TestClient(_build_app())
    resp = client.get("/openapi.json")
    assert resp.status_code == 200
    assert "x-process-time-ms" in resp.headers
    return {"x_process_time_ms": resp.headers["x-process-time-ms"]}


def example_fastapi_django_flask_comparison() -> dict[str, dict[str, str]]:
    """Compare FastAPI, Django, and Flask for production Python APIs."""
    matrix = {
        "fastapi": {"interface": "ASGI", "validation": "Pydantic v2 native", "ideal_for": "high-throughput async microservices & ML/data APIs"},
        "django": {"interface": "WSGI/ASGI", "validation": "Forms/DRF/Ninja", "ideal_for": "batteries-included admin, ORM, auth monoliths"},
        "flask": {"interface": "WSGI", "validation": "Extensions (Marshmallow/Pydantic)", "ideal_for": "lightweight minimal web services"},
    }
    assert matrix["fastapi"]["interface"] == "ASGI"
    return matrix


def run_all() -> dict[str, Any]:
    return {
        "fastapi_versioned_payment_endpoint": example_fastapi_versioned_payment_endpoint(),
        "pydantic_settings_config": example_pydantic_settings_config(),
        "openapi_schema_contract": example_openapi_schema_contract(),
        "asgi_timing_middleware": example_asgi_timing_middleware(),
        "fastapi_django_flask_comparison": example_fastapi_django_flask_comparison(),
    }


if __name__ == "__main__":
    results = run_all()
    print(f"Executed {len(results)} examples successfully.")
