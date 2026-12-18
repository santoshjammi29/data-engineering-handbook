"""Level 00, Module 04: Control Flow & Loops.

Demonstrates if/elif/else routing, for-loop ledger aggregation, continue/break,
for...else verification, bounded while loops for amortization, and pass/match.
"""

from __future__ import annotations

from decimal import ROUND_HALF_EVEN, Decimal


def example_tiered_approval_routing() -> dict[str, str]:
    """Route synthetic wire amounts to approval tiers using if/elif/else."""

    def route_wire(amount: Decimal) -> str:
        if amount <= Decimal("0.00"):
            return "REJECT_NON_POSITIVE"
        elif amount <= Decimal("1000.00"):
            return "AUTO_APPROVE"
        elif amount <= Decimal("25000.00"):
            return "DUAL_CONTROL_MAKER_CHECKER"
        else:
            return "EXECUTIVE_TREASURY_REVIEW"

    results = {
        "zero": route_wire(Decimal("0.00")),
        "small": route_wire(Decimal("450.00")),
        "medium": route_wire(Decimal("12500.00")),
        "large": route_wire(Decimal("100000.00")),
    }
    assert results == {
        "zero": "REJECT_NON_POSITIVE",
        "small": "AUTO_APPROVE",
        "medium": "DUAL_CONTROL_MAKER_CHECKER",
        "large": "EXECUTIVE_TREASURY_REVIEW",
    }
    return results


def example_for_loop_ledger_reconciliation() -> dict[str, str]:
    """Aggregate credits and debits across a synthetic account ledger."""
    entries = [
        ("CREDIT", Decimal("2500.00")),
        ("DEBIT", Decimal("320.45")),
        ("DEBIT", Decimal("89.55")),
        ("CREDIT", Decimal("150.00")),
    ]
    credits = Decimal("0.00")
    debits = Decimal("0.00")
    for side, amount in entries:
        if side == "CREDIT":
            credits += amount
        else:
            debits += amount

    net = credits - debits
    assert net == Decimal("2240.00")
    return {"credits": str(credits), "debits": str(debits), "net": str(net)}


def example_continue_skip_voided() -> dict[str, object]:
    """Use continue to skip VOIDED transactions while keeping logic flat."""
    batch = [
        {"id": "TXN-1", "status": "POSTED", "amount": Decimal("100.00")},
        {"id": "TXN-2", "status": "VOIDED", "amount": Decimal("999.00")},
        {"id": "TXN-3", "status": "POSTED", "amount": Decimal("250.50")},
    ]
    posted_ids: list[str] = []
    total = Decimal("0.00")
    for row in batch:
        if row["status"] != "POSTED":
            continue
        posted_ids.append(str(row["id"]))
        total += Decimal(str(row["amount"]))

    assert posted_ids == ["TXN-1", "TXN-3"]
    assert total == Decimal("350.50")
    return {"posted_ids": posted_ids, "posted_total": str(total)}


def example_break_and_for_else_circuit_breaker() -> dict[str, object]:
    """Halt scanning immediately if a single transaction breaches the AML cap."""
    aml_cap = Decimal("50000.00")

    def scan_batch(amounts: list[Decimal]) -> tuple[bool, int]:
        scanned = 0
        for amt in amounts:
            scanned += 1
            if amt > aml_cap:
                breached = True
                break
        else:
            breached = False
        return breached, scanned

    clean_breached, clean_count = scan_batch([Decimal("120.00"), Decimal("4500.00")])
    halt_breached, halt_count = scan_batch(
        [Decimal("120.00"), Decimal("75000.00"), Decimal("50.00")]
    )
    assert clean_breached is False and clean_count == 2
    assert halt_breached is True and halt_count == 2
    return {
        "clean_batch": {"breached": clean_breached, "scanned": clean_count},
        "halted_batch": {"breached": halt_breached, "scanned": halt_count},
    }


def example_bounded_while_loan_payoff() -> dict[str, object]:
    """Simulate monthly loan payoff with a bounded while loop."""
    principal = Decimal("1000.00")
    monthly_payment = Decimal("350.00")
    monthly_rate = Decimal("0.01")
    months = 0
    max_months = 120  # Safety guard against non-terminating loops

    while principal > Decimal("0.00") and months < max_months:
        interest = (principal * monthly_rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
        principal = max(Decimal("0.00"), principal + interest - monthly_payment)
        months += 1

    assert principal == Decimal("0.00")
    assert months == 3
    return {"months_to_payoff": months, "remaining_principal": str(principal)}


def example_pass_and_match_case_events() -> dict[str, str]:
    """Dispatch synthetic payment events with structural match/case and pass."""

    def handle_event(event: dict[str, str]) -> str:
        match event:
            case {"type": "SETTLED", "rail": rail}:
                return f"POST_LEDGER:{rail}"
            case {"type": "HEARTBEAT"}:
                pass  # Explicit intentional no-op
                return "IGNORED_HEARTBEAT"
            case _:
                return "DEAD_LETTER_QUEUE"

    outcomes = {
        "settled": handle_event({"type": "SETTLED", "rail": "FPS"}),
        "heartbeat": handle_event({"type": "HEARTBEAT"}),
        "unknown": handle_event({"type": "CORRUPT"}),
    }
    assert outcomes == {
        "settled": "POST_LEDGER:FPS",
        "heartbeat": "IGNORED_HEARTBEAT",
        "unknown": "DEAD_LETTER_QUEUE",
    }
    return outcomes


def main() -> None:
    """Execute all module examples and print deterministic summaries."""
    examples = [
        example_tiered_approval_routing,
        example_for_loop_ledger_reconciliation,
        example_continue_skip_voided,
        example_break_and_for_else_circuit_breaker,
        example_bounded_while_loan_payoff,
        example_pass_and_match_case_events,
    ]
    for fn in examples:
        print(f"[{fn.__name__}] -> {fn()}")


if __name__ == "__main__":
    main()
