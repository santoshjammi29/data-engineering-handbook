"""Level 02, Module 03: Typing, Structural Protocols & Generics.

Demonstrates PEP 585/604 annotations, structural Protocols, Generic[T] envelopes,
TypedDict + TypeGuard narrowing, NewType domain IDs, and @runtime_checkable checks.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Generic, Literal, NewType, Protocol, TypedDict, TypeGuard, TypeVar, runtime_checkable

AccountId = NewType("AccountId", str)
CustomerId = NewType("CustomerId", str)
CurrencyCode = Literal["GBP", "EUR", "USD"]

T = TypeVar("T")


@runtime_checkable
class BalanceStore(Protocol):
    """Structural interface satisfied by any store with get_balance & set_balance."""

    def get_balance(self, account_id: AccountId) -> Decimal: ...

    def set_balance(self, account_id: AccountId, amount: Decimal) -> None: ...


class InMemoryBalanceStore:
    """Concrete store that satisfies BalanceStore without inheriting from it."""

    def __init__(self) -> None:
        self._data: dict[AccountId, Decimal] = {}

    def get_balance(self, account_id: AccountId) -> Decimal:
        return self._data.get(account_id, Decimal("0.00"))

    def set_balance(self, account_id: AccountId, amount: Decimal) -> None:
        self._data[account_id] = amount


@dataclass(frozen=True, slots=True)
class BatchResult(Generic[T]):
    """Generic pipeline result envelope carrying typed items and error count."""

    items: tuple[T, ...]
    failed_count: int

    @property
    def success_count(self) -> int:
        return len(self.items)


class TransferPayload(TypedDict):
    account_id: str
    currency: CurrencyCode
    amount: str


def is_transfer_payload(raw: object) -> TypeGuard[TransferPayload]:
    """Runtime type guard that narrows untyped JSON objects to TransferPayload."""
    if not isinstance(raw, dict):
        return False
    return (
        isinstance(raw.get("account_id"), str)
        and raw.get("currency") in ("GBP", "EUR", "USD")
        and isinstance(raw.get("amount"), str)
    )


def example_newtype_and_literal_safety() -> dict[str, str]:
    """Distinguish AccountId from CustomerId and constrain currencies with Literal."""
    acc = AccountId("ACC-SYN-7001")
    cust = CustomerId("CUST-SYN-9001")
    ccy: CurrencyCode = "GBP"
    assert acc != cust
    return {"account_id": acc, "customer_id": cust, "currency": ccy}


def example_protocol_structural_subtyping() -> dict[str, str]:
    """Inject any object matching BalanceStore without inheritance coupling."""

    def credit_account(store: BalanceStore, account_id: AccountId, delta: Decimal) -> Decimal:
        updated = store.get_balance(account_id) + delta
        store.set_balance(account_id, updated)
        return updated

    store = InMemoryBalanceStore()
    acc = AccountId("ACC-SYN-7002")
    new_bal = credit_account(store, acc, Decimal("450.00"))
    assert new_bal == Decimal("450.00")
    return {"account_id": acc, "balance": str(new_bal)}


def example_generic_batch_result() -> dict[str, object]:
    """Instantiate Generic[T] BatchResult for both Decimal amounts and str IDs."""
    amount_batch: BatchResult[Decimal] = BatchResult(
        items=(Decimal("100.00"), Decimal("250.00")), failed_count=1
    )
    id_batch: BatchResult[str] = BatchResult(items=("TXN-1", "TXN-2", "TXN-3"), failed_count=0)

    assert amount_batch.success_count == 2
    assert id_batch.success_count == 3
    return {
        "amount_total": str(sum(amount_batch.items, start=Decimal("0.00"))),
        "id_count": id_batch.success_count,
    }


def example_typeguard_json_narrowing() -> dict[str, object]:
    """Narrow untyped dict payloads safely with TypeGuard before Decimal parsing."""
    raw_valid: object = {"account_id": "ACC-SYN-7003", "currency": "EUR", "amount": "95.25"}
    raw_invalid: object = {"account_id": "ACC-SYN-7003", "currency": "XXX", "amount": "95.25"}

    parsed_amount: Decimal | None = None
    if is_transfer_payload(raw_valid):
        parsed_amount = Decimal(raw_valid["amount"])

    assert parsed_amount == Decimal("95.25")
    assert is_transfer_payload(raw_invalid) is False
    return {"valid_parsed": str(parsed_amount), "invalid_rejected": True}


def example_runtime_checkable_protocol() -> dict[str, bool]:
    """Verify @runtime_checkable protocol conformance at plugin boundaries."""
    store = InMemoryBalanceStore()
    conforms = isinstance(store, BalanceStore)
    plain_dict_conforms = isinstance({}, BalanceStore)
    assert conforms is True and plain_dict_conforms is False
    return {"store_conforms": conforms, "dict_conforms": plain_dict_conforms}


def example_generic_first_or_default() -> dict[str, object]:
    """Write a type-preserving generic helper function using TypeVar."""

    def first_or_default(items: list[T], default: T) -> T:
        return items[0] if items else default

    first_amt = first_or_default([Decimal("42.00"), Decimal("99.00")], Decimal("0.00"))
    fallback_id = first_or_default([], "ACC-SYN-FALLBACK")
    assert first_amt == Decimal("42.00")
    assert fallback_id == "ACC-SYN-FALLBACK"
    return {"first_amt": str(first_amt), "fallback_id": fallback_id}


def main() -> None:
    """Execute all module examples and print deterministic summaries."""
    examples = [
        example_newtype_and_literal_safety,
        example_protocol_structural_subtyping,
        example_generic_batch_result,
        example_typeguard_json_narrowing,
        example_runtime_checkable_protocol,
        example_generic_first_or_default,
    ]
    for fn in examples:
        print(f"[{fn.__name__}] -> {fn()}")


if __name__ == "__main__":
    main()
