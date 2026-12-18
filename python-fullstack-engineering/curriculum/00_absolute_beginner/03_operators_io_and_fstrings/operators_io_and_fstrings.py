"""Level 00, Module 03: Operators, I/O & f-Strings.

Demonstrates arithmetic/floor/modulo batching, chained comparisons, short-circuit
boolean logic, membership allowlists, f-string statement formatting, and testable
in-memory stream I/O using synthetic banking data.
"""

from __future__ import annotations

import io
from datetime import UTC, datetime
from decimal import ROUND_HALF_EVEN, Decimal


def example_arithmetic_and_batch_chunking() -> dict[str, object]:
    """Compute exact wire fees and partition a settlement file into batches."""
    gross_amount = Decimal("4250.00")
    fee_bps = Decimal("25")  # 25 basis points = 0.25%
    fee = (gross_amount * fee_bps / Decimal("10000")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_EVEN
    )
    net_amount = gross_amount - fee

    total_records = 1037
    batch_size = 250
    full_batches = total_records // batch_size
    remainder_records = total_records % batch_size

    assert fee == Decimal("10.62")
    assert net_amount == Decimal("4239.38")
    assert full_batches == 4 and remainder_records == 37
    return {
        "fee": str(fee),
        "net_amount": str(net_amount),
        "full_batches": full_batches,
        "remainder_records": remainder_records,
    }


def example_chained_comparisons() -> dict[str, bool]:
    """Use Python's chained comparisons to validate transaction limits and risk."""
    amount = Decimal("1500.00")
    daily_limit = Decimal("5000.00")
    risk_score = 42

    within_limit = Decimal("0.00") < amount <= daily_limit
    medium_risk = 30 <= risk_score < 70
    assert within_limit is True
    assert medium_risk is True
    return {"within_limit": within_limit, "medium_risk": medium_risk}


def example_short_circuit_logic() -> dict[str, object]:
    """Show how 'and' / 'or' short-circuiting prevents unnecessary rule evaluations."""
    calls: list[str] = []

    def check_sanctions(customer_id: str) -> bool:
        calls.append(f"sanctions:{customer_id}")
        return True

    account_active = False
    # Because account_active is False, check_sanctions is never invoked.
    approved = account_active and check_sanctions("CUST-SYN-2001")
    assert approved is False
    assert calls == []
    return {"approved": approved, "expensive_checks_called": len(calls)}


def example_membership_and_identity() -> dict[str, bool]:
    """Validate ISO currency codes with O(1) frozenset membership checks."""
    supported_currencies = frozenset({"GBP", "EUR", "USD", "JPY"})
    currency = "GBP"
    override_approver: str | None = None

    is_supported = currency in supported_currencies
    is_restricted = "BTC" not in supported_currencies
    needs_approver = override_approver is None

    assert is_supported and is_restricted and needs_approver
    return {
        "is_supported": is_supported,
        "is_restricted": is_restricted,
        "needs_approver": needs_approver,
    }


def example_fstring_statement_formatting() -> str:
    """Format an audit-ready ledger line with alignment, commas, and UTC date."""
    seq = 42
    account_id = "ACC-SYN-0042"
    amount = Decimal("12345.60")
    posted_at = datetime(2026, 3, 15, 14, 30, 0, tzinfo=UTC)

    line = f"TXN-{seq:06d} | {account_id:<14} | GBP {amount:>12,.2f} | {posted_at.isoformat()}"
    expected = "TXN-000042 | ACC-SYN-0042   | GBP    12,345.60 | 2026-03-15T14:30:00+00:00"
    assert line == expected
    return line


def example_stream_io_parsing() -> dict[str, object]:
    """Parse newline-delimited payment instructions from an in-memory I/O buffer."""
    buffer = io.StringIO("TXN-1,GBP,120.50\nTXN-2,GBP,79.50\n")
    total = Decimal("0.00")
    count = 0
    for raw_line in buffer:
        _txn_id, _ccy, amt_str = raw_line.strip().split(",")
        total += Decimal(amt_str)
        count += 1

    assert count == 2
    assert total == Decimal("200.00")
    return {"parsed_rows": count, "control_total": str(total)}


def main() -> None:
    """Execute all module examples and print deterministic summaries."""
    examples = [
        example_arithmetic_and_batch_chunking,
        example_chained_comparisons,
        example_short_circuit_logic,
        example_membership_and_identity,
        example_fstring_statement_formatting,
        example_stream_io_parsing,
    ]
    for fn in examples:
        print(f"[{fn.__name__}] -> {fn()}")


if __name__ == "__main__":
    main()
