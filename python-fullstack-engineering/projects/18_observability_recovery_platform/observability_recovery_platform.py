"""Project 18: Observability & Recovery Platform (SLI/SLO Error Budget & Correlation Tracking)."""

from __future__ import annotations

import json
from dataclasses import dataclass
from decimal import ROUND_HALF_EVEN, Decimal


@dataclass(frozen=True)
class ErrorBudgetReport:
    service: str
    slo_target_pct: Decimal
    observed_pct: Decimal
    budget_remaining_pct: Decimal
    alert_severity: str


def evaluate_slo_budget(
    service: str,
    *,
    total_requests: int,
    failed_requests: int,
    slo_target_pct: Decimal = Decimal("99.90"),
) -> ErrorBudgetReport:
    """Compute observed availability SLI and remaining error budget."""
    if total_requests <= 0:
        raise ValueError("total_requests must be positive.")
    good = max(0, total_requests - failed_requests)
    observed = (Decimal(good * 100) / Decimal(total_requests)).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_EVEN
    )
    allowed_error_pct = Decimal("100.00") - slo_target_pct
    actual_error_pct = Decimal("100.00") - observed
    remaining = (allowed_error_pct - actual_error_pct).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_EVEN
    )
    severity = "OK" if remaining > Decimal("0.00") else "SEV-1_BUDGET_EXHAUSTED"
    return ErrorBudgetReport(
        service=service,
        slo_target_pct=slo_target_pct,
        observed_pct=observed,
        budget_remaining_pct=remaining,
        alert_severity=severity,
    )


def run_demo() -> dict[str, object]:
    report = evaluate_slo_budget(
        "payments-ingestion-api",
        total_requests=100_000,
        failed_requests=45,
        slo_target_pct=Decimal("99.90"),
    )
    return {
        "project": "18_observability_recovery_platform",
        "service": report.service,
        "observed_pct": str(report.observed_pct),
        "budget_remaining_pct": str(report.budget_remaining_pct),
        "alert_severity": report.alert_severity,
    }


if __name__ == "__main__":
    print(json.dumps(run_demo(), indent=2))
