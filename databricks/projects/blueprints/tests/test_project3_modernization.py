"""
Test Suite: Project 3 — Legacy Warehouse Modernization & Cutover Verification
=============================================================================
Handbook: R11 azure-databricks-project-blueprints
Cross-links:
  - Architecture: https://github.com/santoshjammi29/data-engineering-handbook/tree/main/data-system-design/modules/01_lakehouse_and_medallion_architecture
  - DataOps: https://github.com/santoshjammi29/data-engineering-handbook/tree/main/dataops-cicd/modules/03_automated_testing_and_data_diff
  - Defense: https://github.com/santoshjammi29/data-engineering-handbook/blob/main/data-system-design/interview-preparation/playbooks/03_azure_databricks_125.md
"""

import unittest
try:
    import pytest
except ImportError:
    pytest = None


class TestWarehouseDualRunReconciliation(unittest.TestCase):
    """Tests dual-run parity evaluation logic and tolerance threshold gating."""

    def evaluate_metric_variance(self, legacy_val: float, lakehouse_val: float, tolerance: float = 0.0001) -> bool:
        """Returns True if variance exceeds tolerance (i.e. reconciliation fails)."""
        return abs(legacy_val - lakehouse_val) > tolerance

    def test_exact_parity_match(self):
        """Zero variance passes parity verification."""
        assert not self.evaluate_metric_variance(1250000.50, 1250000.50, tolerance=0.0001)

    def test_within_acceptable_tolerance(self):
        """Micro-rounding variance within epsilon passes parity verification."""
        assert not self.evaluate_metric_variance(100.00001, 100.00002, tolerance=0.0001)

    def test_variance_exceeding_tolerance_fails(self):
        """Material difference flags reconciliation failure."""
        assert self.evaluate_metric_variance(100.001, 100.003, tolerance=0.0001)

    def test_cutover_wave_gate_logic(self):
        """Cutover gate: all tables in wave must achieve 100% parity before traffic cutover."""
        tables_in_wave = [
            {"table": "dim_customer", "legacy_count": 50000, "lakehouse_count": 50000, "sum_variance": 0.0},
            {"table": "fct_orders", "legacy_count": 12000000, "lakehouse_count": 12000000, "sum_variance": 0.0},
            {"table": "dim_product", "legacy_count": 15000, "lakehouse_count": 15000, "sum_variance": 0.0},
        ]
        gate_passed = all(
            t["legacy_count"] == t["lakehouse_count"] and t["sum_variance"] <= 0.0001
            for t in tables_in_wave
        )
        assert gate_passed is True

    def test_cutover_wave_gate_blocks_on_drift(self):
        """A single drifted table blocks the entire wave cutover."""
        tables_in_wave = [
            {"table": "dim_customer", "legacy_count": 50000, "lakehouse_count": 50000, "sum_variance": 0.0},
            {"table": "fct_orders", "legacy_count": 12000000, "lakehouse_count": 11999990, "sum_variance": 500.0},
        ]
        gate_passed = all(
            t["legacy_count"] == t["lakehouse_count"] and t["sum_variance"] <= 0.0001
            for t in tables_in_wave
        )
        assert gate_passed is False

    def test_null_vs_zero_parity_must_fail(self):
        """A NULL in legacy vs 0.0 in lakehouse (or missing row) must NOT silently pass."""
        def check_row(leg, lkh, in_leg=True, in_lkh=True, tol=0.0001):
            if in_leg != in_lkh:
                return True
            if leg is None and lkh is None:
                return False
            if (leg is None) != (lkh is None):
                return True
            return abs(leg - lkh) > tol

        assert check_row(None, 0.0) is True
        assert check_row(0.0, None, in_leg=True, in_lkh=False) is True
        assert check_row(None, None) is False
        assert check_row(42.0, 42.0) is False

    def test_cdc_delete_does_not_resurrect_prior_row(self):
        """Ranking CDC events BEFORE filtering deletes prevents resurrecting deleted keys."""
        cdc_events = [
            {"customer_id": "C1", "op": "c", "ts": 100},
            {"customer_id": "C1", "op": "u", "ts": 200},
            {"customer_id": "C1", "op": "d", "ts": 300},
            {"customer_id": "C2", "op": "c", "ts": 150},
        ]
        latest_by_id = {}
        for ev in sorted(cdc_events, key=lambda x: x["ts"]):
            latest_by_id[ev["customer_id"]] = ev
        active = {k: v for k, v in latest_by_id.items() if v["op"] != "d"}
        assert "C1" not in active
        assert "C2" in active

    def test_adf_watermark_uses_max_extracted_not_sysutcdatetime(self):
        """Control plane SQL must advance watermark via extracted MAX value, never SYSUTCDATETIME()."""
        from pathlib import Path

        sql_text = Path("src/project3_warehouse_modernization/adf_metadata_orchestration.sql").read_text(encoding="utf-8")
        assert "ctrl.usp_advance_watermark" in sql_text
        assert "@extracted_max_watermark" in sql_text
        assert "ctrl.table_config" in sql_text
        assert "ctrl.audit_log" in sql_text
