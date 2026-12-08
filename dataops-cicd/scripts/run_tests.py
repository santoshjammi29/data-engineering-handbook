#!/usr/bin/env python3
"""
Test Suite Runner for The Enterprise Azure DevOps, DataOps & Platform Engineering Handbook
"""

from __future__ import annotations

import importlib
import inspect
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def run_module_tests(module, base_dir):
    passed = 0
    failed = 0
    errors = []

    print(f"\n▶ Testing {module.__name__}...")
    for attr_name in sorted(dir(module)):
        if attr_name.startswith("test_"):
            test_fn = getattr(module, attr_name)
            if callable(test_fn):
                try:
                    sig = inspect.signature(test_fn)
                    if "base_dir" in sig.parameters:
                        test_fn(base_dir)
                    else:
                        test_fn()
                    print(f"  ✔ {attr_name}")
                    passed += 1
                except (
                    AssertionError,
                    OSError,
                    RuntimeError,
                    ValueError,
                    TypeError,
                    ImportError,
                    LookupError,
                    SyntaxError,
                ) as e:
                    print(f"  ✖ {attr_name}: {e}")
                    failed += 1
                    errors.append((attr_name, str(e)))

    return passed, failed, errors


def main():
    if str(BASE_DIR) not in sys.path:
        sys.path.insert(0, str(BASE_DIR))

    t_arch = importlib.import_module("tests.test_runbooks_and_architectures")
    t_quality = importlib.import_module("tests.test_repo_quality_gates")

    print("=" * 72)
    print("⚡ Enterprise Azure DevOps, DataOps & Platform Engineering - Test Runner")
    print("=" * 72)

    total_passed = 0
    total_failed = 0
    all_errors = []

    for mod in [t_arch, t_quality]:
        p, f, errs = run_module_tests(mod, BASE_DIR)
        total_passed += p
        total_failed += f
        all_errors.extend(errs)

    print("\n" + "=" * 72)
    print(f"RESULTS: {total_passed} Passed, {total_failed} Failed")
    print("=" * 72)

    if total_failed > 0:
        print("\nFailures:")
        for name, err in all_errors:
            print(f"- {name}: {err}")
        sys.exit(1)
    else:
        print("\n🎉 ALL TESTS PASSED SUCCESSFULLY!")
        sys.exit(0)


if __name__ == "__main__":
    main()
