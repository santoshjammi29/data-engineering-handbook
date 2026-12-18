"""Level 02, Module 01: OOP, Classes, Composition & Abstract Base Classes.

Demonstrates encapsulation, @classmethod/@staticmethod, composition over
inheritance, ABCs, polymorphism, and dunder methods in a synthetic banking domain.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from decimal import ROUND_HALF_EVEN, Decimal


class BankAccount:
    """Encapsulated synthetic bank account enforcing non-negative balance invariants."""

    def __init__(self, account_id: str, currency: str, opening_balance: Decimal) -> None:
        if opening_balance < Decimal("0.00"):
            raise ValueError("Opening balance cannot be negative")
        self.account_id = account_id
        self.currency = currency.upper()
        self._balance = opening_balance.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)

    @property
    def balance(self) -> Decimal:
        return self._balance

    def deposit(self, amount: Decimal) -> Decimal:
        if amount <= Decimal("0.00"):
            raise ValueError("Deposit must be positive")
        self._balance = (self._balance + amount).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
        return self._balance

    def withdraw(self, amount: Decimal) -> Decimal:
        if amount <= Decimal("0.00"):
            raise ValueError("Withdrawal must be positive")
        if amount > self._balance:
            raise ValueError("Insufficient funds")
        self._balance = (self._balance - amount).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
        return self._balance

    @classmethod
    def from_record(cls, record: dict[str, str]) -> BankAccount:
        return cls(
            account_id=record["account_id"],
            currency=record["currency"],
            opening_balance=Decimal(record["balance"]),
        )

    @staticmethod
    def is_valid_synthetic_id(account_id: str) -> bool:
        return account_id.startswith("ACC-SYN-")

    def __repr__(self) -> str:
        return f"BankAccount(account_id={self.account_id!r}, currency={self.currency!r}, balance={self._balance})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, BankAccount):
            return NotImplemented
        return (
            self.account_id == other.account_id
            and self.currency == other.currency
            and self._balance == other._balance
        )


class FeePolicy(ABC):
    """Abstract contract for payment rail fee calculation."""

    @abstractmethod
    def calculate(self, amount: Decimal) -> Decimal:
        """Return quantized fee for the given gross amount."""


class FlatFeePolicy(FeePolicy):
    def __init__(self, flat_fee: Decimal) -> None:
        self.flat_fee = flat_fee

    def calculate(self, amount: Decimal) -> Decimal:
        return self.flat_fee.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)


class BpsFeePolicy(FeePolicy):
    def __init__(self, bps: Decimal) -> None:
        self.bps = bps

    def calculate(self, amount: Decimal) -> Decimal:
        return (amount * self.bps / Decimal("10000")).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_EVEN
        )


class PaymentProcessor:
    """Composes a FeePolicy rather than inheriting from fee classes."""

    def __init__(self, rail: str, fee_policy: FeePolicy) -> None:
        self.rail = rail
        self.fee_policy = fee_policy

    def net_settlement(self, gross_amount: Decimal) -> Decimal:
        fee = self.fee_policy.calculate(gross_amount)
        return (gross_amount - fee).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)


def example_encapsulated_account_invariants() -> dict[str, object]:
    """Verify deposit, withdrawal, and overdraft rejection on BankAccount."""
    acct = BankAccount("ACC-SYN-1001", "GBP", Decimal("500.00"))
    acct.deposit(Decimal("200.00"))
    acct.withdraw(Decimal("150.50"))
    overdraft_blocked = False
    try:
        acct.withdraw(Decimal("999.00"))
    except ValueError:
        overdraft_blocked = True

    assert acct.balance == Decimal("549.50")
    assert overdraft_blocked is True
    return {"balance": str(acct.balance), "overdraft_blocked": overdraft_blocked}


def example_classmethod_and_staticmethod() -> dict[str, object]:
    """Construct BankAccount via @classmethod and validate IDs via @staticmethod."""
    acct = BankAccount.from_record(
        {"account_id": "ACC-SYN-2002", "currency": "eur", "balance": "325.40"}
    )
    valid = BankAccount.is_valid_synthetic_id(acct.account_id)
    assert acct.currency == "EUR" and acct.balance == Decimal("325.40") and valid is True
    return {"account_id": acct.account_id, "currency": acct.currency, "valid_id": valid}


def example_composition_over_inheritance() -> dict[str, str]:
    """Swap fee policies dynamically inside PaymentProcessor via composition."""
    chaps = PaymentProcessor("CHAPS", FlatFeePolicy(Decimal("25.00")))
    card = PaymentProcessor("CARD", BpsFeePolicy(Decimal("150")))  # 1.50%

    net_chaps = chaps.net_settlement(Decimal("10000.00"))
    net_card = card.net_settlement(Decimal("1000.00"))
    assert net_chaps == Decimal("9975.00")
    assert net_card == Decimal("985.00")
    return {"chaps_net": str(net_chaps), "card_net": str(net_card)}


def example_abc_instantiation_guard() -> dict[str, bool]:
    """Confirm ABC prevents instantiating an incomplete FeePolicy subclass."""
    blocked = False
    try:
        FeePolicy()  # type: ignore[abstract]
    except TypeError:
        blocked = True
    assert blocked is True
    return {"abstract_instantiation_blocked": blocked}


def example_polymorphic_rail_batch() -> dict[str, str]:
    """Process a heterogeneous list of FeePolicy implementations uniformly."""
    policies: list[FeePolicy] = [
        FlatFeePolicy(Decimal("5.00")),
        BpsFeePolicy(Decimal("20")),
        FlatFeePolicy(Decimal("0.00")),
    ]
    total_fees = sum(
        (p.calculate(Decimal("1000.00")) for p in policies),
        start=Decimal("0.00"),
    )
    assert total_fees == Decimal("7.00")
    return {"total_fees": str(total_fees)}


def example_dunder_repr_and_equality() -> dict[str, object]:
    """Verify deterministic __repr__ and value-based __eq__ on BankAccount."""
    a1 = BankAccount("ACC-SYN-3003", "USD", Decimal("100.00"))
    a2 = BankAccount("ACC-SYN-3003", "USD", Decimal("100.00"))
    assert a1 == a2
    assert "ACC-SYN-3003" in repr(a1)
    return {"equal": a1 == a2, "repr": repr(a1)}


def main() -> None:
    """Execute all module examples and print deterministic summaries."""
    examples = [
        example_encapsulated_account_invariants,
        example_classmethod_and_staticmethod,
        example_composition_over_inheritance,
        example_abc_instantiation_guard,
        example_polymorphic_rail_batch,
        example_dunder_repr_and_equality,
    ]
    for fn in examples:
        print(f"[{fn.__name__}] -> {fn()}")


if __name__ == "__main__":
    main()
