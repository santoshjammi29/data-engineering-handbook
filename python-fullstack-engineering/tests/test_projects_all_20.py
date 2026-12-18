"""Functional verification test suite covering all 20 progressive projects."""

from __future__ import annotations

import importlib.util
import sys
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

TRACK_ROOT = Path(__file__).resolve().parents[1]
PROJECTS_DIR = TRACK_ROOT / "projects"

PROJECT_SLUGS: tuple[str, ...] = (
    "01_transaction_calculator",
    "02_file_processing_engine",
    "03_api_ingestion_framework",
    "04_customer_management_cli",
    "05_data_profiling_application",
    "06_interactive_financial_dashboard",
    "07_banking_customer_api",
    "08_account_transaction_services",
    "09_secure_administration_portal",
    "10_financial_reconciliation_engine",
    "11_metadata_driven_etl_framework",
    "12_data_quality_control_centre",
    "13_banking_lakehouse",
    "14_realtime_transaction_analytics",
    "15_databricks_management_portal",
    "16_data_lineage_metadata_portal",
    "17_dataops_release_management",
    "18_observability_recovery_platform",
    "19_governed_ai_engineering_assistant",
    "20_unified_banking_data_platform",
)


def _load_project_app(slug: str) -> Any:
    py_name = f"{slug[3:]}.py"
    app_path = PROJECTS_DIR / slug / py_name
    assert app_path.exists(), f"Missing {py_name} for {slug}"
    mod_name = f"project_app_{slug}"
    spec = importlib.util.spec_from_file_location(mod_name, app_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = module
    spec.loader.exec_module(module)
    return module


@pytest.mark.unit
@pytest.mark.parametrize("slug", PROJECT_SLUGS)
def test_project_has_readme_and_runnable_demo(slug: str) -> None:
    readme_path = PROJECTS_DIR / slug / "README.md"
    assert readme_path.exists(), f"Missing README.md for {slug}"
    readme_text = readme_path.read_text(encoding="utf-8")
    for required_heading in (
        "## Business Requirements",
        "## Architecture",
        "## Security Controls",
        "## Interview Defense Questions",
    ):
        assert required_heading in readme_text, f"{slug}/README.md missing '{required_heading}'"

    mod = _load_project_app(slug)
    result = mod.run_demo()
    assert isinstance(result, dict)
    assert result["project"] == slug


@pytest.mark.unit
def test_project_domain_invariants() -> None:
    # 01: Decimal ROUND_HALF_EVEN fee & FX
    p01 = _load_project_app("01_transaction_calculator")
    br = p01.calculate_net_settlement(Decimal("100.00"), fee_rate_bps=25)
    assert br.fee_amount == Decimal("0.25")
    assert br.net_amount == Decimal("99.75")

    # 02: File processing engine quarantines invalid synthetic rows
    p02 = _load_project_app("02_file_processing_engine")
    res02 = p02.run_demo()
    assert res02["valid_rows"] > 0

    # 03: API ingestion retries transient failure
    p03 = _load_project_app("03_api_ingestion_framework")
    res03 = p03.run_demo()
    assert res03["attempts"] == 2

    # 04: Customer CLI masks email PII
    p04 = _load_project_app("04_customer_management_cli")
    res04 = p04.run_demo()
    assert "***" in res04["sample_masked_email"]

    # 07: Customer API enforces BOLA (200 allowed, 403 denied)
    p07 = _load_project_app("07_banking_customer_api")
    res07 = p07.run_demo()
    assert res07["allowed_status"] == 200
    assert res07["bola_denied_status"] == 403

    # 08: Account ledger enforces idempotency & conservation of money
    p08 = _load_project_app("08_account_transaction_services")
    res08 = p08.run_demo()
    assert res08["first_deduplicated"] is False
    assert res08["replay_deduplicated"] is True
    assert res08["acc1_balance"] == "749.75"
    assert res08["acc2_balance"] == "750.25"

    # 09: Maker-Checker blocks self-approval & audit hash chain is valid
    p09 = _load_project_app("09_secure_administration_portal")
    res09 = p09.run_demo()
    assert res09["self_approval_blocked"] is True
    assert res09["distinct_checker_outcome"] == "APPROVED"
    assert res09["audit_chain_valid"] is True

    # 10: Reconciliation detects penny breaks
    p10 = _load_project_app("10_financial_reconciliation_engine")
    res10 = p10.run_demo()
    assert res10["matched_status"] == "MATCHED"
    assert res10["broken_status"] == "BREAK_DETECTED"
    assert res10["broken_variance"] == "0.05"

    # 13: Banking Lakehouse runs Polars + DuckDB Medallion
    p13 = _load_project_app("13_banking_lakehouse")
    res13 = p13.run_demo()
    assert res13["bronze_rows"] > 0
    assert res13["silver_rows"] > 0

    # 16: Lineage impact analysis traverses downstream DAG
    p16 = _load_project_app("16_data_lineage_metadata_portal")
    res16 = p16.run_demo()
    assert "gold.regulatory_reconciliation" in res16["downstream_impacted"]

    # 19: Governed AI redacts PII and blocks prompt injection
    p19 = _load_project_app("19_governed_ai_engineering_assistant")
    res19 = p19.run_demo()
    assert res19["safe_allowed"] is True
    assert "[REDACTED_EMAIL]" in res19["safe_redacted_prompt"]
    assert res19["injection_blocked"] is True

    # 20: Unified Banking Data Platform wires all 20 modules
    p20 = _load_project_app("20_unified_banking_data_platform")
    res20 = p20.run_demo()
    assert res20["module_count"] == 20
    assert res20["audit_chain_valid"] is True
