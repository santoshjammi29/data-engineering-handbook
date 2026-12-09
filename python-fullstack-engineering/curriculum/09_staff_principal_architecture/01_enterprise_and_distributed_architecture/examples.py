"""Level 09, Module 01: Enterprise & Distributed Architecture."""

from __future__ import annotations

from decimal import Decimal
from typing import Any


def example_ddd_anti_corruption_layer() -> dict[str, Any]:
    """Translate a legacy ISO-8583-like payload into a clean DDD Payment domain model."""
    legacy_msg = {"ACCT_NO": "100001", "AMT_PENCE": "125050", "CCY_CD": "826"}
    iso_ccy = {"826": "GBP", "978": "EUR", "840": "USD"}
    domain_payment = {
        "account_id": f"ACC-{legacy_msg['ACCT_NO']}",
        "amount": Decimal(legacy_msg["AMT_PENCE"]) / Decimal("100"),
        "currency": iso_ccy[legacy_msg["CCY_CD"]],
    }
    assert domain_payment["amount"] == Decimal("1250.50")
    assert domain_payment["currency"] == "GBP"
    return domain_payment


def example_cap_pacelc_tradeoff_evaluator() -> dict[str, str]:
    """Classify banking subsystems under PACELC (Partition->A/C; Else->L/C)."""
    workloads = {
        "core_double_entry_ledger": "PC/EC (Strong Consistency via Raft/Paxos)",
        "card_fraud_feature_cache": "PA/EL (Low-Latency Availability)",
        "regulatory_reporting_lakehouse": "PA/EC (Eventual Sync, Consistent Reads)",
    }
    assert workloads["core_double_entry_ledger"].startswith("PC/EC")
    return workloads


def example_transactional_outbox_relay() -> dict[str, Any]:
    """Simulate atomic DB write + outbox table insert + idempotent consumer relay."""
    outbox = [{"event_id": "EV-1", "topic": "payments.posted", "published": False}]
    consumer_seen: set[str] = set()
    applied = 0

    # Simulate relay delivering the same event twice (at-least-once)
    for _ in range(2):
        ev = outbox[0]
        if ev["event_id"] not in consumer_seen:
            consumer_seen.add(str(ev["event_id"]))
            applied += 1
        ev["published"] = True

    assert applied == 1  # effectively-once processing via idempotent consumer
    return {"outbox_published": outbox[0]["published"], "consumer_applied_count": applied}


def example_saga_orchestrator_with_compensation() -> dict[str, Any]:
    """Execute a 3-step Saga and trigger compensating actions on step-3 failure."""
    executed: list[str] = []
    compensated: list[str] = []

    steps = [
        ("reserve_funds", "release_funds", True),
        ("lock_fx_quote", "cancel_fx_quote", True),
        ("dispatch_swift", "recall_swift", False),  # fails!
    ]
    completed_stack: list[str] = []
    for action, undo, succeeds in steps:
        if succeeds:
            executed.append(action)
            completed_stack.append(undo)
        else:
            while completed_stack:
                compensated.append(completed_stack.pop())
            break

    assert executed == ["reserve_funds", "lock_fx_quote"]
    assert compensated == ["cancel_fx_quote", "release_funds"]
    return {"executed": executed, "compensated": compensated}


def example_cqrs_event_sourcing_projection() -> dict[str, Decimal]:
    """Rebuild a CQRS read projection deterministically from an immutable event stream."""
    events = [
        {"type": "AccountOpened", "amount": Decimal("0.00")},
        {"type": "FundsDeposited", "amount": Decimal("1000.00")},
        {"type": "FundsWithdrawn", "amount": Decimal("275.50")},
        {"type": "FundsDeposited", "amount": Decimal("50.00")},
    ]
    balance = Decimal("0.00")
    for ev in events:
        if ev["type"] == "FundsDeposited":
            balance += ev["amount"]
        elif ev["type"] == "FundsWithdrawn":
            balance -= ev["amount"]
    assert balance == Decimal("774.50")
    return {"projected_balance": balance}


def run_all() -> dict[str, Any]:
    return {
        "ddd_anti_corruption_layer": example_ddd_anti_corruption_layer(),
        "cap_pacelc_tradeoff_evaluator": example_cap_pacelc_tradeoff_evaluator(),
        "transactional_outbox_relay": example_transactional_outbox_relay(),
        "saga_orchestrator_with_compensation": example_saga_orchestrator_with_compensation(),
        "cqrs_event_sourcing_projection": example_cqrs_event_sourcing_projection(),
    }


if __name__ == "__main__":
    results = run_all()
    print(f"Executed {len(results)} examples successfully.")
