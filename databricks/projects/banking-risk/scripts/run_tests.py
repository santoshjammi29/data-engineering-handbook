#!/usr/bin/env python3
"""
Test Suite Runner for Enterprise Banking Risk & ALM Lakehouse
"""

import sys
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from tests.test_ifrs9_staging_and_ecl import TestIFRS9StagingAndECL  # noqa: E402
from tests.test_bcbs239_governance import TestBCBS239Governance  # noqa: E402
from tests.test_simulation import test_single_contract_projection, test_cpr_decay  # noqa: E402

def main():
    print("▶ Running Enterprise Banking Risk & ALM Lakehouse Test Suite...")
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    suite.addTests(loader.loadTestsFromTestCase(TestIFRS9StagingAndECL))
    suite.addTests(loader.loadTestsFromTestCase(TestBCBS239Governance))

    # Run test_simulation functions
    try:
        test_single_contract_projection()
        test_cpr_decay()
        print("  ✓ test_simulation (cashflow projection & CPR decay) passed")
    except Exception as e:
        print(f"  ✗ test_simulation failed: {e}")
        sys.exit(1)

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    if not result.wasSuccessful():
        print(f"\n❌ FAILURES: {len(result.failures)}, ERRORS: {len(result.errors)}")
        sys.exit(1)

    print("\n🎉 ALL TESTS PASSED SUCCESSFULLY!")

if __name__ == "__main__":
    main()
