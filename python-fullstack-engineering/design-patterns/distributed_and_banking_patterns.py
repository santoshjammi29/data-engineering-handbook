"""Distributed & Banking Design Patterns (8 runnable enterprise implementations)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import UTC, datetime
from decimal import Decimal
from typing import Any

# ---------------------------------------------------------------------------
# 1. Repository — Abstracted Account Persistence
# ---------------------------------------------------------------------------


@dataclass
class AccountRecord:
    account_id: str
    owner: str
    balance: Decimal


class InMemoryAccountRepository:
    def __init__(self) -> None:
        self._store: dict[str, AccountRecord] = {}

    def save(self, account: AccountRecord) -> None:
        self._store[account.account_id] = account

    def get(self, account_id: str) -> AccountRecord | None:
        return self._store.get(account_id)


def demo_pattern_repository() -> dict[str, object]:
    repo = InMemoryAccountRepository()
    repo.save(AccountRecord("ACC-01", "Alice", Decimal("1200.00")))
    fetched = repo.get("ACC-01")
    return {"pattern": "repository", "found": fetched is not None, "balance": str(fetched.balance) if fetched else None}


# ---------------------------------------------------------------------------
# 2. Unit of Work — Atomic Multi-Aggregate Commit / Rollback
# ---------------------------------------------------------------------------


class LedgerUnitOfWork:
    def __init__(self, balances: dict[str, Decimal]) -> None:
        self._live = balances
        self._staging: dict[str, Decimal] = {}

    def __enter__(self) -> LedgerUnitOfWork:
        self._staging = dict(self._live)
        return self

    def transfer(self, src: str, dst: str, amount: Decimal) -> None:
        if self._staging[src] < amount:
            raise ValueError("Insufficient funds")
        self._staging[src] -= amount
        self._staging[dst] += amount

    def commit(self) -> None:
        self._live.clear()
        self._live.update(self._staging)

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        self._staging.clear()


def demo_pattern_unit_of_work() -> dict[str, object]:
    balances = {"A": Decimal("100.00"), "B": Decimal("50.00")}
    try:
        with LedgerUnitOfWork(balances) as uow:
            uow.transfer("A", "B", Decimal("200.00"))
            uow.commit()
    except ValueError:
        pass
    with LedgerUnitOfWork(balances) as uow:
        uow.transfer("A", "B", Decimal("25.00"))
        uow.commit()
    return {"pattern": "unit_of_work", "A": str(balances["A"]), "B": str(balances["B"])}


# ---------------------------------------------------------------------------
# 3. Transactional Outbox — Atomic State + Event Capture
# ---------------------------------------------------------------------------


@dataclass
class OutboxMessage:
    event_id: str
    topic: str
    payload: dict[str, Any]
    published: bool = False


class OutboxLedgerService:
    def __init__(self) -> None:
        self.entries: list[dict[str, Any]] = []
        self.outbox: list[OutboxMessage] = []

    def post_payment(self, txn_id: str, amount: Decimal) -> None:
        self.entries.append({"txn_id": txn_id, "amount": str(amount)})
        self.outbox.append(
            OutboxMessage(event_id=f"evt-{txn_id}", topic="payments.posted", payload={"txn_id": txn_id, "amount": str(amount)})
        )

    def relay_pending(self) -> int:
        relayed = 0
        for msg in self.outbox:
            if not msg.published:
                msg.published = True
                relayed += 1
        return relayed


def demo_pattern_transactional_outbox() -> dict[str, object]:
    svc = OutboxLedgerService()
    svc.post_payment("TXN-901", Decimal("320.00"))
    relayed = svc.relay_pending()
    return {"pattern": "transactional_outbox", "entries": len(svc.entries), "relayed": relayed}


# ---------------------------------------------------------------------------
# 4. Saga Orchestrator — Compensating Multi-Step Cross-Border Transfer
# ---------------------------------------------------------------------------


class SagaOrchestrator:
    def __init__(self) -> None:
        self.log: list[str] = []

    def execute(self, fail_at_step: int | None = None) -> dict[str, Any]:
        completed: list[str] = []
        steps = ["reserve_funds", "fx_lock", "credit_beneficiary"]
        for idx, step in enumerate(steps, start=1):
            if fail_at_step == idx:
                self.log.append(f"FAILED:{step}")
                for done in reversed(completed):
                    self.log.append(f"COMPENSATE:{done}")
                return {"status": "COMPENSATED", "log": list(self.log)}
            self.log.append(f"DO:{step}")
            completed.append(step)
        return {"status": "COMPLETED", "log": list(self.log)}


def demo_pattern_saga_orchestrator() -> dict[str, object]:
    saga = SagaOrchestrator()
    outcome = saga.execute(fail_at_step=3)
    return {"pattern": "saga_orchestrator", **outcome}


# ---------------------------------------------------------------------------
# 5. CQRS — Separated Write Model & Read Projection
# ---------------------------------------------------------------------------


class AccountCqrsSystem:
    def __init__(self) -> None:
        self._events: list[dict[str, Any]] = []
        self._read_balances: dict[str, Decimal] = {}

    def handle_deposit(self, account_id: str, amount: Decimal) -> None:
        event = {"type": "DEPOSIT", "account_id": account_id, "amount": amount, "ts": datetime.now(UTC).isoformat()}
        self._events.append(event)
        self._read_balances[account_id] = self._read_balances.get(account_id, Decimal("0.00")) + amount

    def query_balance(self, account_id: str) -> Decimal:
        return self._read_balances.get(account_id, Decimal("0.00"))


def demo_pattern_cqrs() -> dict[str, object]:
    sys = AccountCqrsSystem()
    sys.handle_deposit("ACC-7", Decimal("100.00"))
    sys.handle_deposit("ACC-7", Decimal("55.25"))
    return {"pattern": "cqrs", "balance": str(sys.query_balance("ACC-7")), "event_count": len(sys._events)}


# ---------------------------------------------------------------------------
# 6. Circuit Breaker — Protecting Downstream Core Banking Calls
# ---------------------------------------------------------------------------


@dataclass
class CircuitBreaker:
    failure_threshold: int = 2
    failures: int = 0
    state: str = "CLOSED"

    def call(self, fn: Any) -> Any:
        if self.state == "OPEN":
            raise RuntimeError("Circuit breaker is OPEN")
        try:
            res = fn()
            self.failures = 0
            self.state = "CLOSED"
            return res
        except Exception:
            self.failures += 1
            if self.failures >= self.failure_threshold:
                self.state = "OPEN"
            raise


def demo_pattern_circuit_breaker() -> dict[str, object]:
    cb = CircuitBreaker(failure_threshold=2)
    for _ in range(2):
        try:
            cb.call(lambda: (_ for _ in ()).throw(ConnectionError("timeout")))
        except ConnectionError:
            pass
    blocked = False
    try:
        cb.call(lambda: "ok")
    except RuntimeError:
        blocked = True
    return {"pattern": "circuit_breaker", "state": cb.state, "blocked_when_open": blocked}


# ---------------------------------------------------------------------------
# 7. Idempotent Consumer — Deduplicating At-Least-Once Kafka Messages
# ---------------------------------------------------------------------------


@dataclass
class IdempotentConsumer:
    seen_hashes: dict[str, str] = field(default_factory=dict)
    applied_total: Decimal = Decimal("0.00")

    def consume(self, key: str, payload: dict[str, Any]) -> str:
        digest = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
        if key in self.seen_hashes:
            if self.seen_hashes[key] != digest:
                raise ValueError("Idempotency conflict: payload mismatch")
            return "DUPLICATE_IGNORED"
        self.seen_hashes[key] = digest
        self.applied_total += Decimal(str(payload["amount"]))
        return "APPLIED"


def demo_pattern_idempotent_consumer() -> dict[str, object]:
    consumer = IdempotentConsumer()
    first = consumer.consume("k-1", {"amount": "75.00"})
    second = consumer.consume("k-1", {"amount": "75.00"})
    return {
        "pattern": "idempotent_consumer",
        "first": first,
        "second": second,
        "applied_total": str(consumer.applied_total),
    }


# ---------------------------------------------------------------------------
# 8. Maker-Checker Guard — Four-Eyes Separation of Duties
# ---------------------------------------------------------------------------


@dataclass
class ApprovalRequest:
    request_id: str
    maker_id: str
    amount: Decimal
    status: str = "PENDING"
    checker_id: str | None = None


class MakerCheckerGuard:
    def approve(self, req: ApprovalRequest, checker_id: str) -> ApprovalRequest:
        if checker_id == req.maker_id:
            raise PermissionError("Four-eyes violation: maker cannot approve own request")
        req.checker_id = checker_id
        req.status = "APPROVED"
        return req


def demo_pattern_maker_checker_guard() -> dict[str, object]:
    guard = MakerCheckerGuard()
    req = ApprovalRequest("REQ-1", maker_id="user_maker", amount=Decimal("25000.00"))
    self_blocked = False
    try:
        guard.approve(req, "user_maker")
    except PermissionError:
        self_blocked = True
    approved = guard.approve(req, "user_checker")
    return {
        "pattern": "maker_checker_guard",
        "self_approval_blocked": self_blocked,
        "status": approved.status,
        "checker": approved.checker_id,
    }
