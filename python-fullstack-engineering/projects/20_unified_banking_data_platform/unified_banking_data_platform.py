"""Project 20: Unified Banking Data Platform integrating all 20 flagship modules."""

from __future__ import annotations

import json
from datetime import date
from decimal import Decimal
from pathlib import Path

from banking_platform.config import PlatformSettings
from banking_platform.schemas import (
    AIAssistantQuery,
    DQCheckRequest,
    Principal,
    ReconciliationRequest,
    Role,
)
from banking_platform.services import BankingPlatformService


def run_demo() -> dict[str, object]:
    track_root = Path(__file__).resolve().parents[2]
    settings = PlatformSettings(
        database_url="sqlite:///:memory:",
        datasets_dir=track_root / "datasets" / "synthetic",
    )
    service = BankingPlatformService(settings=settings)
    admin = Principal(
        actor_id="platform-admin@example.com",
        role=Role.ADMIN,
        correlation_id="CORR-PROJECT-20",
    )
    service.seed_from_synthetic(admin)
    overview = service.get_overview(admin)
    dq = service.run_dq_check(admin, DQCheckRequest(business_date=date(2026, 1, 15)))
    rec = service.run_reconciliation(
        admin,
        ReconciliationRequest(
            business_date=date(2026, 1, 15),
            source_amounts=[Decimal("500.00"), Decimal("250.50")],
            target_amounts=[Decimal("750.50")],
        ),
    )
    ai = service.query_governed_ai(
        admin,
        AIAssistantQuery(prompt="Summarize our maker-checker and audit controls."),
    )
    return {
        "project": "20_unified_banking_data_platform",
        "module_count": overview.module_count,
        "customers_loaded": overview.customers_count,
        "dq_pass_rate_pct": str(dq.pass_rate_pct),
        "reconciliation_status": rec.status,
        "ai_allowed": ai.allowed,
        "audit_chain_valid": overview.audit_chain_valid,
    }


if __name__ == "__main__":
    print(json.dumps(run_demo(), indent=2))
