#!/usr/bin/env python3
"""Lightweight Test Runner for Production Lifecycle Chronicles."""

from __future__ import annotations

import inspect
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

import tests.test_chronicles as t_chronicles  # noqa: E402


def run_module_tests(module: object, base_dir: Path) -> tuple[int, int, list[tuple[str, str]]]:
    passed = 0
    failed = 0
    errors: list[tuple[str, str]] = []

    print(f"\n▶ Testing {module.__name__}...")
    for attr_name in dir(module):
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
                except Exception as exc:
                    print(f"  ✖ {attr_name}: {exc}")
                    failed += 1
                    errors.append((attr_name, str(exc)))

    return passed, failed, errors


def main() -> None:
    print("=" * 60)
    print("⚡ Production Lifecycle Chronicles - Test Suite Runner")
    print("=" * 60)

    total_passed = 0
    total_failed = 0
    all_errors: list[tuple[str, str]] = []

    for mod in (t_chronicles,):
        p, f, errs = run_module_tests(mod, BASE_DIR)
        total_passed += p
        total_failed += f
        all_errors.extend(errs)

    print("\n" + "=" * 60)
    print(f"RESULTS: {total_passed} Passed, {total_failed} Failed")
    print("=" * 60)

    if total_failed > 0:
        print("\nFailures:")
        for name, err in all_errors:
            print(f"- {name}: {err}")
        sys.exit(1)

    print("\n🎉 ALL TESTS PASSED SUCCESSFULLY!")
    sys.exit(0)


if __name__ == "__main__":
    main()
