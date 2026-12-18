"""Level 00, Module 02: Variables, Built-in Types & Financial Precision.

Demonstrates Python's object model, primitive types, None identity checks,
binary float precision errors, and exact Decimal ROUND_HALF_EVEN ledger math.
"""

from __future__ import annotations

from decimal import ROUND_HALF_EVEN, Decimal


def example_variable_binding_and_types() -> dict[str, str]:
    """Bind synthetic banking fields and inspect their runtime type names."""
    customer_id = "CUST-SYN-1001"
    kyc_tier = 2
    risk_score = 0.18
    is_active = True
    closed_reason = None

    types_map = {
        "customer_id": type(customer_id).__name__,
        "kyc_tier": type(kyc_tier).__name__,
        "risk_score": type(risk_score).__name__,
        "is_active": type(is_active).__name__,
        "closed_reason": type(closed_reason).__name__,
    }
    assert isinstance(is_active, bool) and isinstance(is_active, int)
    assert closed_reason is None
    return types_map


def example_float_drift_vs_decimal() -> dict[str, object]:
    """Contrast IEEE-754 binary float drift against exact Decimal arithmetic."""
    float_sum = 0.1 + 0.2
    decimal_sum = Decimal("0.1") + Decimal("0.2")

    # Never construct Decimal from a float literal like Decimal(0.1)
    assert float_sum != 0.3
    assert decimal_sum == Decimal("0.3")
    return {
        "float_sum": repr(float_sum),
        "float_equals_0_3": float_sum == 0.3,
        "decimal_sum": str(decimal_sum),
        "decimal_equals_0_3": decimal_sum == Decimal("0.3"),
    }


def example_bankers_rounding_round_half_even() -> dict[str, str]:
    """Apply ROUND_HALF_EVEN (banker's rounding) to half-cent boundary values."""
    quant = Decimal("0.01")
    # .005 rounds to nearest even digit: 2.345 -> 2.34, 2.355 -> 2.36
    samples = {
        "2.345": str(Decimal("2.345").quantize(quant, rounding=ROUND_HALF_EVEN)),
        "2.355": str(Decimal("2.355").quantize(quant, rounding=ROUND_HALF_EVEN)),
        "2.365": str(Decimal("2.365").quantize(quant, rounding=ROUND_HALF_EVEN)),
        "2.375": str(Decimal("2.375").quantize(quant, rounding=ROUND_HALF_EVEN)),
    }
    assert samples == {
        "2.345": "2.34",
        "2.355": "2.36",
        "2.365": "2.36",
        "2.375": "2.38",
    }
    return samples


def example_integer_minor_units() -> dict[str, object]:
    """Represent currency in integer minor units (pence/cents) for exact totals."""
    deposit_cents = 125_050  # 1,250.50
    withdrawal_cents = 40_025  # 400.25
    balance_cents = deposit_cents - withdrawal_cents
    balance_decimal = (Decimal(balance_cents) / Decimal(100)).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_EVEN
    )
    assert balance_cents == 85_025
    assert balance_decimal == Decimal("850.25")
    return {
        "balance_cents": balance_cents,
        "balance_major": str(balance_decimal),
    }


def example_string_normalization_immutability() -> dict[str, str]:
    """Normalize synthetic IBAN/currency strings while proving str immutability."""
    raw_currency = "  gbp \n"
    normalized_currency = raw_currency.strip().upper()
    raw_account = "acc-syn-0042"
    normalized_account = raw_account.upper()

    assert raw_currency == "  gbp \n"  # Original string is unchanged
    assert normalized_currency == "GBP"
    assert normalized_account == "ACC-SYN-0042"
    return {
        "normalized_currency": normalized_currency,
        "normalized_account": normalized_account,
    }


def example_none_sentinel_handling() -> dict[str, object]:
    """Use None explicitly to distinguish missing credit limits from zero limits."""
    zero_limit: Decimal | None = Decimal("0.00")
    unset_limit: Decimal | None = None

    def resolve_limit(limit: Decimal | None) -> str:
        if limit is None:
            return "UNCONFIGURED"
        return str(limit)

    result = {
        "zero_limit": resolve_limit(zero_limit),
        "unset_limit": resolve_limit(unset_limit),
        "zero_is_falsy_but_not_none": bool(zero_limit) is False and zero_limit is not None,
    }
    assert result["zero_limit"] == "0.00"
    assert result["unset_limit"] == "UNCONFIGURED"
    assert result["zero_is_falsy_but_not_none"] is True
    return result


def main() -> None:
    """Execute all module examples and print deterministic summaries."""
    examples = [
        example_variable_binding_and_types,
        example_float_drift_vs_decimal,
        example_bankers_rounding_round_half_even,
        example_integer_minor_units,
        example_string_normalization_immutability,
        example_none_sentinel_handling,
    ]
    for fn in examples:
        print(f"[{fn.__name__}] -> {fn()}")


if __name__ == "__main__":
    main()
