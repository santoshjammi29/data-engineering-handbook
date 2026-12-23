"""Tests for PBIP/TMDL semantic model rules, Fabric OneLake/CU smoothing, and Power BI VertiPaq/DAX labs."""

from __future__ import annotations

import sys
from pathlib import Path

AZURE_REF_ROOT = Path(__file__).resolve().parent.parent
TMDL_ROOT = AZURE_REF_ROOT / "labs" / "powerbi_pbip_tmdl"
FABRIC_LAB_ROOT = AZURE_REF_ROOT / "labs" / "fabric_onelake_shortcuts_cu_lab"
VERTIPAQ_LAB_ROOT = AZURE_REF_ROOT / "labs" / "powerbi_vertipaq_dax_lab"

for lab_dir in (FABRIC_LAB_ROOT, VERTIPAQ_LAB_ROOT):
    if str(lab_dir) not in sys.path:
        sys.path.insert(0, str(lab_dir))

from verify_fabric_onelake import (  # noqa: E402
    evaluate_cu_smoothing_debt,
    evaluate_direct_lake_guardrails,
    validate_shortcut_binding,
)
from verify_vertipaq_dax import (  # noqa: E402
    check_query_folding_order,
    estimate_vertipaq_column_bytes,
    verify_dax_grain_and_treatas,
)


def amortized_background_cu(burst_cu_seconds: float, window_seconds: float = 86_400.0) -> float:
    return burst_cu_seconds / window_seconds


def is_throttled(smoothed_cu_per_sec: float, capacity_cu_per_sec: float) -> bool:
    return smoothed_cu_per_sec > capacity_cu_per_sec


def test_tmdl_star_schema_has_no_bidirectional_joins() -> None:
    rels = (TMDL_ROOT / "relationships.tmdl").read_text(encoding="utf-8")
    assert "crossFilteringBehavior: oneDirection" in rels
    assert "bothDirections" not in rels


def test_tmdl_fact_table_uses_explicit_measures_and_rls() -> None:
    fact = (TMDL_ROOT / "tables" / "FactOrders.tmdl").read_text(encoding="utf-8")
    rls = (TMDL_ROOT / "roles" / "RegionAccess.tmdl").read_text(encoding="utf-8")
    assert "measure 'Total Revenue EUR'" in fact
    assert "DIVIDE(" in fact
    assert "USERPRINCIPALNAME()" in rls


def test_fabric_24h_background_smoothing_prevents_brief_spike_throttling() -> None:
    # A 1-hour burst at 16 CU/s on an F8 (8 CU/s) amortizes over 24h to 0.67 CU/s -> NOT throttled
    burst_cu_seconds = 16.0 * 3600.0
    smoothed = amortized_background_cu(burst_cu_seconds)
    assert round(smoothed, 2) == 0.67
    assert not is_throttled(smoothed, capacity_cu_per_sec=8.0)


def test_fabric_sustained_overage_triggers_throttling() -> None:
    # Sustained 200 CU-hours in 24h on an F8 = 8.33 CU/s > 8.0 CU/s -> throttled
    smoothed = amortized_background_cu(200.0 * 3600.0)
    assert is_throttled(smoothed, capacity_cu_per_sec=8.0)


def test_onelake_shortcut_binding_validation() -> None:
    ok = validate_shortcut_binding(
        uri="abfss://gold@stlakehouseprod.dfs.core.windows.net/finance/fact_orders",
        trusted_workspace_access=True,
        hops=2,
    )
    assert ok["valid"] is True
    assert ok["reasons"] == []

    bad = validate_shortcut_binding(
        uri="https://stlakehouseprod.blob.core.windows.net/gold?sv=2024&sig=abc",
        trusted_workspace_access=False,
        hops=3,
    )
    assert bad["valid"] is False
    assert len(bad["reasons"]) >= 4


def test_direct_lake_guardrails_and_fallback_modes() -> None:
    fallback = evaluate_direct_lake_guardrails(
        active_files=12_000,
        total_row_groups=12_000,
        total_rows=100_000_000,
        uses_sql_view=False,
        direct_lake_only=False,
        sku="F64",
    )
    assert fallback["mode"] == "DIRECT_QUERY_FALLBACK"
    assert fallback["within_guardrails"] is False

    strict_fail = evaluate_direct_lake_guardrails(
        active_files=45,
        total_row_groups=450,
        total_rows=100_000_000,
        uses_sql_view=True,
        direct_lake_only=True,
        sku="F64",
    )
    assert strict_fail["mode"] == "FAIL_DIRECT_LAKE_ONLY"

    optimal = evaluate_direct_lake_guardrails(
        active_files=45,
        total_row_groups=450,
        total_rows=250_000_000,
        uses_sql_view=False,
        direct_lake_only=True,
        sku="F64",
    )
    assert optimal["mode"] == "DIRECT_LAKE"
    assert optimal["within_guardrails"] is True


def test_fabric_cu_smoothing_debt_states() -> None:
    normal = evaluate_cu_smoothing_debt(burst_cu_seconds=16.0 * 3_600.0, capacity_cu_per_sec=8.0)
    assert normal["state"] == "NORMAL"
    assert normal["carryforward_debt_minutes"] == 0.0

    delay = evaluate_cu_smoothing_debt(
        burst_cu_seconds=(8.0 * 86_400.0) + (8.0 * 1_200.0),
        capacity_cu_per_sec=8.0,
    )
    assert delay["state"] == "INTERACTIVE_DELAY"

    reject_interactive = evaluate_cu_smoothing_debt(
        burst_cu_seconds=(8.0 * 86_400.0) + (8.0 * 5_400.0),
        capacity_cu_per_sec=8.0,
    )
    assert reject_interactive["state"] == "INTERACTIVE_REJECTION"

    reject_bg = evaluate_cu_smoothing_debt(
        burst_cu_seconds=(8.0 * 86_400.0) * 2.0,
        capacity_cu_per_sec=8.0,
    )
    assert reject_bg["state"] == "BACKGROUND_REJECTION"


def test_vertipaq_column_compression_prefers_split_keys_over_guids() -> None:
    guid = estimate_vertipaq_column_bytes(
        row_count=5_000_000,
        distinct_values=5_000_000,
        avg_string_bytes=36,
    )
    date_key = estimate_vertipaq_column_bytes(
        row_count=5_000_000,
        distinct_values=1_825,
        avg_string_bytes=0,
        rle_runs=1_825,
    )
    assert date_key["encoding"] == "RLE"
    assert guid["encoding"] == "BIT_PACKED"
    assert int(guid["total_bytes"]) > int(date_key["total_bytes"]) * 1_000


def test_dax_grain_and_treatas_sqlite_simulation() -> None:
    res = verify_dax_grain_and_treatas()
    assert res["naive_fee_sum"] == 40.0
    assert res["exact_grain_fee_sum"] == 20.0
    assert res["actual_amount"] == 500.0
    assert res["budget_amount"] == 450.0
    assert res["treatas_variance"] == 50.0
    assert res["safe_divide_zero"] == 0.0
    assert round(float(res["safe_divide_ratio"]), 2) == 1.11


def test_power_query_incremental_refresh_folding_order() -> None:
    folded = check_query_folding_order(
        [
            ("SourceSql", True),
            ("FilterRangeStartRangeEnd", True),
            ("SelectColumns", True),
            ("CustomPythonTransform", False),
        ]
    )
    assert folded["folded"] is True

    broken = check_query_folding_order(
        [
            ("SourceSql", True),
            ("CustomPythonTransform", False),
            ("FilterRangeStartRangeEnd", True),
        ]
    )
    assert broken["folded"] is False
