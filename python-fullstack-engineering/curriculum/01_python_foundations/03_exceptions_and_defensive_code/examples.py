"""Level 01, Module 03: Exceptions & Defensive Code.

Demonstrates try/except/else/finally, exception chaining, boundary validation,
EAFP vs LBYL, dead-letter quarantine routing, and Python 3.11+ ExceptionGroup.
"""

from __future__ import annotations

from decimal import Decimal, InvalidOperation


def example_try_except_else_finally() -> dict[str, object]:
    """Trace exact execution order across try, except, else, and finally blocks."""

    def parse_and_post(raw_amount: str) -> dict[str, object]:
        events: list[str] = []
        amount: Decimal | None = None
        try:
            amount = Decimal(raw_amount)
        except InvalidOperation:
            events.append("except_invalid_decimal")
        else:
            events.append("else_posted_to_ledger")
        finally:
            events.append("finally_released_lock")
        return {"amount": str(amount) if amount is not None else None, "events": events}

    ok = parse_and_post("125.50")
    bad = parse_and_post("BAD_AMT")
    assert ok["events"] == ["else_posted_to_ledger", "finally_released_lock"]
    assert bad["events"] == ["except_invalid_decimal", "finally_released_lock"]
    return {"ok": ok, "bad": bad}


def example_exception_chaining() -> dict[str, str]:
    """Preserve root-cause tracebacks using `raise ... from err`."""

    def load_settlement_amount(raw: str) -> Decimal:
        try:
            return Decimal(raw)
        except InvalidOperation as err:
            raise ValueError(f"Invalid settlement amount: {raw!r}") from err

    try:
        load_settlement_amount("12.3.4")
    except ValueError as outer:
        assert isinstance(outer.__cause__, InvalidOperation)
        return {
            "outer_type": type(outer).__name__,
            "cause_type": type(outer.__cause__).__name__,
        }
    raise AssertionError("Expected ValueError")


def example_boundary_validation_guard() -> dict[str, object]:
    """Enforce strict boundary invariants on synthetic payment instructions."""
    allowed_ccy = frozenset({"GBP", "EUR", "USD"})

    def validate_transfer(account_id: str, currency: str, amount: Decimal) -> None:
        if not account_id.startswith("ACC-SYN-"):
            raise ValueError("Account ID must use synthetic prefix ACC-SYN-")
        if currency not in allowed_ccy:
            raise ValueError(f"Unsupported currency: {currency}")
        if amount <= Decimal("0.00"):
            raise ValueError("Transfer amount must be strictly positive")

    validate_transfer("ACC-SYN-01", "GBP", Decimal("50.00"))
    rejected_reasons: list[str] = []
    for bad_args in [
        ("BAD-01", "GBP", Decimal("50.00")),
        ("ACC-SYN-01", "XXX", Decimal("50.00")),
        ("ACC-SYN-01", "GBP", Decimal("-1.00")),
    ]:
        try:
            validate_transfer(*bad_args)
        except ValueError as exc:
            rejected_reasons.append(str(exc))

    assert len(rejected_reasons) == 3
    return {"valid_passed": True, "rejected_count": len(rejected_reasons)}


def example_eafp_vs_lbyl_lookup() -> dict[str, str]:
    """Compare EAFP (try/except KeyError) with LBYL (in check) for FX rate tables."""
    fx_rates = {"GBP/EUR": Decimal("1.17"), "GBP/USD": Decimal("1.27")}

    def get_rate_eafp(pair: str) -> Decimal:
        try:
            return fx_rates[pair]
        except KeyError as err:
            raise LookupError(f"Missing FX rate for {pair}") from err

    def get_rate_lbyl(pair: str) -> Decimal | None:
        if pair in fx_rates:
            return fx_rates[pair]
        return None

    assert get_rate_eafp("GBP/EUR") == Decimal("1.17")
    assert get_rate_lbyl("GBP/JPY") is None
    return {"eafp_rate": str(get_rate_eafp("GBP/EUR")), "lbyl_missing": str(get_rate_lbyl("GBP/JPY"))}


def example_dead_letter_quarantine() -> dict[str, object]:
    """Split a mixed batch into valid postings and quarantined error records."""
    raw_batch = [
        {"id": "TXN-1", "amount": "120.00"},
        {"id": "TXN-2", "amount": "INVALID"},
        {"id": "TXN-3", "amount": "-5.00"},
        {"id": "TXN-4", "amount": "80.00"},
    ]
    valid: list[tuple[str, Decimal]] = []
    dlq: list[dict[str, str]] = []

    for row in raw_batch:
        try:
            amt = Decimal(row["amount"])
            if amt <= Decimal("0.00"):
                raise ValueError("Non-positive amount")
        except (InvalidOperation, ValueError) as exc:
            dlq.append({"id": row["id"], "error": str(exc)})
        else:
            valid.append((row["id"], amt))

    assert len(valid) == 2 and len(dlq) == 2
    assert sum((amt for _, amt in valid), start=Decimal("0.00")) == Decimal("200.00")
    return {"valid_count": len(valid), "dlq_count": len(dlq), "dlq_ids": [d["id"] for d in dlq]}


def example_exception_group_multi_error() -> dict[str, object]:
    """Collect multiple field validation errors in a Python 3.11+ ExceptionGroup."""

    def validate_payload(payload: dict[str, str]) -> None:
        errors: list[ValueError] = []
        if not payload.get("account_id"):
            errors.append(ValueError("missing account_id"))
        if not payload.get("currency"):
            errors.append(ValueError("missing currency"))
        if errors:
            raise ExceptionGroup("Payload validation failed", errors)

    caught_messages: list[str] = []
    try:
        validate_payload({})
    except* ValueError as eg:
        caught_messages = [str(e) for e in eg.exceptions]

    assert caught_messages == ["missing account_id", "missing currency"]
    return {"error_count": len(caught_messages), "messages": caught_messages}


def main() -> None:
    """Execute all module examples and print deterministic summaries."""
    examples = [
        example_try_except_else_finally,
        example_exception_chaining,
        example_boundary_validation_guard,
        example_eafp_vs_lbyl_lookup,
        example_dead_letter_quarantine,
        example_exception_group_multi_error,
    ]
    for fn in examples:
        print(f"[{fn.__name__}] -> {fn()}")


if __name__ == "__main__":
    main()
