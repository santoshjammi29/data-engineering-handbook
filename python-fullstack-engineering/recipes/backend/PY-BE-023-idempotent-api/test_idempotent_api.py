"""Tests for PY-BE-023 Idempotent Payment API."""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

import pytest

from .idempotent_api_example import IdempotencyConflictError, IdempotentPaymentService
from .idempotent_api_solution import TtlIdempotencyStore


def test_idempotent_replay_and_conflict() -> None:
    data_path = Path(__file__).parent / "sample_data.json"
    requests = json.loads(data_path.read_text(encoding="utf-8"))
    svc = IdempotentPaymentService()

    r1 = svc.submit_payment(requests[0]["idempotency_key"], requests[0]["payload"])
    r2 = svc.submit_payment(requests[1]["idempotency_key"], requests[1]["payload"])
    assert r1.payment_id == r2.payment_id
    assert r1.replayed is False
    assert r2.replayed is True
    assert r1.amount == Decimal("250.00")

    with pytest.raises(IdempotencyConflictError):
        svc.submit_payment(requests[2]["idempotency_key"], requests[2]["payload"])


def test_ttl_solution() -> None:
    store = TtlIdempotencyStore(ttl_seconds=60)
    assert store.put_if_absent("k1", "hash-a", now_epoch=1000) == "CREATED"
    assert store.put_if_absent("k1", "hash-a", now_epoch=1030) == "REPLAY"
    assert store.put_if_absent("k1", "hash-b", now_epoch=1061) == "CREATED"
