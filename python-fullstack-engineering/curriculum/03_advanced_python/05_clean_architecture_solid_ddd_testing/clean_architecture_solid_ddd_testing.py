"""Level 03, Module 05: Clean Architecture, SOLID, DDD & Property-Based Testing.

Demonstrates SOLID open/closed policy composition, DDD Value Objects and
Aggregates (with maker-checker four-eyes control), Clean Architecture ports and
dependency injection, double-entry conservation, and Hypothesis property testing.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import ROUND_HALF_EVEN, Decimal
from typing import Protocol

from hypothesis import given, settings
from hypothesis import strategies as st


@dataclass(frozen=True, slots=True)
class Money:
    """DDD Value Object: immutable, currency-safe, banker-rounded."""

    amount: Decimal
    currency: str

    def __post_init__(self) -> None:
        quantized = self.amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
        object.__setattr__(self, "amount", quantized)

    def __add__(self, other: Money) -> Money:
        if self.currency != other.currency:
            raise ValueError("Currency mismatch")
        return Money(self.amount + other.amount, self.currency)

    def __sub__(self, other: Money) -> Money:
        if self.currency != other.currency:
            raise ValueError("Currency mismatch")
        return Money(self.amount - other.amount, self.currency)


@dataclass
class LedgerAccount:
    """DDD Aggregate Root enforcing balance and maker-checker invariants."""

    account_id: str
    balance: Money
    events: list[str] = field(default_factory=list)

    def debit(self, amount: Money, *, maker_id: str, checker_id: str) -> None:
        if maker_id == checker_id:
            raise PermissionError("Maker-Checker violation: maker_id must differ from checker_id")
        if amount.amount <= Decimal("0.00"):
            raise ValueError("Debit amount must be positive")
        if amount.amount > self.balance.amount:
            raise ValueError("Insufficient funds")
        self.balance = self.balance - amount
        self.events.append(f"DEBIT:{amount.amount}:{maker_id}->{checker_id}")

    def credit(self, amount: Money) -> None:
        if amount.amount <= Decimal("0.00"):
            raise ValueError("Credit amount must be positive")
        self.balance = self.balance + amount
        self.events.append(f"CREDIT:{amount.amount}")


class AccountRepository(Protocol):
    """Clean Architecture Port for aggregate persistence."""

    def get(self, account_id: str) -> LedgerAccount: ...

    def save(self, account: LedgerAccount) -> None: ...


class InMemoryAccountRepository:
    """Adapter implementing AccountRepository for fast offline execution."""

    def __init__(self, accounts: list[LedgerAccount]) -> None:
        self._store = {a.account_id: a for a in accounts}

    def get(self, account_id: str) -> LedgerAccount:
        return self._store[account_id]

    def save(self, account: LedgerAccount) -> None:
        self._store[account.account_id] = account


class TransferUseCase:
    """Application service orchestrating an atomic double-entry transfer."""

    def __init__(self, repo: AccountRepository) -> None:
        self._repo = repo

    def execute(
        self,
        source_id: str,
        target_id: str,
        amount: Money,
        *,
        maker_id: str,
        checker_id: str,
    ) -> tuple[Money, Money]:
        src = self._repo.get(source_id)
        dst = self._repo.get(target_id)
        src.debit(amount, maker_id=maker_id, checker_id=checker_id)
        dst.credit(amount)
        self._repo.save(src)
        self._repo.save(dst)
        return src.balance, dst.balance


class RiskRule(Protocol):
    def evaluate(self, amount: Decimal) -> bool: ...


class MaxTransferRule:
    def __init__(self, cap: Decimal) -> None:
        self.cap = cap

    def evaluate(self, amount: Decimal) -> bool:
        return amount <= self.cap


class PositiveAmountRule:
    def evaluate(self, amount: Decimal) -> bool:
        return amount > Decimal("0.00")


def example_solid_open_closed_rules() -> dict[str, bool]:
    """Compose open/closed RiskRule implementations without modifying evaluator logic."""
    rules: list[RiskRule] = [PositiveAmountRule(), MaxTransferRule(Decimal("10000.00"))]

    def passes_all(amount: Decimal) -> bool:
        return all(rule.evaluate(amount) for rule in rules)

    ok = passes_all(Decimal("2500.00"))
    too_large = passes_all(Decimal("50000.00"))
    assert ok is True and too_large is False
    return {"valid_amount_passed": ok, "excessive_amount_passed": too_large}


def example_ddd_value_object_money() -> dict[str, object]:
    """Verify Money value equality, quantization, and currency mismatch protection."""
    m1 = Money(Decimal("10.005"), "GBP")
    m2 = Money(Decimal("20.00"), "GBP")
    assert (m1 + m2) == Money(Decimal("30.00"), "GBP")

    mismatch_blocked = False
    try:
        _ = m1 + Money(Decimal("5.00"), "EUR")
    except ValueError:
        mismatch_blocked = True

    assert mismatch_blocked is True
    return {"sum_gbp": str((m1 + m2).amount), "mismatch_blocked": mismatch_blocked}


def example_ddd_aggregate_maker_checker() -> dict[str, object]:
    """Enforce four-eyes maker-checker control inside LedgerAccount aggregate."""
    acct = LedgerAccount("ACC-SYN-01", Money(Decimal("1000.00"), "GBP"))
    self_approval_blocked = False
    try:
        acct.debit(Money(Decimal("100.00"), "GBP"), maker_id="OP-1", checker_id="OP-1")
    except PermissionError:
        self_approval_blocked = True

    acct.debit(Money(Decimal("100.00"), "GBP"), maker_id="OP-1", checker_id="OP-2")
    assert self_approval_blocked is True
    assert acct.balance == Money(Decimal("900.00"), "GBP")
    return {"self_approval_blocked": self_approval_blocked, "balance": str(acct.balance.amount)}


def example_clean_architecture_di_transfer() -> dict[str, str]:
    """Execute TransferUseCase via injected InMemoryAccountRepository port."""
    repo = InMemoryAccountRepository(
        [
            LedgerAccount("ACC-SYN-A", Money(Decimal("500.00"), "GBP")),
            LedgerAccount("ACC-SYN-B", Money(Decimal("200.00"), "GBP")),
        ]
    )
    use_case = TransferUseCase(repo)
    src_bal, dst_bal = use_case.execute(
        "ACC-SYN-A",
        "ACC-SYN-B",
        Money(Decimal("125.50"), "GBP"),
        maker_id="MAKER-1",
        checker_id="CHECKER-2",
    )
    assert src_bal == Money(Decimal("374.50"), "GBP")
    assert dst_bal == Money(Decimal("325.50"), "GBP")
    return {"source_balance": str(src_bal.amount), "target_balance": str(dst_bal.amount)}


def example_double_entry_zero_sum_invariant() -> dict[str, object]:
    """Confirm total system liquidity is conserved before and after a transfer."""
    repo = InMemoryAccountRepository(
        [
            LedgerAccount("ACC-SYN-1", Money(Decimal("1000.00"), "EUR")),
            LedgerAccount("ACC-SYN-2", Money(Decimal("500.00"), "EUR")),
        ]
    )
    before = repo.get("ACC-SYN-1").balance.amount + repo.get("ACC-SYN-2").balance.amount
    TransferUseCase(repo).execute(
        "ACC-SYN-1",
        "ACC-SYN-2",
        Money(Decimal("333.33"), "EUR"),
        maker_id="M1",
        checker_id="C1",
    )
    after = repo.get("ACC-SYN-1").balance.amount + repo.get("ACC-SYN-2").balance.amount
    assert before == after == Decimal("1500.00")
    return {"liquidity_before": str(before), "liquidity_after": str(after), "conserved": True}


def example_hypothesis_property_conservation() -> dict[str, object]:
    """Use Hypothesis to fuzz 50 random transfers and prove conservation of money."""
    checked_cases = 0

    @settings(max_examples=50, derandomize=True, database=None)
    @given(
        src_init=st.decimals(min_value=Decimal("1.00"), max_value=Decimal("10000.00"), places=2),
        dst_init=st.decimals(min_value=Decimal("0.00"), max_value=Decimal("10000.00"), places=2),
        frac=st.decimals(min_value=Decimal("0.01"), max_value=Decimal("1.00"), places=2),
    )
    def check_conservation(src_init: Decimal, dst_init: Decimal, frac: Decimal) -> None:
        nonlocal checked_cases
        transfer_amt = (src_init * frac).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
        if transfer_amt <= Decimal("0.00"):
            transfer_amt = Decimal("0.01")
        if transfer_amt > src_init:
            transfer_amt = src_init

        repo = InMemoryAccountRepository(
            [
                LedgerAccount("S", Money(src_init, "GBP")),
                LedgerAccount("D", Money(dst_init, "GBP")),
            ]
        )
        src_after, dst_after = TransferUseCase(repo).execute(
            "S",
            "D",
            Money(transfer_amt, "GBP"),
            maker_id="M",
            checker_id="C",
        )
        assert src_after.amount + dst_after.amount == src_init + dst_init
        assert src_after.amount >= Decimal("0.00")
        checked_cases += 1

    check_conservation()
    assert checked_cases == 50
    return {"hypothesis_cases_verified": checked_cases}


def main() -> None:
    """Execute all module examples and print deterministic summaries."""
    examples = [
        example_solid_open_closed_rules,
        example_ddd_value_object_money,
        example_ddd_aggregate_maker_checker,
        example_clean_architecture_di_transfer,
        example_double_entry_zero_sum_invariant,
        example_hypothesis_property_conservation,
    ]
    for fn in examples:
        print(f"[{fn.__name__}] -> {fn()}")


if __name__ == "__main__":
    main()
