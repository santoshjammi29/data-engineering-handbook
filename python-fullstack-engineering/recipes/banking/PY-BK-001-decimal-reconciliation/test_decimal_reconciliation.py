"""Tests for PY-BK-001 Decimal Ledger Reconciliation."""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

from .decimal_reconciliation_example import reconcile_ledgers
from .decimal_reconciliation_solution import classify_breaks_with_tolerance


def test_reconcile_ledgers() -> None:
    data = json.loads((Path(__file__).parent / "sample_data.json").read_text(encoding="utf-8"))
    report = reconcile_ledgers(data["source"], data["target"])
    assert report.matched_count == 1
    assert report.missing_in_target == ["TXN-003"]
    assert report.extra_in_target == ["TXN-004"]
    assert report.amount_breaks == {"TXN-002": Decimal("0.02")}
    assert report.is_clean is False


def test_tolerance_classification_solution() -> None:
    breaks = {"TXN-002": Decimal("0.02"), "TXN-009": Decimal("5.00")}
    out = classify_breaks_with_tolerance(breaks, Decimal("0.05"))
    assert out["auto_cleared"] == ["TXN-002"]
    assert out["escalated"] == ["TXN-009"]
