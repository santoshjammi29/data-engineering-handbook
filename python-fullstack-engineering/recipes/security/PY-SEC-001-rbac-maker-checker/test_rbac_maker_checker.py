"""Tests for PY-SEC-001 RBAC + Maker-Checker Engine."""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

import pytest

from .rbac_maker_checker_example import Actor, RbacMakerCheckerEngine
from .rbac_maker_checker_solution import requires_dual_checker


def test_rbac_and_maker_checker() -> None:
    data = json.loads((Path(__file__).parent / "sample_data.json").read_text(encoding="utf-8"))
    maker = Actor(data["maker"]["id"], frozenset(data["maker"]["roles"]))
    checker = Actor(data["checker"]["id"], frozenset(data["checker"]["roles"]))
    dual_actor = Actor(data["dual"]["id"], frozenset(data["dual"]["roles"]))

    engine = RbacMakerCheckerEngine()
    prop = engine.create_proposal(maker, "PROP-1", Decimal("25000.00"))

    with pytest.raises(PermissionError):
        engine.approve_proposal(maker, prop)

    prop2 = engine.create_proposal(dual_actor, "PROP-2", Decimal("1000.00"))
    with pytest.raises(PermissionError):
        engine.approve_proposal(dual_actor, prop2)

    approved = engine.approve_proposal(checker, prop)
    assert approved.status == "APPROVED"
    assert len(engine.audit_chain) == 3


def test_dual_checker_solution() -> None:
    assert requires_dual_checker(Decimal("150000.00"), ["chk_1"]) is False
    assert requires_dual_checker(Decimal("150000.00"), ["chk_1", "chk_2"]) is True
    assert requires_dual_checker(Decimal("150000.00"), ["chk_1", "chk_1"]) is False
