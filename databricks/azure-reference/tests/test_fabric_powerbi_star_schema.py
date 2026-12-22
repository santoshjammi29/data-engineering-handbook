"""Tests for PBIP/TMDL semantic model rules and Fabric CU smoothing math."""

from __future__ import annotations

from pathlib import Path

TMDL_ROOT = Path(__file__).resolve().parent.parent / "labs" / "powerbi_pbip_tmdl"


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
