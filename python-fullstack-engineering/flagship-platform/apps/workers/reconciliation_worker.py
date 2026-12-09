"""Idempotent background worker for scheduled financial reconciliation and DQ checks."""

from __future__ import annotations

import json
from datetime import date
from decimal import Decimal

from banking_platform.config import PlatformSettings
from banking_platform.schemas import (
    DQCheckRequest,
    Principal,
    ReconciliationRequest,
    Role,
)
from banking_platform.services import BankingPlatformService


def run_worker_cycle(
    business_date: date,
    *,
    service: BankingPlatformService | None = None,
) -> dict[str, object]:
    """Execute one idempotent DQ + Reconciliation worker cycle."""
    svc = service or BankingPlatformService(PlatformSettings())
    principal = Principal(
        actor_id="reconciliation-worker@example.com",
        role=Role.DATA_ENGINEER,
        correlation_id=f"CORR-WORKER-{business_date.isoformat()}",
    )
    svc.seed_from_synthetic(principal)

    dq_result = svc.run_dq_check(
        principal,
        DQCheckRequest(dataset_name="transactions", business_date=business_date),
    )
    rec_result = svc.run_reconciliation(
        principal,
        ReconciliationRequest(
            domain="CORE_TRANSACTIONS_VS_LEDGER",
            business_date=business_date,
            source_amounts=[Decimal("180971.52")],
            target_amounts=[Decimal("180971.52")],
        ),
    )
    chain_result = svc.verify_audit_chain(principal)
    return {
        "business_date": business_date.isoformat(),
        "dq_pass_rate_pct": str(dq_result.pass_rate_pct),
        "reconciliation_status": rec_result.status,
        "reconciliation_variance": str(rec_result.variance),
        "audit_chain_valid": chain_result.valid,
    }


if __name__ == "__main__":
    summary = run_worker_cycle(date(2026, 1, 15))
    print(json.dumps(summary, indent=2))
