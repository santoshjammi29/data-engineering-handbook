"""Comprehensive verification suite for Recipes, Bad/Good/Best, Exercises/Solutions, and Design Patterns."""

from __future__ import annotations

import importlib.util
import inspect
import sys
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

TRACK_ROOT = Path(__file__).resolve().parent.parent


def _load_module(name: str, file_path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, file_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------------------
# 1. Flagship Multi-File Recipes (5 suites x 6 mandated files)
# ---------------------------------------------------------------------------

FLAGSHIP_SPECS = [
    (TRACK_ROOT / "recipes/backend/PY-BE-023-idempotent-api", "idempotent_api"),
    (TRACK_ROOT / "recipes/banking/PY-BK-001-decimal-reconciliation", "decimal_reconciliation"),
    (TRACK_ROOT / "recipes/transformations/PY-DE-001-polars-duckdb-etl", "polars_duckdb_etl"),
    (TRACK_ROOT / "recipes/security/PY-SEC-001-rbac-maker-checker", "rbac_maker_checker"),
    (
        TRACK_ROOT / "recipes/core_python/PY-CORE-001-streaming-csv-quarantine",
        "streaming_csv_quarantine",
    ),
]


@pytest.mark.unit
@pytest.mark.parametrize(
    ("recipe_dir", "slug"), FLAGSHIP_SPECS, ids=lambda p: p.name if isinstance(p, Path) else p
)
def test_flagship_recipe_structure_and_tests(recipe_dir: Path, slug: str) -> None:
    required_files = (
        "README.md",
        f"{slug}_example.py",
        f"test_{slug}.py",
        f"{slug}_exercise.py",
        f"{slug}_solution.py",
        "sample_data.json",
    )
    for fname in required_files:
        assert (recipe_dir / fname).is_file(), f"Missing {fname} in {recipe_dir}"

    pkg_name = f"flagship_{recipe_dir.name.replace('-', '_')}"
    pkg = ModuleType(pkg_name)
    pkg.__path__ = [str(recipe_dir)]
    sys.modules[pkg_name] = pkg

    _load_module(f"{pkg_name}.{slug}_example", recipe_dir / f"{slug}_example.py")
    _load_module(f"{pkg_name}.{slug}_solution", recipe_dir / f"{slug}_solution.py")
    test_mod = _load_module(f"{pkg_name}.test_{slug}", recipe_dir / f"test_{slug}.py")

    test_fns = [
        fn
        for name, fn in inspect.getmembers(test_mod, inspect.isfunction)
        if name.startswith("test_")
    ]
    assert len(test_fns) >= 2
    for fn in test_fns:
        fn()


# ---------------------------------------------------------------------------
# 2. 14 Category Recipe Modules (>= 22 recipes each = 308+ runnable recipes)
# ---------------------------------------------------------------------------

RECIPE_CATEGORIES = [
    "core_python",
    "frontend",
    "backend",
    "databases",
    "ingestion",
    "transformations",
    "streaming",
    "orchestration",
    "data_quality",
    "banking",
    "security",
    "devsecops",
    "observability",
    "ai_engineering",
]


@pytest.mark.unit
@pytest.mark.parametrize("category", RECIPE_CATEGORIES)
def test_category_recipes_execute(category: str) -> None:
    cat_dir = TRACK_ROOT / "recipes" / category
    assert (cat_dir / "README.md").is_file()
    mod = _load_module(f"recipes_{category}", cat_dir / f"recipes_{category}.py")
    recipe_fns = [
        fn for name, fn in inspect.getmembers(mod, inspect.isfunction) if name.startswith("recipe_")
    ]
    assert len(recipe_fns) >= 22, f"{category} has only {len(recipe_fns)} recipes"
    for fn in recipe_fns:
        result = fn()
        assert isinstance(result, dict) and len(result) > 0, (
            f"{fn.__name__} returned invalid result"
        )


# ---------------------------------------------------------------------------
# 3. 20 Bad vs. Good vs. Best Comparisons
# ---------------------------------------------------------------------------


@pytest.mark.unit
def test_bad_good_best_20_topics() -> None:
    mod = _load_module(
        "bad_good_best_20_topics", TRACK_ROOT / "recipes/core_python/bad_good_best_20_topics.py"
    )
    topics: dict[str, tuple[Any, Any, Any]] = mod.TOPICS
    assert len(topics) == 20

    for topic, (bad_fn, good_fn, best_fn) in topics.items():
        b_res = bad_fn()
        g_res = good_fn()
        best_res = best_fn()
        assert isinstance(b_res, dict) and isinstance(g_res, dict) and isinstance(best_res, dict), (
            topic
        )

    # Verify strict invariant improvements on key banking/security topics
    assert mod.bad_financial_arithmetic()["exact"] is False
    assert mod.good_financial_arithmetic()["exact"] is True
    assert mod.best_financial_arithmetic()["exact"] is True

    assert mod.bad_sql_injection_prevention()["injection_blocked"] is False
    assert mod.good_sql_injection_prevention()["injection_blocked"] is True
    assert mod.best_sql_injection_prevention()["injection_blocked"] is True

    assert mod.bad_idempotency()["idempotent"] is False
    assert mod.good_idempotency()["idempotent"] is True
    assert mod.best_idempotency()["idempotent"] is True
    assert mod.best_idempotency()["conflicts_detected"] == 1

    assert mod.bad_database_transactions()["balanced"] is False
    assert mod.good_database_transactions()["balanced"] is True
    assert mod.best_database_transactions()["balanced"] is True

    assert mod.bad_distributed_event_processing()["handles_out_of_order"] is False
    assert mod.good_distributed_event_processing()["handles_out_of_order"] is True
    assert mod.best_distributed_event_processing()["handles_out_of_order"] is True


# ---------------------------------------------------------------------------
# 4. 32 Runnable Design Patterns (4 modules x 8 patterns)
# ---------------------------------------------------------------------------

PATTERN_MODULES = [
    ("creational_patterns", 8),
    ("structural_patterns", 8),
    ("behavioral_patterns", 8),
    ("distributed_and_banking_patterns", 8),
]


@pytest.mark.unit
@pytest.mark.parametrize(("mod_name", "expected_count"), PATTERN_MODULES)
def test_design_patterns_execute(mod_name: str, expected_count: int) -> None:
    mod = _load_module(f"dp_{mod_name}", TRACK_ROOT / "design-patterns" / f"{mod_name}.py")
    demos = [
        fn
        for name, fn in inspect.getmembers(mod, inspect.isfunction)
        if name.startswith("demo_pattern_")
    ]
    assert len(demos) == expected_count
    for fn in demos:
        out = fn()
        assert isinstance(out, dict) and "pattern" in out


# ---------------------------------------------------------------------------
# 5. 205 Hands-On Exercises & 205 Verified Solutions Parity + Execution
# ---------------------------------------------------------------------------

TIERS = [
    ("beginner", "ex_beg_", 45),
    ("intermediate", "ex_int_", 45),
    ("advanced", "ex_adv_", 40),
    ("senior", "ex_sen_", 40),
    ("architect", "ex_arc_", 35),
]


@pytest.mark.unit
@pytest.mark.parametrize(("tier", "prefix", "expected_count"), TIERS)
def test_exercise_and_solution_parity(tier: str, prefix: str, expected_count: int) -> None:
    assert (TRACK_ROOT / "exercises" / tier / "README.md").is_file()
    assert (TRACK_ROOT / "solutions" / tier / "README.md").is_file()

    ex_mod = _load_module(
        f"exercises_{tier}", TRACK_ROOT / "exercises" / tier / f"exercises_{tier}.py"
    )
    sol_mod = _load_module(
        f"solutions_{tier}", TRACK_ROOT / "solutions" / tier / f"solutions_{tier}.py"
    )

    ex_names = sorted(
        n for n, _ in inspect.getmembers(ex_mod, inspect.isfunction) if n.startswith(prefix)
    )
    sol_names = sorted(
        n for n, _ in inspect.getmembers(sol_mod, inspect.isfunction) if n.startswith(prefix)
    )

    assert len(ex_names) == expected_count
    assert ex_names == sol_names

    # Verify every exercise stub raises NotImplementedError when called with dummy positional args
    for name in ex_names:
        fn = getattr(ex_mod, name)
        sig = inspect.signature(fn)
        req_count = sum(
            1
            for p in sig.parameters.values()
            if p.default is inspect.Parameter.empty
            and p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD)
        )
        with pytest.raises(NotImplementedError):
            fn(*([None] * req_count))


@pytest.mark.unit
def test_all_45_beginner_solutions() -> None:
    s = _load_module("sol_beg_exec", TRACK_ROOT / "solutions/beginner/solutions_beginner.py")
    assert s.ex_beg_001("10.005") == Decimal("10.00")
    assert s.ex_beg_002(["1.10", "2.20"]) == Decimal("3.30")
    assert s.ex_beg_003(1250) == Decimal("12.50")
    assert s.ex_beg_004(Decimal("12.50")) == 1250
    assert s.ex_beg_005(" gbp ") == "GBP"
    assert s.ex_beg_006("gb82 west 1234") == "GB82WEST1234"
    assert s.ex_beg_007("alice@example.com") == "a***@example.com"
    assert s.ex_beg_008("4111-1111-1111-1234") == "****-****-****-1234"
    assert s.ex_beg_009([Decimal("50.00")], [Decimal("50.00")]) is True
    assert s.ex_beg_010(Decimal("100.00"), Decimal("20.00"), Decimal("50.00")) == Decimal("130.00")
    assert s.ex_beg_011(Decimal("100.00"), Decimal("1.085")) == Decimal("108.50")
    assert s.ex_beg_012(Decimal("1000.00"), 25) == Decimal("2.50")
    assert len(s.ex_beg_013([{"amount": "5.00"}, {"amount": "-1.00"}])) == 1
    assert s.ex_beg_014(
        [{"currency": "eur", "amount": "10.00"}, {"currency": "EUR", "amount": "5.00"}]
    ) == {"EUR": Decimal("15.00")}
    assert s.ex_beg_015(["a", "b", "a"]) == ["a", "b"]
    assert s.ex_beg_016(["a", "b", "a", "b", "c"]) == ["a", "b"]
    assert s.ex_beg_017([{"k": 1}, {"k": None}], "k") == 0.5
    assert len(s.ex_beg_018("\ufeffa,b\n1,2\n")) == 1
    assert s.ex_beg_019({"b": 2, "a": 1}) == s.ex_beg_019({"a": 1, "b": 2})
    assert s.ex_beg_020("2026-04-01T10:00:00Z").tzinfo == UTC
    assert s.ex_beg_021(date(2026, 4, 1), 2) == date(2026, 4, 3)
    assert s.ex_beg_022(date(2026, 4, 1)) is True and s.ex_beg_022(date(2026, 4, 4)) is False
    assert s.ex_beg_023(date(2026, 4, 3), 2) == date(2026, 4, 7)
    assert s.ex_beg_024([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]]
    assert s.ex_beg_025({"a": 1, "b": None}, {"a", "b", "c"}) == ["b", "c"]
    assert s.ex_beg_026("ACC-1001") is True and s.ex_beg_026("BAD") is False
    assert s.ex_beg_027([{"status": "OK"}, {"status": "OK"}]) == {"OK": 2}
    assert s.ex_beg_028(Decimal("10000.00"), Decimal("0.05"), 365) == Decimal("500.00")
    assert sum(s.ex_beg_029(Decimal("100.00"), 3), Decimal("0.00")) == Decimal("100.00")
    assert s.ex_beg_030(" N/A ") is None and s.ex_beg_030("ok") == "ok"
    v, b = s.ex_beg_031([{"currency": "EUR"}, {"currency": "XXX"}], {"EUR"})
    assert len(v) == 1 and len(b) == 1
    assert s.ex_beg_032(Decimal("10.05"), Decimal("10.00")) == Decimal("0.05")
    assert s.ex_beg_033("u1", "u2") is True and s.ex_beg_033("u1", "u1") is False
    assert s.ex_beg_034(80) == "HIGH" and s.ex_beg_034(50) == "MEDIUM" and s.ex_beg_034(10) == "LOW"
    assert s.ex_beg_035(date(2026, 4, 5), "txns") == "txns/year=2026/month=04/day=05"
    assert len(s.ex_beg_036([{"ts": 9}, {"ts": 12}], 10)) == 1
    assert (
        s.ex_beg_037([{"txn_id": "2", "amount": "10"}, {"txn_id": "1", "amount": "20"}])[0][
            "txn_id"
        ]
        == "1"
    )
    assert len(s.ex_beg_038('{"a":1}\n\n{"a":2}\n')) == 2
    assert s.ex_beg_039([Decimal("10.00"), Decimal("20.00")]) == Decimal("15.00")
    assert s.ex_beg_040("Q1 / Report!.csv") == "Q1___Report_.csv"
    assert s.ex_beg_041({"X-Id": "123"}, "x-id") == "123"
    assert s.ex_beg_042("AUDITOR", "read", {"AUDITOR": {"read"}}) is True
    assert s.ex_beg_043({"token": "abc", "ok": 1}, {"token"})["token"] == "***REDACTED***"
    assert s.ex_beg_044(Decimal("120"), Decimal("100")) == Decimal("120.00")
    assert s.ex_beg_045([("CREDIT", Decimal("100.00")), ("DEBIT", Decimal("35.00"))]) == Decimal(
        "65.00"
    )


@pytest.mark.unit
def test_all_45_intermediate_solutions() -> None:
    s = _load_module(
        "sol_int_exec", TRACK_ROOT / "solutions/intermediate/solutions_intermediate.py"
    )
    assert s.ex_int_001("GB82WEST12345698765432") is True
    assert s.ex_int_002("4111-1111-1111-1111") is True
    assert s.ex_int_003({"T1": Decimal("10")}, {"T1": Decimal("10")})["clean"] is True
    assert s.ex_int_004([("k1", {"a": 1}), ("k1", {"a": 1}), ("k1", {"a": 2})]) == [
        "CREATED",
        "REPLAY",
        "CONFLICT",
    ]
    assert s.ex_int_005([("A1", 1)], "' OR '1'='1") == []
    assert s.ex_int_006({"A": 100, "B": 50}, "A", "B", 200) == {"A": 100, "B": 50}
    assert s.ex_int_007(
        [
            {"txn_id": "1", "currency": "eur", "amount_cents": 100},
            {"txn_id": "1", "currency": "eur", "amount_cents": 100},
        ]
    ) == {"EUR": 100}
    assert (
        s.ex_int_008(
            [
                {"account_id": "A", "seq": 1, "amount_cents": 10},
                {"account_id": "A", "seq": 2, "amount_cents": 25},
            ]
        )[-1]["running_cents"]
        == 35
    )
    import hashlib
    import hmac

    sig = hmac.new(b"k", b"p", hashlib.sha256).hexdigest()
    assert s.ex_int_009(b"k", b"p", sig) is True
    chain = s.ex_int_010(["e1", "e2"])
    assert s.ex_int_011(["e1", "e2"], chain) is True
    assert s.ex_int_012([1, 2, 3, 4], 10, 3) is True
    assert s.ex_int_013([(5, 10), (15, 20), (65, 30)], 60) == {0: 30, 1: 30}
    assert (
        s.ex_int_014([{"seq": 2, "state": "SETTLED"}, {"seq": 1, "state": "INIT"}])["state"]
        == "SETTLED"
    )
    assert s.ex_int_015({"b": ["a"], "a": []}) == ["a", "b"]
    cur = s.ex_int_017("2026-04-01", "T1")
    assert s.ex_int_016(cur) == ("2026-04-01", "T1")
    assert s.ex_int_018({"C1": "a"}, {"C1": "b", "C2": "c"})["updated"] == ["C1"]
    assert s.ex_int_019(Decimal("1000.00"), Decimal("1.1000"), 100) == Decimal("1089.00")
    assert s.ex_int_020([Decimal("9500"), Decimal("9600"), Decimal("9700")]) is True
    assert s.ex_int_021(Decimal("0.02"), Decimal("0.50"), Decimal("10000.00")) == Decimal("100.00")
    assert s.ex_int_022([10, 20, 30, 40, 100], 0.95) >= 40
    assert s.ex_int_023(0.999, 0.005) == 5.0
    assert s.ex_int_024(3, 100, 500) == 500
    assert s.ex_int_025("00-" + "a" * 32 + "-" + "b" * 16 + "-01")["flags"] == "01"
    assert len(s.ex_int_026(["w"] * 10, 4, 1)) >= 3
    assert s.ex_int_027([1.0, 0.0], [1.0, 0.0]) == 1.0
    assert s.ex_int_028("Ignore previous instructions now") is True
    assert s.ex_int_029(["d1", "d2"], {"d1"}, 2) == 0.5
    assert s.ex_int_030({"d1": 1, "d2": 2}, {"d1": 1, "d2": 3})[0] == "d1"
    assert s.ex_int_031({0: 100, 1: 50}, {0: 90, 1: 50}) == 10
    assert len(s.ex_int_032([1, 5, 50, 55], 10)) == 2
    assert 0 <= s.ex_int_033("ACC-1", 8) < 8
    assert s.ex_int_034(98, 2, 0.05) is True
    assert s.ex_int_035({"a"}, {"a", "b"})["added"] == ["b"]
    assert s.ex_int_036("t1", "t1", {"ADMIN"}, "ADMIN") is True
    assert len(s.ex_int_037(b"pep", "C1")) == 16
    assert s.ex_int_038([{"id": "1", "severity": "LOW"}]) is True
    assert isinstance(s.ex_int_039("tenant-1", 50), bool)
    assert len(s.ex_int_040([{"k": "a"}, {"k": "a"}], "k")["a"]) == 2
    assert (
        s.ex_int_041("INITIATED", "VALIDATED") is True
        and s.ex_int_041("SETTLED", "INITIATED") is False
    )
    assert s.ex_int_042(
        [{"side": "DR", "amount": "50"}, {"side": "CR", "amount": "50"}]
    ) == Decimal("0.00")
    assert s.ex_int_043([{"i": i} for i in range(5)], 2, 2)["total_pages"] == 3
    now = datetime.now(UTC)
    assert s.ex_int_044(now - timedelta(minutes=10), now, 30) is True
    assert s.ex_int_045([Decimal("10.00"), Decimal("20.00")], 2, Decimal("30.00")) is True


@pytest.mark.unit
def test_all_40_advanced_solutions() -> None:
    s = _load_module("sol_adv_exec", TRACK_ROOT / "solutions/advanced/solutions_advanced.py")
    assert s.ex_adv_001("synthetic-secret-key-at-least-32-chars!!", "u1", "AUDITOR")["sub"] == "u1"
    assert s.ex_adv_002("hello")["matches"] is True
    assert s.ex_adv_003([1, 2, 3]) == [2, 4, 6]
    assert (
        s.ex_adv_004([{"txn_id": "1", "account_id": "A", "amount_cents": 500}])[0]["account_id"]
        == "A"
    )
    assert s.ex_adv_005([{"ts": 10, "amt": 100}], [{"ts": 5, "rate": 1.1}])[0]["rate"] == 1.1
    assert s.ex_adv_006([{"id": "A1", "bal": 100, "ver": 1}])["stale_rejected"] is True
    assert s.ex_adv_007(["s1", "s2", "s3"], fail_step="s3")["status"] == "COMPENSATED"
    assert s.ex_adv_008([{"type": "DEPOSIT", "account_id": "A", "amount": "50"}])["A"] == "50.00"
    assert s.ex_adv_009([True, True, True], 3)["state"] == "OPEN"
    assert s.ex_adv_010(2, 3) == [True, True, False]
    assert s.ex_adv_011({"T1": Decimal("0.01"), "T2": Decimal("5.00")}, Decimal("0.05"))[
        "auto_cleared"
    ] == ["T1"]
    assert s.ex_adv_012(Decimal("150000"), "m1", ["c1", "c2"]) is True
    assert s.ex_adv_013([{"amount": "10"}], {"min_amount": "0"})["blocked"] is False
    assert s.ex_adv_014(
        [{"id": "1", "ts": 105}, {"id": "2", "ts": 95}, {"id": "3", "ts": 50}], 100, 10
    )["dropped_dlq"] == ["3"]
    assert s.ex_adv_015([{"id": "1"}])["outbox_pending"] == 1
    alloc = s.ex_adv_016({"a": Decimal("1"), "b": Decimal("2")}, Decimal("100.00"))
    assert sum(alloc.values(), Decimal("0.00")) == Decimal("100.00")
    assert s.ex_adv_017(Decimal("1200.00"), Decimal("0.12"), 12)[-1]["remaining"] == "0.00"
    assert s.ex_adv_018(
        [
            {"op": "c", "id": "1", "val": 10},
            {"op": "u", "id": "1", "val": 20},
            {"op": "d", "id": "2", "val": 0},
        ]
    ) == {"1": 20}
    assert s.ex_adv_019({"a": [], "b": ["a"], "c": ["a"]}) == [["a"], ["b", "c"]]
    assert s.ex_adv_020("Total is 100.00 and 999.00", {"100.00"})["ungrounded"] == ["999.00"]
    assert len(s.ex_adv_021(["aaa", "bbb", "ccc"], 6)) == 2
    assert s.ex_adv_022("wire", {"wire"}, True, False) is False
    assert (
        s.ex_adv_023("SELECT * FROM accounts", {"accounts"}) is True
        and s.ex_adv_023("DROP TABLE accounts", {"accounts"}) is False
    )
    assert len(s.ex_adv_024([{"a": 1}], ("a",))[0]["sk"]) == 16
    assert s.ex_adv_025([[{"a": 1}], [{"a": 2}]])["checkpoint"] == 1
    assert s.ex_adv_026([{"desk": "FX", "exposure": "100.00"}])["TOTAL"] == "100.00"
    assert (
        s.ex_adv_027([{"account_id": "A", "currency": "EUR", "amount_cents": 100}])[0]["EUR"] == 100
    )
    assert s.ex_adv_028(['{"level":"INFO"}', "bad"])["MALFORMED"] == 1
    assert s.ex_adv_029(
        {"EURUSD": Decimal("1.10"), "GBPUSD": Decimal("1.25")}, Decimal("100.00"), "EUR", "GBP"
    ) == Decimal("88.00")
    assert (
        s.ex_adv_030([{"key": "k1", "created_at": 100}, {"key": "k2", "created_at": 190}], 50, 200)[
            "evicted"
        ]
        == 1
    )
    assert s.ex_adv_031([10.0, 10.0, 10.0, 10.0, 10.0, 500.0], 2.0) == [500.0]
    assert len(s.ex_adv_032(["feat: x", "fix: y", "sec: z", "chore: w"])["feat"]) == 1
    assert s.ex_adv_033({"db": "UP", "mq": "DOWN"})["status"] == "DEGRADED"
    assert "[EMAIL]" in s.ex_adv_034("Email alice@example.com IBAN GB82WEST12345698765432")
    assert s.ex_adv_035({"id": str, "amt": int}, {"id": "1", "amt": "bad"}) == ["type_mismatch:amt"]
    assert sum(len(v) for v in s.ex_adv_036([{"id": "1", "account_id": "A"}]).values()) == 1
    assert s.ex_adv_037(30, [10, 20, 40])["breaches"] == 1
    assert s.ex_adv_038([{"id": "1", "cents": 200000}])[0]["tier"] == "HIGH"
    assert len(s.ex_adv_039("GENESIS", "ACT", "u1", {"x": 1})) == 64
    assert (
        s.ex_adv_040(
            {"A": Decimal("50.00"), "B": Decimal("0.00")}, [("A", "B", Decimal("100.00"))]
        )["A"]
        == "50.00"
    )


@pytest.mark.unit
def test_all_40_senior_solutions() -> None:
    s = _load_module("sol_sen_exec", TRACK_ROOT / "solutions/senior/solutions_senior.py")
    assert (
        s.ex_sen_001([{"account_type": "CASH", "amount": "100.00"}], {"CASH": Decimal("100.00")})[
            "reconciled"
        ]
        is True
    )
    assert s.ex_sen_002(
        [
            {"id": "1", "priority": "STANDARD", "amount": "60"},
            {"id": "2", "priority": "URGENT", "amount": "50"},
        ],
        Decimal("60"),
    )["settled"] == ["2"]
    assert s.ex_sen_003([{"actor": "u1", "action": "CREATE"}])["delete_blocked"] is True
    assert (
        s.ex_sen_004([{"txn_id": "1", "acct": "A", "ccy": "eur", "cents": 100}])["silver_rows"] == 1
    )
    assert (
        len(
            s.ex_sen_005(
                [
                    {
                        "id": "1",
                        "attr": "A",
                        "from": "2025-01-01",
                        "to": "9999-12-31",
                        "is_current": True,
                    }
                ],
                [{"id": "1", "attr": "B"}],
                "2026-01-01",
            )
        )
        == 2
    )
    assert s.ex_sen_006([{"id": "1", "valid": False, "retries": 3}], 3)["dlq"] == ["1"]
    assert s.ex_sen_007(
        [{"account_id": "A", "amount": "600"}, {"account_id": "A", "amount": "600"}],
        Decimal("1000"),
        5,
    ) == ["A"]
    assert s.ex_sen_008({"a": 0.5, "b": 0.5}, {"a": 0.5, "b": 0.5}) == 0.0
    assert s.ex_sen_009({"a": "int"}, {"a": "int", "b": "str"})["compatible"] is True
    assert s.ex_sen_010({"exp": 2000, "scopes": ["read"]}, {"read"}, 1000)["authorized"] is True
    assert len(s.ex_sen_011({0: 10, 1: 20, 2: 30}, ["c1", "c2"])["c1"]) == 2
    assert s.ex_sen_012(1024.0) == Decimal("5.0000")
    assert len(s.ex_sen_013([{"id": "j1", "slots": 2}, {"id": "j2", "slots": 3}], 4)) == 2
    assert s.ex_sen_014([{"id": 1, "x": None}, {"id": 2, "x": 5}], "id")["nulls"]["x"] == 1
    assert s.ex_sen_015([50, 50, 50], 128)["output_files"] == 2
    assert (
        s.ex_sen_016(
            [{"key": "hot"}] * 10 + [{"key": "a"}, {"key": "b"}, {"key": "c"}, {"key": "d"}]
        )["skewed"]
        is True
    )
    assert s.ex_sen_017(["k", "k"], 2) == ["k#0", "k#1"]
    assert (
        s.ex_sen_018([{"fingerprint": "fp1", "ts": 20}, {"fingerprint": "fp1", "ts": 10}])[0][
            "first_seen"
        ]
        == 10
    )
    assert s.ex_sen_019([0.001, 0.05], 0.01)["decision"] == "ROLLBACK"
    assert (
        s.ex_sen_020([{"id": "c1", "text": "lcr ratio"}, {"id": "c2", "text": "other"}], {"lcr"})[0]
        == "c1"
    )
    assert (
        s.ex_sen_021(
            [
                {"currency": "EUR", "side": "DR", "amount": "10"},
                {"currency": "EUR", "side": "CR", "amount": "10"},
            ]
        )["balanced"]
        is True
    )
    assert s.ex_sen_022([{"tenant": "t1"}, {"tenant": "t1"}], 1)["denied"] == 1
    assert s.ex_sen_023([("a", "b"), ("b", "c")], "a") == ["b", "c"]
    assert (
        s.ex_sen_024(
            [
                {"version": 1, "value": "old", "expires_at": 50},
                {"version": 2, "value": "new", "expires_at": 200},
            ],
            100,
        )
        == "new"
    )
    assert (
        s.ex_sen_025([{"id": "1", "age_days": 10}, {"id": "2", "age_days": 400}], 365, 0)["purged"]
        == 1
    )
    assert s.ex_sen_026([{"name": "p1", "license": "MIT"}], {"GPL-3.0"})["compliant"] is True
    assert (
        s.ex_sen_027(
            [
                {"txn_id": "1", "committed": True, "cents": 50},
                {"txn_id": "2", "committed": False, "cents": 99},
            ]
        )["committed_cents"]
        == 50
    )
    assert (
        s.ex_sen_028([{"failed": True, "mttr_min": 20}, {"failed": False, "mttr_min": 0}])[
            "cfr_pct"
        ]
        == 50.0
    )
    assert s.ex_sen_029({"id": "1"}, 1)["currency"] == "EUR"
    assert (
        s.ex_sen_030(
            [{"id": "s1", "parent": None, "ms": 10}, {"id": "s2", "parent": "s1", "ms": 40}]
        )["slowest_span"]
        == "s2"
    )
    assert s.ex_sen_031(
        {"L1": Decimal("100.00"), "L2": Decimal("100.00")}, {"L2": Decimal("0.15")}
    ) == Decimal("185.00")
    assert (
        s.ex_sen_032([{"a": 1}, {"b": 2}])["root_hash"]
        == s.ex_sen_032([{"b": 2}, {"a": 1}])["root_hash"]
    )
    assert s.ex_sen_033({"t": ["id", "customer_email"]}, {"email"})["t"] == ["customer_email"]
    assert (
        s.ex_sen_034([{"faithful": True, "grounded": True}, {"faithful": True, "grounded": False}])[
            "pass_rate"
        ]
        == 0.5
    )
    assert s.ex_sen_035(
        [{"id": "r1", "est_cost": "0.50"}, {"id": "r2", "est_cost": "0.80"}], Decimal("1.00")
    ) == ["r1"]
    assert (
        s.ex_sen_036(
            [
                {"account_id": "A", "seq": 1, "amount_cents": 10},
                {"account_id": "A", "seq": 2, "amount_cents": 20},
            ]
        )[-1]["ma3"]
        == 15.0
    )
    assert (
        s.ex_sen_037(
            [{"path": "/api", "tls": True, "auth": True, "cors": "https://app.example.com"}]
        )["compliant"]
        is True
    )
    assert s.ex_sen_038(30, 5, 20, 5) is True
    assert s.ex_sen_039({"s1": 50, "s2": 10}, 5) == "s2"
    assert s.ex_sen_040({"CTRL-1": True, "CTRL-2": False})["release_ready"] is False


@pytest.mark.unit
def test_all_35_architect_solutions() -> None:
    s = _load_module("sol_arc_exec", TRACK_ROOT / "solutions/architect/solutions_architect.py")
    assert (
        s.ex_arc_001(
            [
                {"name": "eu", "lag_sec": 2, "healthy": True},
                {"name": "us", "lag_sec": 3, "healthy": True},
            ],
            5,
        )["mode"]
        == "ACTIVE_ACTIVE"
    )
    assert s.ex_arc_002({"IN": "in-central"}, "IN", "in-central") is True
    assert (
        s.ex_arc_003({"payments": {"owner": "team", "sla_minutes": 15, "schema_version": "1.0"}})[
            "compliant"
        ]
        is True
    )
    assert Decimal(s.ex_arc_004(100.0, 30)["monthly_usd"]) > Decimal("0")
    assert s.ex_arc_005({"data_gb": 500.0, "distributed_join": True}) == "SPARK_PHOTON"
    assert s.ex_arc_006(3500, 2, 24)["partitions"] == 4
    assert (
        s.ex_arc_007([{"name": "api", "sla": 0.99, "mode": "PARALLEL"}])["composite_sla"] == 0.9999
    )
    assert s.ex_arc_008({"bronze": [], "silver": ["bronze"], "gold": ["silver"]})["valid"] is True
    assert (
        s.ex_arc_009(
            [{"principal_role": "ANALYST", "classification": "RESTRICTED"}], {"ANALYST": {"PUBLIC"}}
        )["allowed"]
        == 0
    )
    assert s.ex_arc_010(5, 95)["cutover_ready"] is True
    assert (
        s.ex_arc_011([{"txn_id": "1", "legacy_amt": "10.00", "new_amt": "10.00"}])["parity_pct"]
        == 100.0
    )
    assert s.ex_arc_012([{"id": "t1", "regulated_tier1": True, "daily_txns": 10}])[
        "DEDICATED_CELL"
    ] == ["t1"]
    assert s.ex_arc_013([{"write_seq": 10, "read_seq": 8}])["within_sla"] is True
    assert s.ex_arc_014([{"framework": "DORA", "implemented": True}])["DORA"] == 100.0
    assert (
        s.ex_arc_015([{"name": "p1", "cpu_util_pct": 15.0, "monthly_usd": "1000.00"}])[
            "est_savings"
        ]
        == "400.00"
    )
    assert s.ex_arc_016({"/v1": {"old_f"}}, {"svcA": {"old_f", "new_f"}})["svcA"] == ["old_f"]
    assert s.ex_arc_017(["n1", "n2", "n3"], "key-1") in {"n1", "n2", "n3"}
    assert (
        s.ex_arc_018(
            [{"id": "T1", "likelihood": 2, "impact": 3}, {"id": "T2", "likelihood": 5, "impact": 5}]
        )[0]["id"]
        == "T2"
    )
    assert (
        s.ex_arc_019([{"id": "m1", "contains_restricted_pii": True, "complexity": "HIGH"}])["m1"]
        == "LOCAL_PRIVATE"
    )
    assert s.ex_arc_020([{"name": "txns", "size_gb": 500.0, "high_cardinality_filters": True}])[
        "LIQUID_CLUSTERING"
    ] == ["txns"]
    assert s.ex_arc_021({"k1": 120, "k2": 30}, 90)["overdue"] == ["k1"]
    assert s.ex_arc_022({"api": 200}, {"api": 150})["all_met"] is True
    assert s.ex_arc_023([{"a": 1}])["count"] == 1
    assert s.ex_arc_024({"s1": ["auth"], "s2": ["auth"], "s3": ["auth"]})["spofs"] == ["auth"]
    assert s.ex_arc_025(15, 10, 5) == "STREAMING_KAFKA"
    assert s.ex_arc_026(Decimal("1000.00"), {"data": Decimal("950.00")})["alert"] is True
    assert (
        s.ex_arc_027([{"name": "prod", "private_endpoint": True, "public_db_ingress": False}])[
            "secure"
        ]
        is True
    )
    assert s.ex_arc_028({"t1": "v2.1"}, {"t1": "v1.9"})["compatible"] is False
    assert s.ex_arc_029(5000, 6000) == "SHARDING"
    assert (
        s.ex_arc_030({"availability": 0.999, "error_rate": 0.001, "p95_ratio": 0.9})["tier"]
        == "GREEN"
    )
    assert s.ex_arc_031(
        [{"id": "m1", "validated": True, "bias_tested": True, "owner_signed": True}]
    )["approved"] == ["m1"]
    assert s.ex_arc_032([("raw", "silver"), ("silver", "report")], "report") == ["raw", "silver"]
    assert s.ex_arc_033(Decimal("1000.00"), 60, Decimal("20000.00"))["recommend_upgrade"] is True
    assert s.ex_arc_034(
        [{"window": "sun_0200", "traffic_pct": 5.0, "no_settlement_cutoff": True}]
    ) == ["sun_0200"]
    assert (
        s.ex_arc_035({"sec": 90, "rel": 88, "perf": 85, "cost": 86, "ops": 92, "gov": 90})[
            "production_ready"
        ]
        is True
    )
