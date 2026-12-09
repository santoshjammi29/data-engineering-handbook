"""Project 12: Data Quality Control Centre with Severity-Graded Rules & Quarantine."""

from __future__ import annotations

import json
from decimal import Decimal
from typing import Any


def evaluate_dq_rules(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Evaluate banking DQ rules and segregate valid vs quarantined records."""
    valid: list[dict[str, Any]] = []
    quarantined: list[dict[str, Any]] = []

    for rec in records:
        reasons: list[str] = []
        amount = Decimal(str(rec.get("amount", "0")))
        if amount <= Decimal("0"):
            reasons.append("DQ-001:non_positive_amount")
        if rec.get("currency") not in {"GBP", "EUR", "USD"}:
            reasons.append("DQ-002:invalid_currency")
        if not rec.get("idempotency_key"):
            reasons.append("DQ-003:missing_idempotency_key")

        if reasons:
            quarantined.append({**rec, "dq_reasons": reasons})
        else:
            valid.append(rec)

    total = len(records)
    pass_rate = round((len(valid) / total) * 100.0, 2) if total else 100.0
    return {
        "total": total,
        "valid_count": len(valid),
        "quarantined_count": len(quarantined),
        "pass_rate_pct": pass_rate,
    }


def run_demo() -> dict[str, object]:
    sample = [
        {"idempotency_key": "K1", "amount": "150.00", "currency": "GBP"},
        {"idempotency_key": "K2", "amount": "-20.00", "currency": "GBP"},
        {"idempotency_key": "", "amount": "50.00", "currency": "ZZZ"},
    ]
    report = evaluate_dq_rules(sample)
    return {"project": "12_data_quality_control_centre", **report}


if __name__ == "__main__":
    print(json.dumps(run_demo(), indent=2))
