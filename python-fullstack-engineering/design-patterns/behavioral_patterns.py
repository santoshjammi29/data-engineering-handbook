"""Behavioral Design Patterns (8 runnable banking & data-engineering implementations)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass, field
from decimal import ROUND_HALF_EVEN, Decimal
from typing import Any

# ---------------------------------------------------------------------------
# 1. Strategy — Pluggable Fee Calculation Strategies
# ---------------------------------------------------------------------------


class FeeStrategy(ABC):
    @abstractmethod
    def compute(self, amount: Decimal) -> Decimal: ...


class FlatFeeStrategy(FeeStrategy):
    def __init__(self, fee: Decimal) -> None:
        self._fee = fee

    def compute(self, amount: Decimal) -> Decimal:
        return self._fee


class PercentageFeeStrategy(FeeStrategy):
    def __init__(self, rate: Decimal) -> None:
        self._rate = rate

    def compute(self, amount: Decimal) -> Decimal:
        return (amount * self._rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)


def demo_pattern_strategy() -> dict[str, object]:
    flat = FlatFeeStrategy(Decimal("2.50")).compute(Decimal("1000.00"))
    pct = PercentageFeeStrategy(Decimal("0.015")).compute(Decimal("1000.00"))
    return {"pattern": "strategy", "flat_fee": str(flat), "pct_fee": str(pct)}


# ---------------------------------------------------------------------------
# 2. Observer — Domain Event Bus for Fraud & Audit Listeners
# ---------------------------------------------------------------------------


class EventBus:
    def __init__(self) -> None:
        self._subscribers: dict[str, list[Callable[[dict[str, Any]], None]]] = {}

    def subscribe(self, event_type: str, handler: Callable[[dict[str, Any]], None]) -> None:
        self._subscribers.setdefault(event_type, []).append(handler)

    def publish(self, event_type: str, payload: dict[str, Any]) -> None:
        for handler in self._subscribers.get(event_type, []):
            handler(payload)


def demo_pattern_observer() -> dict[str, object]:
    bus = EventBus()
    observed: list[str] = []
    bus.subscribe("PAYMENT_POSTED", lambda p: observed.append(f"audit:{p['id']}"))
    bus.subscribe("PAYMENT_POSTED", lambda p: observed.append(f"fraud:{p['id']}"))
    bus.publish("PAYMENT_POSTED", {"id": "TXN-77"})
    return {"pattern": "observer", "notifications": observed}


# ---------------------------------------------------------------------------
# 3. Command — Reversible Ledger Posting Command
# ---------------------------------------------------------------------------


@dataclass
class LedgerAccount:
    balance: Decimal


class TransferCommand:
    def __init__(self, source: LedgerAccount, target: LedgerAccount, amount: Decimal) -> None:
        self._source = source
        self._target = target
        self._amount = amount
        self._executed = False

    def execute(self) -> None:
        if self._source.balance < self._amount:
            raise ValueError("Insufficient funds")
        self._source.balance -= self._amount
        self._target.balance += self._amount
        self._executed = True

    def undo(self) -> None:
        if self._executed:
            self._target.balance -= self._amount
            self._source.balance += self._amount
            self._executed = False


def demo_pattern_command() -> dict[str, object]:
    src = LedgerAccount(Decimal("500.00"))
    dst = LedgerAccount(Decimal("100.00"))
    cmd = TransferCommand(src, dst, Decimal("150.00"))
    cmd.execute()
    after_exec = (str(src.balance), str(dst.balance))
    cmd.undo()
    after_undo = (str(src.balance), str(dst.balance))
    return {"pattern": "command", "after_exec": after_exec, "after_undo": after_undo}


# ---------------------------------------------------------------------------
# 4. Chain of Responsibility — Multi-Stage Payment Compliance Checks
# ---------------------------------------------------------------------------


class ComplianceHandler(ABC):
    def __init__(self, next_handler: ComplianceHandler | None = None) -> None:
        self._next = next_handler

    def handle(self, payment: dict[str, Any]) -> tuple[bool, str]:
        ok, reason = self._check(payment)
        if not ok:
            return False, reason
        if self._next is not None:
            return self._next.handle(payment)
        return True, "APPROVED"

    @abstractmethod
    def _check(self, payment: dict[str, Any]) -> tuple[bool, str]: ...


class SanctionsHandler(ComplianceHandler):
    def _check(self, payment: dict[str, Any]) -> tuple[bool, str]:
        if payment.get("country") in {"XX_SANCTIONED"}:
            return False, "SANCTIONS_BLOCK"
        return True, "OK"


class LimitHandler(ComplianceHandler):
    def _check(self, payment: dict[str, Any]) -> tuple[bool, str]:
        if Decimal(str(payment["amount"])) > Decimal("50000.00"):
            return False, "LIMIT_EXCEEDED"
        return True, "OK"


def demo_pattern_chain_of_responsibility() -> dict[str, object]:
    chain = SanctionsHandler(LimitHandler())
    ok_res = chain.handle({"country": "GB", "amount": "1200.00"})
    blocked_res = chain.handle({"country": "GB", "amount": "90000.00"})
    return {"pattern": "chain_of_responsibility", "valid": ok_res, "over_limit": blocked_res}


# ---------------------------------------------------------------------------
# 5. State Machine — Payment Lifecycle Transition Guard
# ---------------------------------------------------------------------------


class PaymentStateMachine:
    _TRANSITIONS: dict[str, set[str]] = {
        "INITIATED": {"VALIDATED", "REJECTED"},
        "VALIDATED": {"SETTLED", "FAILED"},
        "SETTLED": {"REVERSED"},
        "REJECTED": set(),
        "FAILED": set(),
        "REVERSED": set(),
    }

    def __init__(self) -> None:
        self.state = "INITIATED"

    def transition(self, target: str) -> str:
        if target not in self._TRANSITIONS[self.state]:
            raise ValueError(f"Illegal transition {self.state} -> {target}")
        self.state = target
        return self.state


def demo_pattern_state_machine() -> dict[str, object]:
    sm = PaymentStateMachine()
    sm.transition("VALIDATED")
    sm.transition("SETTLED")
    invalid_blocked = False
    try:
        sm.transition("INITIATED")
    except ValueError:
        invalid_blocked = True
    return {"pattern": "state_machine", "final_state": sm.state, "invalid_blocked": invalid_blocked}


# ---------------------------------------------------------------------------
# 6. Template Method — Standardized ETL Job Skeleton
# ---------------------------------------------------------------------------


class BaseEtlJob(ABC):
    def run(self) -> dict[str, Any]:
        raw = self.extract()
        cleaned = self.transform(raw)
        return self.load(cleaned)

    @abstractmethod
    def extract(self) -> list[dict[str, Any]]: ...

    @abstractmethod
    def transform(self, rows: list[dict[str, Any]]) -> list[dict[str, Any]]: ...

    def load(self, rows: list[dict[str, Any]]) -> dict[str, Any]:
        return {"loaded_count": len(rows), "sample": rows[0] if rows else None}


class FxRatesEtlJob(BaseEtlJob):
    def extract(self) -> list[dict[str, Any]]:
        return [{"pair": "eurusd", "rate": "1.085"}, {"pair": "gbpusd", "rate": "1.271"}]

    def transform(self, rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        return [{"pair": r["pair"].upper(), "rate": str(Decimal(r["rate"]).quantize(Decimal("0.0001")))} for r in rows]


def demo_pattern_template_method() -> dict[str, object]:
    res = FxRatesEtlJob().run()
    return {"pattern": "template_method", **res}


# ---------------------------------------------------------------------------
# 7. Specification — Composable AML Alert Rules
# ---------------------------------------------------------------------------


class Specification(ABC):
    @abstractmethod
    def is_satisfied_by(self, item: dict[str, Any]) -> bool: ...

    def __and__(self, other: Specification) -> Specification:
        return AndSpec(self, other)


@dataclass(frozen=True)
class AndSpec(Specification):
    left: Specification
    right: Specification

    def is_satisfied_by(self, item: dict[str, Any]) -> bool:
        return self.left.is_satisfied_by(item) and self.right.is_satisfied_by(item)


@dataclass(frozen=True)
class HighAmountSpec(Specification):
    threshold: Decimal

    def is_satisfied_by(self, item: dict[str, Any]) -> bool:
        return Decimal(str(item["amount"])) >= self.threshold


@dataclass(frozen=True)
class CrossBorderSpec(Specification):
    def is_satisfied_by(self, item: dict[str, Any]) -> bool:
        return item["origin_country"] != item["dest_country"]


def demo_pattern_specification() -> dict[str, object]:
    rule = HighAmountSpec(Decimal("10000.00")) & CrossBorderSpec()
    flagged = rule.is_satisfied_by({"amount": "15000.00", "origin_country": "GB", "dest_country": "SG"})
    cleared = rule.is_satisfied_by({"amount": "15000.00", "origin_country": "GB", "dest_country": "GB"})
    return {"pattern": "specification", "flagged": flagged, "cleared": not cleared}


# ---------------------------------------------------------------------------
# 8. Pipeline / Filter — Composable Record Transformation Chain
# ---------------------------------------------------------------------------


@dataclass
class DataPipeline:
    stages: list[Callable[[list[dict[str, Any]]], list[dict[str, Any]]]] = field(default_factory=list)

    def add_stage(self, fn: Callable[[list[dict[str, Any]]], list[dict[str, Any]]]) -> DataPipeline:
        self.stages.append(fn)
        return self

    def execute(self, rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        current = rows
        for stage in self.stages:
            current = stage(current)
        return current


def demo_pattern_pipeline_filter() -> dict[str, object]:
    pipe = (
        DataPipeline()
        .add_stage(lambda rs: [r for r in rs if Decimal(r["amount"]) > Decimal("0")])
        .add_stage(lambda rs: [{**r, "currency": r["currency"].upper()} for r in rs])
    )
    out = pipe.execute([{"amount": "-5", "currency": "usd"}, {"amount": "42.00", "currency": "eur"}])
    return {"pattern": "pipeline_filter", "output_count": len(out), "first_currency": out[0]["currency"]}
