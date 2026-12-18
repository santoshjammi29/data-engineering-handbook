"""Level 03, Module 02: CPython Internals, Memory, GIL & Garbage Collection.

Demonstrates CPython bytecode inspection, reference counting, cyclic garbage
collection with weakref verification, tracemalloc heap snapshots, __slots__
memory savings, and GIL / free-threaded Python 3.13/3.14 runtime checks.
"""

from __future__ import annotations

import dis
import gc
import sys
import tracemalloc
import weakref
from dataclasses import dataclass
from decimal import Decimal


def example_cpython_bytecode_opcodes() -> dict[str, object]:
    """Inspect CPython bytecode instructions generated for a fee formula."""

    def net_after_fee(gross: Decimal, fee: Decimal) -> Decimal:
        return gross - fee

    ops = [ins.opname for ins in dis.get_instructions(net_after_fee)]
    assert "RETURN_VALUE" in ops
    assert net_after_fee(Decimal("100.00"), Decimal("2.50")) == Decimal("97.50")
    return {"opcode_count": len(ops), "opcodes": ops[:5]}


def example_reference_counting() -> dict[str, int]:
    """Observe deterministic CPython reference counting as bindings are added/removed."""
    payload = {"txn_id": "TXN-SYN-9001", "ccy": "GBP"}
    base_refs = sys.getrefcount(payload)
    alias = payload
    after_alias_refs = sys.getrefcount(payload)
    del alias
    after_del_refs = sys.getrefcount(payload)

    assert after_alias_refs == base_refs + 1
    assert after_del_refs == base_refs
    return {
        "base_refs": base_refs,
        "after_alias_refs": after_alias_refs,
        "after_del_refs": after_del_refs,
    }


def example_cyclic_gc_and_weakref() -> dict[str, object]:
    """Create a reference cycle, confirm refcount alone keeps it alive, and reclaim via gc."""

    class AccountNode:
        def __init__(self, name: str) -> None:
            self.name = name
            self.peer: AccountNode | None = None

    a = AccountNode("ACC-SYN-A")
    b = AccountNode("ACC-SYN-B")
    a.peer = b
    b.peer = a
    weak_a = weakref.ref(a)

    del a
    del b
    collected = gc.collect()
    reclaimed = weak_a() is None
    assert reclaimed is True
    return {"gc_collected_objects": collected, "cycle_reclaimed": reclaimed}


def example_tracemalloc_batch_snapshot() -> dict[str, int]:
    """Measure peak memory allocated while materializing 2,000 synthetic ledger rows."""
    tracemalloc.start()
    try:
        rows = [(f"TXN-{i:05d}", Decimal("10.00")) for i in range(2000)]
        current_bytes, peak_bytes = tracemalloc.get_traced_memory()
        assert len(rows) == 2000
    finally:
        tracemalloc.stop()

    assert peak_bytes >= current_bytes > 0
    return {"current_bytes": current_bytes, "peak_bytes": peak_bytes}


def example_slots_memory_footprint() -> dict[str, object]:
    """Compare per-instance memory size of a standard dataclass vs slots=True."""

    @dataclass
    class RegularEntry:
        txn_id: str
        account_id: str
        amount: Decimal

    @dataclass(slots=True)
    class SlottedEntry:
        txn_id: str
        account_id: str
        amount: Decimal

    reg = RegularEntry("TXN-1", "ACC-SYN-01", Decimal("100.00"))
    slotted = SlottedEntry("TXN-1", "ACC-SYN-01", Decimal("100.00"))

    reg_total = sys.getsizeof(reg) + sys.getsizeof(reg.__dict__)
    slotted_total = sys.getsizeof(slotted)
    assert slotted_total < reg_total
    return {
        "regular_bytes_with_dict": reg_total,
        "slotted_bytes": slotted_total,
        "saved_bytes_per_object": reg_total - slotted_total,
    }


def example_gil_and_free_threaded_runtime_check() -> dict[str, object]:
    """Inspect GIL status and select concurrency strategy for CPython 3.11–3.14+."""
    is_gil_enabled_fn = getattr(sys, "_is_gil_enabled", None)
    gil_enabled = bool(is_gil_enabled_fn()) if callable(is_gil_enabled_fn) else True
    recommended_cpu_strategy = (
        "ProcessPoolExecutor_or_C_ext" if gil_enabled else "ThreadPoolExecutor_free_threaded"
    )
    return {
        "python_version": f"{sys.version_info.major}.{sys.version_info.minor}",
        "gil_enabled": gil_enabled,
        "recommended_cpu_strategy": recommended_cpu_strategy,
    }


def main() -> None:
    """Execute all module examples and print deterministic summaries."""
    examples = [
        example_cpython_bytecode_opcodes,
        example_reference_counting,
        example_cyclic_gc_and_weakref,
        example_tracemalloc_batch_snapshot,
        example_slots_memory_footprint,
        example_gil_and_free_threaded_runtime_check,
    ]
    for fn in examples:
        print(f"[{fn.__name__}] -> {fn()}")


if __name__ == "__main__":
    main()
