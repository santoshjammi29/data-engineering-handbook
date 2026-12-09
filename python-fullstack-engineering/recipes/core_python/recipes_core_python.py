"""Core Python Recipes (22 runnable production engineering recipes)."""

from __future__ import annotations

import contextlib
import csv
import functools
import io
import itertools
import json
import re
from collections import Counter, defaultdict, deque
from collections.abc import Iterator
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta
from decimal import ROUND_HALF_EVEN, Decimal
from enum import StrEnum
from pathlib import Path
from typing import Any, Protocol


def recipe_decimal_quantize_half_even() -> dict[str, Any]:
    val = Decimal("10.005").quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
    return {"rounded": str(val)}


def recipe_utc_vs_business_date() -> dict[str, Any]:
    bdate = date(2026, 3, 31)
    processed = datetime(2026, 4, 1, 0, 5, tzinfo=UTC)
    return {"business_date": bdate.isoformat(), "processed_utc": processed.isoformat()}


def recipe_frozen_dataclass_value_object() -> dict[str, Any]:
    @dataclass(frozen=True, slots=True)
    class Money:
        amount: Decimal
        currency: str

    m = Money(Decimal("42.50"), "GBP")
    return {"amount": str(m.amount), "currency": m.currency}


def recipe_str_enum_state_codes() -> dict[str, Any]:
    class TxnStatus(StrEnum):
        PENDING = "PENDING"
        SETTLED = "SETTLED"

    return {"status": str(TxnStatus.SETTLED), "is_str": isinstance(TxnStatus.SETTLED, str)}


def recipe_protocol_structural_typing() -> dict[str, Any]:
    class Scorer(Protocol):
        def score(self, value: Decimal) -> int: ...

    class SimpleScorer:
        def score(self, value: Decimal) -> int:
            return 100 if value > Decimal("1000") else 10

    s: Scorer = SimpleScorer()
    return {"score": s.score(Decimal("2500.00"))}


def recipe_generator_chunked_batching() -> dict[str, Any]:
    def chunks(items: list[int], size: int) -> Iterator[list[int]]:
        for i in range(0, len(items), size):
            yield items[i : i + size]

    batches = list(chunks(list(range(10)), 3))
    return {"batch_count": len(batches), "last_size": len(batches[-1])}


def recipe_itertools_batched_stream() -> dict[str, Any]:
    items = ["T1", "T2", "T3", "T4", "T5"]
    grouped = [list(b) for b in itertools.islice(zip(*[iter(items)] * 2, strict=False), 2)]
    return {"pairs": len(grouped)}


def recipe_defaultdict_ledger_rollup() -> dict[str, Any]:
    totals: defaultdict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
    for acct, amt in [("A1", "10.00"), ("A2", "20.00"), ("A1", "5.50")]:
        totals[acct] += Decimal(amt)
    return {"A1": str(totals["A1"]), "A2": str(totals["A2"])}


def recipe_counter_top_error_codes() -> dict[str, Any]:
    counts = Counter(["ERR_FX", "ERR_AML", "ERR_FX", "ERR_LIMIT", "ERR_FX"])
    return {"top": counts.most_common(1)[0]}


def recipe_deque_sliding_window_rate() -> dict[str, Any]:
    window: deque[int] = deque(maxlen=3)
    for ms in (10, 20, 30, 40):
        window.append(ms)
    return {"window": list(window), "avg_ms": sum(window) / len(window)}


def recipe_lru_cache_fx_lookup() -> dict[str, Any]:
    calls = 0

    @functools.lru_cache(maxsize=16)
    def lookup(pair: str) -> Decimal:
        nonlocal calls
        calls += 1
        return Decimal("1.0850") if pair == "EURUSD" else Decimal("1.0000")

    _ = lookup("EURUSD")
    val = lookup("EURUSD")
    return {"rate": str(val), "calls": calls}


def recipe_contextmanager_audit_scope() -> dict[str, Any]:
    events: list[str] = []

    @contextlib.contextmanager
    def audit_scope(name: str) -> Iterator[None]:
        events.append(f"start:{name}")
        try:
            yield
        finally:
            events.append(f"end:{name}")

    with audit_scope("reconcile"):
        events.append("work")
    return {"events": events}


def recipe_match_case_iso20022_router() -> dict[str, Any]:
    msg = {"type": "pacs.008", "amount": "500.00"}
    match msg:
        case {"type": "pacs.008", "amount": amt}:
            route = f"credit_transfer:{amt}"
        case _:
            route = "unknown"
    return {"route": route}


def recipe_pathlib_safe_join() -> dict[str, Any]:
    base = Path("/virtual/lakehouse/bronze").resolve()
    candidate = (base / "2026" / "txns.parquet").resolve()
    return {"safe": candidate.is_relative_to(base)}


def recipe_csv_dictreader_streaming() -> dict[str, Any]:
    buf = io.StringIO("id,amt\n1,12.50\n2,7.50\n")
    total = sum((Decimal(r["amt"]) for r in csv.DictReader(buf)), Decimal("0.00"))
    return {"total": str(total)}


def recipe_json_canonical_deterministic() -> dict[str, Any]:
    s1 = json.dumps({"b": 2, "a": 1}, sort_keys=True, separators=(",", ":"))
    s2 = json.dumps({"a": 1, "b": 2}, sort_keys=True, separators=(",", ":"))
    return {"identical": s1 == s2, "canonical": s1}


def recipe_regex_iban_format_check() -> dict[str, Any]:
    pat = re.compile(r"^[A-Z]{2}\d{2}[A-Z0-9]{11,30}$")
    return {"valid": bool(pat.match("GB29NWBK60161331926819")), "invalid": bool(pat.match("bad-iban"))}


def recipe_timedelta_settlement_window() -> dict[str, Any]:
    trade = date(2026, 4, 1)
    settle = trade + timedelta(days=2)
    return {"trade": trade.isoformat(), "settle_t2": settle.isoformat()}


def recipe_dataclass_default_factory() -> dict[str, Any]:
    @dataclass
    class Batch:
        items: list[str] = field(default_factory=list)

    b1, b2 = Batch(), Batch()
    b1.items.append("X")
    return {"isolated": len(b2.items) == 0}


def recipe_exception_group_handling() -> dict[str, Any]:
    errors: list[str] = []
    try:
        raise ExceptionGroup("dq_failures", [ValueError("bad_amt"), KeyError("missing_ccy")])
    except* ValueError as eg:
        errors.extend(str(e) for e in eg.exceptions)
    except* KeyError as eg:
        errors.extend(str(e) for e in eg.exceptions)
    return {"captured": len(errors)}


def recipe_functools_partial_fee_calc() -> dict[str, Any]:
    def calc(amount: Decimal, bps: Decimal) -> Decimal:
        return (amount * bps / Decimal("10000")).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)

    wire_fee = functools.partial(calc, bps=Decimal("25"))
    return {"fee": str(wire_fee(Decimal("2000.00")))}


def recipe_generator_pipeline_composition() -> dict[str, Any]:
    raw = [" 10.00 ", "-5.00", " 25.50 "]
    parsed = (Decimal(x.strip()) for x in raw)
    positive = (x for x in parsed if x > Decimal("0"))
    return {"sum": str(sum(positive, Decimal("0.00")))}
