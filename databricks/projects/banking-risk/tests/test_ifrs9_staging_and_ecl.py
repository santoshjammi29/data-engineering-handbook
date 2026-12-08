"""
Test Suite: IFRS 9 Staging Classification & Probability-Weighted ECL Math
========================================================================
Handbook: R12 enterprise-banking-risk-alm-lakehouse
Standard: IFRS 9 Financial Instruments / EBA Staging
"""

import unittest
try:
    import pytest
except ImportError:
    pytest = None


class TestIFRS9StagingAndECL(unittest.TestCase):
    """Verifies SICR classification triggers and multi-scenario ECL formulas."""

    def classify_stage(self, dpd: int, orig_rating: int, curr_rating: int, forbearance: bool = False) -> int:
        if dpd >= 90 or curr_rating >= 20:
            return 3
        if dpd >= 30 or (curr_rating - orig_rating) >= 2 or forbearance:
            return 2
        return 1

    def test_stage_1_performing(self):
        """Standard performing loan with 0 DPD and stable rating is Stage 1."""
        stage = self.classify_stage(dpd=0, orig_rating=5, curr_rating=5)
        assert stage == 1

    def test_stage_2_sicr_by_dpd(self):
        """Loan with 35 DPD triggers SICR -> Stage 2."""
        stage = self.classify_stage(dpd=35, orig_rating=5, curr_rating=5)
        assert stage == 2

    def test_stage_2_sicr_by_rating_downgrade(self):
        """Loan with 2-notch downgrade triggers SICR even with 0 DPD."""
        stage = self.classify_stage(dpd=0, orig_rating=4, curr_rating=6)
        assert stage == 2

    def test_stage_2_sicr_by_forbearance(self):
        """Restructured/forborne facility triggers SICR -> Stage 2."""
        stage = self.classify_stage(dpd=5, orig_rating=4, curr_rating=4, forbearance=True)
        assert stage == 2

    def test_stage_3_default(self):
        """90+ DPD triggers default impairment -> Stage 3."""
        stage = self.classify_stage(dpd=92, orig_rating=4, curr_rating=10)
        assert stage == 3

    def test_ecl_probability_weighting(self):
        """Scenario-weighted ECL sums baseline (50%), adverse (30%), favorable (20%)."""
        ead = 1000000.0
        pd_base = 0.02
        lgd = 0.40
        df = 0.95

        baseline_loss = ead * pd_base * lgd * df
        adverse_loss = ead * (pd_base * 1.35) * (lgd * 1.15) * df
        favorable_loss = ead * (pd_base * 0.80) * (lgd * 0.90) * df

        weighted_ecl = (0.50 * baseline_loss) + (0.30 * adverse_loss) + (0.20 * favorable_loss)

        # Baseline provision without macro weighting
        assert weighted_ecl > baseline_loss, "Macro-weighted ECL under adverse skew must exceed pure baseline"
        assert round(weighted_ecl, 2) > 0
