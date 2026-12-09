"""Project 08: Account & Transaction Ledger Service with Durable Idempotency & Double-Entry."""

from __future__ import annotations

import json
from dataclasses import dataclass
from decimal import ROUND_HALF_EVEN, Decimal


def _q(val: Decimal) -> Decimal:
    return val.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)


@dataclass(frozen=True)
class LedgerTransfer:
    idempotency_key: str
    from_account: str
    to_account: str
    amount: Decimal
    deduplicated: bool


class InMemoryLedgerService:
    """Double-entry ledger enforcing conservation of money and idempotent transfers."""

    def __init__(self, initial_balances: dict[str, Decimal]) -> None:
        self.balances: dict[str, Decimal] = {k: _q(v) for k, v in initial_balances.items()}
        self._processed: dict[str, LedgerTransfer] = {}

    def transfer(
        self,
        *,
        idempotency_key: str,
        from_account: str,
        to_account: str,
        amount: Decimal,
    ) -> LedgerTransfer:
        if idempotency_key in self._processed:
            prev = self._processed[idempotency_key]
            return LedgerTransfer(
                idempotency_key=prev.idempotency_key,
                from_account=prev.from_account,
                to_account=prev.to_account,
                amount=prev.amount,
                deduplicated=True,
            )

        amt = _q(amount)
        if amt <= Decimal("0"):
            raise ValueError("Transfer amount must be positive.")
        if self.balances.get(from_account, Decimal("0.00")) < amt:
            raise ValueError("Insufficient funds.")

        self.balances[from_account] = _q(self.balances[from_account] - amt)
        self.balances[to_account] = _q(self.balances.get(to_account, Decimal("0.00")) + amt)
        record = LedgerTransfer(idempotency_key, from_account, to_account, amt, False)
        self._processed[idempotency_key] = record
        return record


def run_demo() -> dict[str, object]:
    ledger = InMemoryLedgerService({"ACC-0000001": Decimal("1000.00"), "ACC-0000002": Decimal("500.00")})
    first = ledger.transfer(
        idempotency_key="TX-IDEM-01",
        from_account="ACC-0000001",
        to_account="ACC-0000002",
        amount=Decimal("250.25"),
    )
    replay = ledger.transfer(
        idempotency_key="TX-IDEM-01",
        from_account="ACC-0000001",
        to_account="ACC-0000002",
        amount=Decimal("250.25"),
    )
    return {
        "project": "08_account_transaction_services",
        "first_deduplicated": first.deduplicated,
        "replay_deduplicated": replay.deduplicated,
        "acc1_balance": str(ledger.balances["ACC-0000001"]),
        "acc2_balance": str(ledger.balances["ACC-0000002"]),
    }


if __name__ == "__main__":
    print(json.dumps(run_demo(), indent=2))
