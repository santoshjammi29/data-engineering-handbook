"""Live PostgreSQL integration tests executed in CI against compose.yml PostgreSQL 16.

Skipped cleanly when BDEIP_POSTGRES_TEST_URL is not configured (e.g. local runs without Docker).
"""

from __future__ import annotations

import os
from datetime import UTC, date, datetime
from decimal import Decimal
from uuid import uuid4

import pytest
from sqlalchemy import text

from banking_platform.config import PlatformSettings
from banking_platform.schemas import (
    Principal,
    Role,
    TransactionIngestRequest,
)
from banking_platform.services import BankingPlatformService

POSTGRES_URL = os.getenv("BDEIP_POSTGRES_TEST_URL", "")


@pytest.mark.postgres
@pytest.mark.integration
@pytest.mark.skipif(not POSTGRES_URL, reason="BDEIP_POSTGRES_TEST_URL not set")
def test_postgres_acid_idempotency_and_row_locking() -> None:
    """Verify SQLAlchemy ORM, Decimal precision, idempotency, and FOR UPDATE on PostgreSQL."""
    settings = PlatformSettings(database_url=POSTGRES_URL)
    svc = BankingPlatformService(settings)
    svc.seed_from_synthetic()

    admin = Principal(
        actor_id="pg-ci@example.com",
        role=Role.ADMIN,
        correlation_id=f"CORR-PG-{uuid4().hex[:8]}",
    )

    # 1. Verify PostgreSQL engine dialect & connection
    with svc.session_factory() as session:
        version_row = session.execute(text("SELECT version()")).scalar_one()
        assert "PostgreSQL" in str(version_row)

        # Verify row-level pessimistic lock works in PostgreSQL
        locked = session.execute(
            text("SELECT account_id FROM accounts ORDER BY account_id LIMIT 1 FOR UPDATE")
        ).scalar_one()
        assert str(locked).startswith("ACC-")

    # 2. Verify durable idempotency & Decimal(18,2) persistence on PostgreSQL
    idem_key = f"PG-IDEM-{uuid4().hex}"
    req = TransactionIngestRequest(
        idempotency_key=idem_key,
        account_id="ACC-0000001",
        merchant_id="MER-00001",
        tx_type="CREDIT",
        amount=Decimal("250.75"),
        currency="GBP",
        business_date=date(2026, 1, 15),
        event_timestamp=datetime(2026, 1, 15, 11, 0, tzinfo=UTC),
    )
    first = svc.ingest_transaction(admin, req)
    replay = svc.ingest_transaction(admin, req)
    assert first.deduplicated is False
    assert replay.deduplicated is True
    assert first.transaction_id == replay.transaction_id
    assert first.amount == Decimal("250.75")
    assert svc.verify_audit_chain(admin).valid is True
