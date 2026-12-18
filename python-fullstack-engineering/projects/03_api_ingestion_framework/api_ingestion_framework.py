"""Project 03: Resilient API Ingestion Framework with Retry, Backoff & Schema Validation."""

from __future__ import annotations

import json
from collections.abc import Callable
from datetime import UTC, datetime
from decimal import ROUND_HALF_EVEN, Decimal
from typing import Any

from pydantic import BaseModel, Field


class FXRatePayload(BaseModel):
    base_currency: str = Field(pattern=r"^[A-Z]{3}$")
    quote_currency: str = Field(pattern=r"^[A-Z]{3}$")
    rate: Decimal = Field(gt=Decimal("0"))
    fetched_at: datetime


class TransientAPIError(RuntimeError):
    """Simulated transient upstream 503 error."""


def fetch_with_retry(
    fetcher: Callable[[int], dict[str, Any]],
    *,
    max_attempts: int = 3,
) -> tuple[FXRatePayload, int]:
    """Invoke an API fetcher with deterministic retry handling and Pydantic validation."""
    last_error: Exception | None = None
    for attempt in range(1, max_attempts + 1):
        try:
            raw = fetcher(attempt)
            payload = FXRatePayload(
                base_currency=str(raw["base_currency"]),
                quote_currency=str(raw["quote_currency"]),
                rate=Decimal(str(raw["rate"])).quantize(
                    Decimal("0.0001"), rounding=ROUND_HALF_EVEN
                ),
                fetched_at=datetime.now(UTC),
            )
            return payload, attempt
        except TransientAPIError as exc:
            last_error = exc
    raise RuntimeError(f"API ingestion failed after {max_attempts} attempts: {last_error}")


def run_demo() -> dict[str, object]:
    def mock_fx_endpoint(attempt: int) -> dict[str, Any]:
        if attempt == 1:
            raise TransientAPIError("503 Service Unavailable (simulated)")
        return {"base_currency": "GBP", "quote_currency": "USD", "rate": "1.2750"}

    record, attempts = fetch_with_retry(mock_fx_endpoint, max_attempts=3)
    return {
        "project": "03_api_ingestion_framework",
        "attempts": attempts,
        "pair": f"{record.base_currency}/{record.quote_currency}",
        "rate": str(record.rate),
    }


if __name__ == "__main__":
    print(json.dumps(run_demo(), indent=2))
