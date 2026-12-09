"""Level 01, Module 02: Functions, Scope & Functional Tools.

Demonstrates keyword-only arguments, safe default arguments, *args/**kwargs,
LEGB closures, lambda/map/filter, zip(strict=True)/enumerate, and custom sorting.
"""

from __future__ import annotations

from collections.abc import Callable
from decimal import ROUND_HALF_EVEN, Decimal


def example_keyword_only_and_safe_defaults() -> dict[str, object]:
    """Use keyword-only args and None-initialized defaults to avoid shared mutable state."""

    def append_audit_tag(
        txn_id: str,
        *,
        tag: str,
        existing_tags: list[str] | None = None,
    ) -> list[str]:
        tags = list(existing_tags) if existing_tags is not None else []
        tags.append(f"{txn_id}:{tag}")
        return tags

    first = append_audit_tag("TXN-1", tag="VERIFIED")
    second = append_audit_tag("TXN-2", tag="SETTLED")
    assert first == ["TXN-1:VERIFIED"]
    assert second == ["TXN-2:SETTLED"]  # No shared mutable default leakage
    return {"first": first, "second": second}


def example_args_and_kwargs_audit_builder() -> dict[str, object]:
    """Sum arbitrary Decimal amounts via *args and attach metadata via **kwargs."""

    def build_batch_summary(*amounts: Decimal, **metadata: str) -> dict[str, object]:
        total = sum(amounts, start=Decimal("0.00"))
        return {"count": len(amounts), "total": str(total), "metadata": metadata}

    summary = build_batch_summary(
        Decimal("100.00"),
        Decimal("250.50"),
        Decimal("49.50"),
        rail="FPS",
        region="UK",
    )
    assert summary["count"] == 3
    assert summary["total"] == "400.00"
    assert summary["metadata"] == {"rail": "FPS", "region": "UK"}
    return summary


def example_legb_scope_and_closure() -> dict[str, str]:
    """Capture an FX spread inside a closure without relying on mutable globals."""

    def make_fee_calculator(bps: Decimal) -> Callable[[Decimal], Decimal]:
        divisor = Decimal("10000")

        def calculate(amount: Decimal) -> Decimal:
            return (amount * bps / divisor).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)

        return calculate

    wire_fee = make_fee_calculator(Decimal("15"))  # 15 bps
    card_fee = make_fee_calculator(Decimal("120"))  # 120 bps

    w = wire_fee(Decimal("2000.00"))
    c = card_fee(Decimal("2000.00"))
    assert w == Decimal("3.00")
    assert c == Decimal("24.00")
    return {"wire_fee": str(w), "card_fee": str(c)}


def example_lambda_map_and_filter() -> dict[str, list[str]]:
    """Apply map and filter to normalize and select positive synthetic amounts."""
    raw_amounts = ["100.00", "-25.00", "0.00", "350.75"]
    parsed = list(map(Decimal, raw_amounts))
    positives = list(filter(lambda amt: amt > Decimal("0.00"), parsed))
    formatted = [str(amt) for amt in positives]
    assert formatted == ["100.00", "350.75"]
    return {"positive_amounts": formatted}


def example_enumerate_and_strict_zip() -> list[dict[str, object]]:
    """Pair parallel columns using zip(strict=True) and 1-based line numbers."""
    account_ids = ["ACC-SYN-01", "ACC-SYN-02", "ACC-SYN-03"]
    balances = [Decimal("500.00"), Decimal("1250.00"), Decimal("80.25")]

    rows: list[dict[str, object]] = []
    for line_no, (acc, bal) in enumerate(zip(account_ids, balances, strict=True), start=1):
        rows.append({"line": line_no, "account": acc, "balance": str(bal)})

    assert len(rows) == 3
    assert rows[1] == {"line": 2, "account": "ACC-SYN-02", "balance": "1250.00"}
    return rows


def example_custom_multi_key_sorting() -> list[dict[str, str]]:
    """Sort postings by currency ascending, then amount descending, then id ascending."""
    postings = [
        {"id": "TXN-3", "ccy": "USD", "amount": Decimal("200.00")},
        {"id": "TXN-1", "ccy": "GBP", "amount": Decimal("100.00")},
        {"id": "TXN-2", "ccy": "GBP", "amount": Decimal("500.00")},
        {"id": "TXN-4", "ccy": "GBP", "amount": Decimal("500.00")},
    ]
    ordered = sorted(
        postings,
        key=lambda row: (str(row["ccy"]), -Decimal(str(row["amount"])), str(row["id"])),
    )
    result = [{"id": str(r["id"]), "ccy": str(r["ccy"]), "amount": str(r["amount"])} for r in ordered]
    assert [r["id"] for r in result] == ["TXN-2", "TXN-4", "TXN-1", "TXN-3"]
    return result


def main() -> None:
    """Execute all module examples and print deterministic summaries."""
    examples = [
        example_keyword_only_and_safe_defaults,
        example_args_and_kwargs_audit_builder,
        example_legb_scope_and_closure,
        example_lambda_map_and_filter,
        example_enumerate_and_strict_zip,
        example_custom_multi_key_sorting,
    ]
    for fn in examples:
        print(f"[{fn.__name__}] -> {fn()}")


if __name__ == "__main__":
    main()
