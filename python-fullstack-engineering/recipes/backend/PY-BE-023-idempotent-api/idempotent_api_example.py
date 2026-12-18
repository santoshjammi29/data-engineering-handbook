"""PY-BE-023: Idempotent Payment API with SHA-256 payload digest verification."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import ROUND_HALF_EVEN, Decimal
from typing import Any


class IdempotencyConflictError(ValueError):
    """Raised when an idempotency key is reused with a different payload."""


@dataclass(frozen=True)
class PaymentReceipt:
    payment_id: str
    idempotency_key: str
    amount: Decimal
    currency: str
    created_at: datetime
    replayed: bool = False


class IdempotentPaymentService:
    def __init__(self) -> None:
        self._records: dict[str, tuple[str, PaymentReceipt]] = {}
        self._seq = 0

    @staticmethod
    def _payload_hash(payload: dict[str, Any]) -> str:
        canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
        return hashlib.sha256(canonical).hexdigest()

    def submit_payment(self, idempotency_key: str, payload: dict[str, Any]) -> PaymentReceipt:
        digest = self._payload_hash(payload)
        if idempotency_key in self._records:
            saved_digest, receipt = self._records[idempotency_key]
            if saved_digest != digest:
                raise IdempotencyConflictError(f"Key '{idempotency_key}' reused with different payload")
            return PaymentReceipt(
                payment_id=receipt.payment_id,
                idempotency_key=receipt.idempotency_key,
                amount=receipt.amount,
                currency=receipt.currency,
                created_at=receipt.created_at,
                replayed=True,
            )

        amount = Decimal(str(payload["amount"])).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
        if amount <= Decimal("0.00"):
            raise ValueError("Payment amount must be positive")
        self._seq += 1
        receipt = PaymentReceipt(
            payment_id=f"PAY-{self._seq:05d}",
            idempotency_key=idempotency_key,
            amount=amount,
            currency=str(payload["currency"]).upper(),
            created_at=datetime.now(UTC),
            replayed=False,
        )
        self._records[idempotency_key] = (digest, receipt)
        return receipt
