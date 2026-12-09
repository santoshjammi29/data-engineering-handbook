"""Project 01: Banking Transaction Calculator with Decimal & ROUND_HALF_EVEN precision."""

from __future__ import annotations

import json
from dataclasses import dataclass
from decimal import ROUND_HALF_EVEN, Decimal

MONEY_QUANT = Decimal("0.01")


def quantize_money(value: Decimal) -> Decimal:
    return value.quantize(MONEY_QUANT, rounding=ROUND_HALF_EVEN)


@dataclass(frozen=True)
class FeeBreakdown:
    gross_amount: Decimal
    fee_amount: Decimal
    net_amount: Decimal
    currency: str


def calculate_net_settlement(
    amount: Decimal,
    fee_rate_bps: int,
    currency: str = "GBP",
) -> FeeBreakdown:
    """Calculate fee and net settlement using exact Decimal arithmetic (basis points)."""
    if amount <= Decimal("0"):
        raise ValueError("Transaction amount must be strictly positive.")
    if fee_rate_bps < 0 or fee_rate_bps > 10_000:
        raise ValueError("Fee rate in basis points must be between 0 and 10000.")

    gross = quantize_money(amount)
    fee = quantize_money(gross * Decimal(fee_rate_bps) / Decimal("10000"))
    net = quantize_money(gross - fee)
    return FeeBreakdown(gross_amount=gross, fee_amount=fee, net_amount=net, currency=currency)


def convert_fx(amount: Decimal, fx_rate: Decimal) -> Decimal:
    """Convert monetary amount using exact Decimal FX rate and banker's rounding."""
    if fx_rate <= Decimal("0"):
        raise ValueError("FX rate must be strictly positive.")
    return quantize_money(amount * fx_rate)


def run_demo() -> dict[str, str]:
    breakdown = calculate_net_settlement(Decimal("1250.55"), fee_rate_bps=25, currency="GBP")
    usd_equiv = convert_fx(breakdown.net_amount, Decimal("1.2750"))
    return {
        "project": "01_transaction_calculator",
        "gross_gbp": str(breakdown.gross_amount),
        "fee_gbp": str(breakdown.fee_amount),
        "net_gbp": str(breakdown.net_amount),
        "net_usd": str(usd_equiv),
    }


if __name__ == "__main__":
    print(json.dumps(run_demo(), indent=2))
