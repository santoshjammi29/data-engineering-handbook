"""Level 03, Module 01: Iterators, Generators, Decorators, Context Managers & Data Model.

Demonstrates custom iterators, lazy generator pipelines, @wraps decorators,
context managers, metaclass plugin registries, MRO inspection, and dunder
container/arithmetic protocols on synthetic banking primitives.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from contextlib import contextmanager
from decimal import Decimal
from functools import wraps
from typing import ParamSpec, TypeVar

P = ParamSpec("P")
R = TypeVar("R")


class BatchPageIterator:
    """Custom iterator yielding fixed-size slices of synthetic transaction IDs."""

    def __init__(self, items: list[str], page_size: int) -> None:
        self._items = items
        self._page_size = page_size
        self._index = 0

    def __iter__(self) -> BatchPageIterator:
        return self

    def __next__(self) -> list[str]:
        if self._index >= len(self._items):
            raise StopIteration
        chunk = self._items[self._index : self._index + self._page_size]
        self._index += self._page_size
        return chunk


def example_custom_iterator_pagination() -> dict[str, object]:
    """Iterate through synthetic transaction IDs in fixed-size pages."""
    ids = [f"TXN-{i:03d}" for i in range(1, 8)]
    pages = list(BatchPageIterator(ids, page_size=3))
    assert pages == [["TXN-001", "TXN-002", "TXN-003"], ["TXN-004", "TXN-005", "TXN-006"], ["TXN-007"]]
    return {"page_count": len(pages), "last_page": pages[-1]}


def example_lazy_generator_pipeline() -> dict[str, object]:
    """Compose lazy generators to filter and sum GBP postings in O(1) memory."""
    raw_stream = [
        ("GBP", Decimal("120.00")),
        ("EUR", Decimal("90.00")),
        ("GBP", Decimal("280.50")),
        ("USD", Decimal("50.00")),
    ]

    def only_currency(rows: list[tuple[str, Decimal]], ccy: str) -> Iterator[Decimal]:
        for row_ccy, amt in rows:
            if row_ccy == ccy:
                yield amt

    gen = only_currency(raw_stream, "GBP")
    total = sum(gen, start=Decimal("0.00"))
    assert total == Decimal("400.50")
    return {"gbp_total": str(total)}


def example_parameterized_audit_decorator() -> dict[str, object]:
    """Wrap a settlement function with an audit trail while preserving metadata."""
    audit_log: list[str] = []

    def audit_action(action_name: str) -> Callable[[Callable[P, R]], Callable[P, R]]:
        def decorator(fn: Callable[P, R]) -> Callable[P, R]:
            @wraps(fn)
            def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
                audit_log.append(f"START:{action_name}")
                result = fn(*args, **kwargs)
                audit_log.append(f"END:{action_name}")
                return result

            return wrapper

        return decorator

    @audit_action("POST_TRANSFER")
    def post_transfer(amount: Decimal) -> Decimal:
        """Post a synthetic transfer."""
        return amount

    out = post_transfer(Decimal("150.00"))
    assert out == Decimal("150.00")
    assert post_transfer.__name__ == "post_transfer"
    assert audit_log == ["START:POST_TRANSFER", "END:POST_TRANSFER"]
    return {"fn_name": post_transfer.__name__, "audit_log": audit_log}


def example_context_manager_audit_scope() -> dict[str, object]:
    """Guarantee transaction scope cleanup even when an exception is raised."""
    lifecycle: list[str] = []

    @contextmanager
    def audit_scope(scope_id: str) -> Iterator[str]:
        lifecycle.append(f"OPEN:{scope_id}")
        try:
            yield scope_id
        except ValueError:
            lifecycle.append(f"ROLLBACK:{scope_id}")
            raise
        else:
            lifecycle.append(f"COMMIT:{scope_id}")
        finally:
            lifecycle.append(f"CLOSE:{scope_id}")

    with audit_scope("BATCH-1"):
        pass

    try:
        with audit_scope("BATCH-2"):
            raise ValueError("imbalance")
    except ValueError:
        pass

    assert lifecycle == [
        "OPEN:BATCH-1",
        "COMMIT:BATCH-1",
        "CLOSE:BATCH-1",
        "OPEN:BATCH-2",
        "ROLLBACK:BATCH-2",
        "CLOSE:BATCH-2",
    ]
    return {"lifecycle": lifecycle}


def example_metaclass_rail_registry() -> dict[str, object]:
    """Auto-register payment rail handlers via a custom metaclass."""
    registry: dict[str, type[object]] = {}

    class RailMeta(type):
        def __new__(
            mcs: type[RailMeta],
            name: str,
            bases: tuple[type[object], ...],
            namespace: dict[str, object],
        ) -> RailMeta:
            cls = super().__new__(mcs, name, bases, namespace)
            rail_code = namespace.get("rail_code")
            if isinstance(rail_code, str):
                registry[rail_code] = cls
            return cls

    class BaseRail(metaclass=RailMeta):
        rail_code: str | None = None

    class FasterPaymentsRail(BaseRail):
        rail_code = "FPS"

    class SepaInstantRail(BaseRail):
        rail_code = "SEPA_INST"

    assert sorted(registry.keys()) == ["FPS", "SEPA_INST"]
    assert registry["FPS"] is FasterPaymentsRail
    assert registry["SEPA_INST"] is SepaInstantRail
    return {"registered_rails": sorted(registry.keys())}


def example_mro_and_dunder_data_model() -> dict[str, object]:
    """Inspect C3 MRO and implement __len__, __getitem__, and __add__ on a Ledger."""

    class AuditMixin:
        pass

    class Ledger(AuditMixin):
        def __init__(self, amounts: list[Decimal]) -> None:
            self._amounts = list(amounts)

        def __len__(self) -> int:
            return len(self._amounts)

        def __getitem__(self, index: int) -> Decimal:
            return self._amounts[index]

        def __add__(self, other: Ledger) -> Ledger:
            return Ledger(self._amounts + other._amounts)

    combined = Ledger([Decimal("10.00")]) + Ledger([Decimal("20.00"), Decimal("30.00")])
    mro_names = [cls.__name__ for cls in Ledger.__mro__]
    assert len(combined) == 3 and combined[1] == Decimal("20.00")
    assert mro_names == ["Ledger", "AuditMixin", "object"]
    return {"combined_len": len(combined), "second_item": str(combined[1]), "mro": mro_names}


def main() -> None:
    """Execute all module examples and print deterministic summaries."""
    examples = [
        example_custom_iterator_pagination,
        example_lazy_generator_pipeline,
        example_parameterized_audit_decorator,
        example_context_manager_audit_scope,
        example_metaclass_rail_registry,
        example_mro_and_dunder_data_model,
    ]
    for fn in examples:
        print(f"[{fn.__name__}] -> {fn()}")


if __name__ == "__main__":
    main()
