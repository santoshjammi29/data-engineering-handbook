"""Level 02, Module 02: Dataclasses, Enums, Properties & Descriptors.

Demonstrates frozen slotted dataclasses, __post_init__ invariants, StrEnum
state machines, computed properties, dataclasses.replace, and a custom
validation descriptor for positive monetary fields.
"""

from __future__ import annotations

from dataclasses import FrozenInstanceError, dataclass, replace
from datetime import UTC, datetime
from decimal import ROUND_HALF_EVEN, Decimal
from enum import StrEnum


class PaymentStatus(StrEnum):
    PENDING = "PENDING"
    SETTLED = "SETTLED"
    REVERSED = "REVERSED"


@dataclass(frozen=True, slots=True)
class Money:
    amount: Decimal
    currency: str

    def __post_init__(self) -> None:
        if len(self.currency) != 3 or not self.currency.isupper():
            raise ValueError(f"Currency must be 3 uppercase letters: {self.currency!r}")
        quantized = self.amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
        object.__setattr__(self, "amount", quantized)

    def add(self, other: Money) -> Money:
        if self.currency != other.currency:
            raise ValueError("Cannot add different currencies")
        return Money(self.amount + other.amount, self.currency)


@dataclass(frozen=True, slots=True)
class PaymentEvent:
    txn_id: str
    account_id: str
    gross: Money
    fee: Money
    status: PaymentStatus
    processed_at: datetime

    @property
    def net_amount(self) -> Decimal:
        return (self.gross.amount - self.fee.amount).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_EVEN
        )


class PositiveDecimal:
    """Reusable data descriptor enforcing strictly positive quantized Decimals."""

    def __set_name__(self, owner: type[object], name: str) -> None:
        self.private_name = f"_{name}"

    def __get__(self, obj: object, objtype: type[object] | None = None) -> Decimal:
        if obj is None:
            return Decimal("0.00")
        return getattr(obj, self.private_name)

    def __set__(self, obj: object, value: Decimal) -> None:
        if value <= Decimal("0.00"):
            raise ValueError(f"{self.private_name[1:]} must be positive")
        setattr(obj, self.private_name, value.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN))


class CreditFacility:
    credit_limit = PositiveDecimal()

    def __init__(self, facility_id: str, credit_limit: Decimal) -> None:
        self.facility_id = facility_id
        self.credit_limit = credit_limit


def example_frozen_slotted_dataclass() -> dict[str, object]:
    """Confirm frozen Money instances are immutable, hashable, and slotted."""
    m1 = Money(Decimal("100.005"), "GBP")
    m2 = Money(Decimal("50.00"), "GBP")
    total = m1.add(m2)
    immutable = False
    try:
        m1.amount = Decimal("0.00")  # type: ignore[misc]
    except FrozenInstanceError:
        immutable = True

    assert total == Money(Decimal("150.00"), "GBP")
    assert immutable is True
    assert not hasattr(m1, "__dict__")  # slots=True eliminates per-instance __dict__
    return {"total": str(total.amount), "immutable": immutable, "has_dict": hasattr(m1, "__dict__")}


def example_post_init_validation() -> dict[str, bool]:
    """Reject malformed currency codes at dataclass construction time."""
    rejected = False
    try:
        Money(Decimal("10.00"), "gbp")
    except ValueError:
        rejected = True
    assert rejected is True
    return {"lowercase_currency_rejected": rejected}


def example_strenum_state_machine() -> dict[str, object]:
    """Validate allowed payment state transitions using StrEnum."""
    allowed_transitions: dict[PaymentStatus, set[PaymentStatus]] = {
        PaymentStatus.PENDING: {PaymentStatus.SETTLED},
        PaymentStatus.SETTLED: {PaymentStatus.REVERSED},
        PaymentStatus.REVERSED: set(),
    }
    can_settle = PaymentStatus.SETTLED in allowed_transitions[PaymentStatus.PENDING]
    can_reverse_pending = PaymentStatus.REVERSED in allowed_transitions[PaymentStatus.PENDING]
    assert can_settle is True and can_reverse_pending is False
    assert PaymentStatus.SETTLED == "SETTLED"  # StrEnum interoperability
    return {"can_settle": can_settle, "can_reverse_pending": can_reverse_pending}


def example_computed_property_on_event() -> dict[str, str]:
    """Compute net settlement dynamically via @property without stale cached state."""
    ev = PaymentEvent(
        txn_id="TXN-SYN-501",
        account_id="ACC-SYN-01",
        gross=Money(Decimal("500.00"), "GBP"),
        fee=Money(Decimal("3.75"), "GBP"),
        status=PaymentStatus.PENDING,
        processed_at=datetime(2026, 3, 15, 9, 0, tzinfo=UTC),
    )
    assert ev.net_amount == Decimal("496.25")
    return {"txn_id": ev.txn_id, "net_amount": str(ev.net_amount)}


def example_immutable_dataclass_replace() -> dict[str, str]:
    """Produce a settled copy of a frozen PaymentEvent using dataclasses.replace."""
    pending = PaymentEvent(
        txn_id="TXN-SYN-502",
        account_id="ACC-SYN-01",
        gross=Money(Decimal("200.00"), "EUR"),
        fee=Money(Decimal("1.50"), "EUR"),
        status=PaymentStatus.PENDING,
        processed_at=datetime(2026, 3, 15, 9, 5, tzinfo=UTC),
    )
    settled = replace(pending, status=PaymentStatus.SETTLED)
    assert pending.status is PaymentStatus.PENDING
    assert settled.status is PaymentStatus.SETTLED
    return {"original_status": pending.status.value, "updated_status": settled.status.value}


def example_positive_decimal_descriptor() -> dict[str, object]:
    """Enforce reusable positive-Decimal validation via a Python descriptor."""
    facility = CreditFacility("FAC-SYN-01", Decimal("25000.00"))
    rejected = False
    try:
        facility.credit_limit = Decimal("-100.00")
    except ValueError:
        rejected = True

    assert facility.credit_limit == Decimal("25000.00")
    assert rejected is True
    return {"credit_limit": str(facility.credit_limit), "negative_rejected": rejected}


def main() -> None:
    """Execute all module examples and print deterministic summaries."""
    examples = [
        example_frozen_slotted_dataclass,
        example_post_init_validation,
        example_strenum_state_machine,
        example_computed_property_on_event,
        example_immutable_dataclass_replace,
        example_positive_decimal_descriptor,
    ]
    for fn in examples:
        print(f"[{fn.__name__}] -> {fn()}")


if __name__ == "__main__":
    main()
