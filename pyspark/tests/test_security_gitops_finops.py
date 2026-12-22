"""Tests for PySpark Security, GitOps, FinOps & E2E ledger reconciliation."""

from __future__ import annotations

import importlib.util
import sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LAB_DIR = ROOT / "labs" / "e2e_ledger_pipeline"

spec = importlib.util.spec_from_file_location("e2e_ledger_pipeline", LAB_DIR / "pipeline.py")
assert spec and spec.loader
mod = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = mod
spec.loader.exec_module(mod)


def test_mask_email_hides_local_part() -> None:
    assert mod.mask_email("alice.smith@bank.example") == "a***@bank.example"
    assert mod.mask_email("invalid") == "***"


def test_reconcile_ledger_detects_missing_and_exact_match() -> None:
    src = [
        mod.LedgerRow("T1", "a@example.com", Decimal("10.00"), "PAID"),
        mod.LedgerRow("T2", "b@example.com", Decimal("20.05"), "SETTLED"),
        mod.LedgerRow("T3", "c@example.com", Decimal("99.99"), "FAILED"),
    ]
    tgt_ok = [
        mod.LedgerRow("T1", "a@example.com", Decimal("10.00"), "PAID"),
        mod.LedgerRow("T2", "b@example.com", Decimal("20.05"), "SETTLED"),
    ]
    res = mod.reconcile_ledger(src, tgt_ok)
    assert res["pk_match"] is True
    assert res["variance_eur"] == Decimal("0.00")

    res_bad = mod.reconcile_ledger(src, tgt_ok[:1])
    assert res_bad["pk_match"] is False
    assert res_bad["missing_ids"] == ["T2"]


def test_spark_security_conf_enforces_zero_trust() -> None:
    good = {
        "spark.authenticate": "true",
        "spark.io.encryption.enabled": "true",
        "spark.network.crypto.enabled": "true",
        "spark.ssl.enabled": "true",
        "spark.redact.regex": "(?i)secret|token",
    }
    assert mod.validate_spark_security_conf(good) == []

    bad = {"spark.hadoop.fs.azure.account.key.acct": "should-never-exist"}
    issues = mod.validate_spark_security_conf(bad)
    assert any("account.key" in i for i in issues)
    assert any("spark.io.encryption.enabled" in i for i in issues)


def test_cluster_wave_efficiency_and_photon_breakeven() -> None:
    waves = mod.cluster_wave_efficiency(tasks=128, executors=8, cores_per_executor=8)
    assert waves["waves"] == 2.0
    assert waves["efficiency_pct"] == 100.0

    # 2.0x speedup at 1.5x hourly rate saves money
    win = mod.photon_breakeven_check(jvm_hours=2.0, jvm_hourly_usd=10.0, photon_hourly_usd=15.0, photon_speedup=2.0)
    assert win["enable_photon"] is True
    assert win["savings_usd"] == 5.0

    # 1.2x speedup at 2.0x hourly rate loses money
    lose = mod.photon_breakeven_check(jvm_hours=2.0, jvm_hourly_usd=10.0, photon_hourly_usd=20.0, photon_speedup=1.2)
    assert lose["enable_photon"] is False


def test_dabs_bundle_and_sql_reconciliation_exist() -> None:
    dabs = (LAB_DIR / "databricks.yml").read_text(encoding="utf-8")
    assert "run_as:" in dabs and "service_principal_name:" in dabs
    sql = (LAB_DIR / "sql" / "reconciliation_checks.sql").read_text(encoding="utf-8")
    assert "LEFT ANTI JOIN" in sql and "DECIMAL(18, 2)" in sql
