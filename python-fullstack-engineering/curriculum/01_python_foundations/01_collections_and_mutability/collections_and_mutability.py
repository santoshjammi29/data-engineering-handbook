"""Level 01, Module 01: Collections, Mutability, Slicing & Comprehensions.

Demonstrates lists, tuples, sets, dicts, mutability pitfalls (shallow vs deep copy),
slicing, nested aggregations, and comprehensions on synthetic banking ledgers.
"""

from __future__ import annotations

import copy
from decimal import Decimal


def example_list_slicing_windows() -> dict[str, list[str]]:
    """Slice ordered transaction IDs to inspect head, tail, and reversed windows."""
    txns = ["TXN-01", "TXN-02", "TXN-03", "TXN-04", "TXN-05"]
    first_two = txns[:2]
    last_two = txns[-2:]
    reversed_copy = txns[::-1]

    assert first_two == ["TXN-01", "TXN-02"]
    assert last_two == ["TXN-04", "TXN-05"]
    assert reversed_copy[0] == "TXN-05"
    assert txns[0] == "TXN-01"  # Original list untouched
    return {"first_two": first_two, "last_two": last_two, "reversed_copy": reversed_copy}


def example_tuple_composite_keys() -> dict[str, str]:
    """Use immutable (account_id, currency) tuples as multi-currency ledger keys."""
    balances: dict[tuple[str, str], Decimal] = {
        ("ACC-SYN-01", "GBP"): Decimal("1200.00"),
        ("ACC-SYN-01", "EUR"): Decimal("850.50"),
        ("ACC-SYN-02", "GBP"): Decimal("400.00"),
    }
    balances[("ACC-SYN-01", "GBP")] += Decimal("300.00")
    assert balances[("ACC-SYN-01", "GBP")] == Decimal("1500.00")
    return {f"{acc}:{ccy}": str(amt) for (acc, ccy), amt in balances.items()}


def example_set_reconciliation_algebra() -> dict[str, list[str]]:
    """Reconcile core-banking IDs against payment-rail IDs using set operations."""
    core_ledger = {"TXN-100", "TXN-101", "TXN-102", "TXN-103"}
    rail_settlement = {"TXN-101", "TXN-102", "TXN-104"}

    matched = sorted(core_ledger & rail_settlement)
    missing_from_rail = sorted(core_ledger - rail_settlement)
    unmatched_on_rail = sorted(rail_settlement - core_ledger)

    assert matched == ["TXN-101", "TXN-102"]
    assert missing_from_rail == ["TXN-100", "TXN-103"]
    assert unmatched_on_rail == ["TXN-104"]
    return {
        "matched": matched,
        "missing_from_rail": missing_from_rail,
        "unmatched_on_rail": unmatched_on_rail,
    }


def example_shallow_vs_deep_copy_mutability() -> dict[str, str]:
    """Show why nested mutable dicts require deepcopy before what-if simulation."""
    original = {"account": "ACC-SYN-01", "limits": {"daily": Decimal("5000.00")}}
    shallow = original.copy()
    deep = copy.deepcopy(original)

    # Mutating nested dict in deep copy leaves original untouched
    deep["limits"]["daily"] = Decimal("9999.00")
    assert original["limits"]["daily"] == Decimal("5000.00")
    # Shallow copy shares the inner 'limits' dict reference
    assert shallow["limits"] is original["limits"]
    assert deep["limits"] is not original["limits"]
    return {
        "original_daily": str(original["limits"]["daily"]),
        "deep_copy_daily": str(deep["limits"]["daily"]),
    }


def example_nested_collection_grouping() -> dict[str, str]:
    """Group synthetic transactions by account_id into nested Decimal totals."""
    rows = [
        {"account": "ACC-SYN-01", "amount": Decimal("120.00")},
        {"account": "ACC-SYN-02", "amount": Decimal("75.25")},
        {"account": "ACC-SYN-01", "amount": Decimal("80.00")},
    ]
    totals: dict[str, Decimal] = {}
    for row in rows:
        acc = str(row["account"])
        totals[acc] = totals.get(acc, Decimal("0.00")) + Decimal(str(row["amount"]))

    assert totals == {"ACC-SYN-01": Decimal("200.00"), "ACC-SYN-02": Decimal("75.25")}
    return {k: str(v) for k, v in totals.items()}


def example_comprehensions_list_dict_set() -> dict[str, object]:
    """Use list, dict, and set comprehensions to filter high-value postings."""
    postings = [
        ("TXN-1", "GBP", Decimal("150.00")),
        ("TXN-2", "USD", Decimal("2500.00")),
        ("TXN-3", "GBP", Decimal("4100.00")),
        ("TXN-4", "EUR", Decimal("90.00")),
    ]
    high_value_ids = [tid for tid, _, amt in postings if amt >= Decimal("1000.00")]
    amount_by_id = {tid: str(amt) for tid, _, amt in postings if amt >= Decimal("1000.00")}
    unique_ccys = sorted({ccy for _, ccy, _ in postings})

    assert high_value_ids == ["TXN-2", "TXN-3"]
    assert amount_by_id == {"TXN-2": "2500.00", "TXN-3": "4100.00"}
    assert unique_ccys == ["EUR", "GBP", "USD"]
    return {
        "high_value_ids": high_value_ids,
        "amount_by_id": amount_by_id,
        "unique_ccys": unique_ccys,
    }


def main() -> None:
    """Execute all module examples and print deterministic summaries."""
    examples = [
        example_list_slicing_windows,
        example_tuple_composite_keys,
        example_set_reconciliation_algebra,
        example_shallow_vs_deep_copy_mutability,
        example_nested_collection_grouping,
        example_comprehensions_list_dict_set,
    ]
    for fn in examples:
        print(f"[{fn.__name__}] -> {fn()}")


if __name__ == "__main__":
    main()
