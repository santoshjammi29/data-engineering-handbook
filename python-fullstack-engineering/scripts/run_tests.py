"""Stdlib + PyYAML track test runner for monorepo CI integration.

Runs static integrity checks (Python AST, Markdown relative links, Mermaid safety,
JSON/YAML validity, secret hygiene, and required track deliverables) using only
Python stdlib + PyYAML so root `.github/workflows/ci.yml` can execute it without
installing heavy runtime dependencies. Full pytest/mypy runs in
`.github/workflows/python-fullstack-ci.yml`.
"""

from __future__ import annotations

import sys
from pathlib import Path

TRACK_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TRACK_ROOT / "scripts"))

from generate_inventory import collect_inventory  # noqa: E402
from validate_track import (  # noqa: E402
    check_json_and_yaml,
    check_markdown_links_and_mermaid,
    check_python_ast,
    check_security_hygiene,
)


def main() -> int:
    print("=" * 68)
    print("Python Full-Stack Data Engineering Handbook - Track Validator")
    print("=" * 68)

    checks = [
        ("Python AST syntax", check_python_ast),
        ("Markdown links & Mermaid safety", check_markdown_links_and_mermaid),
        ("JSON/YAML/Notebook syntax", check_json_and_yaml),
        ("Secret hygiene & whiteboard invariant", check_security_hygiene),
    ]

    failed = 0
    for name, fn in checks:
        errors = fn()
        if errors:
            failed += 1
            print(f"  [FAIL] {name} ({len(errors)} issues)")
            for err in errors[:10]:
                print(f"         - {err}")
        else:
            print(f"  [PASS] {name}")

    inv = collect_inventory()
    assertions = [
        ("learning_levels == 10", inv["learning_levels"] == 10),
        ("learning_modules >= 40", inv["learning_modules"] >= 40),
        ("runnable_python_examples >= 500", inv["runnable_python_examples"] >= 500),
        ("hands_on_exercises >= 200", inv["hands_on_exercises"] >= 200),
        ("complete_solutions >= 200", inv["complete_solutions"] >= 200),
        ("progressive_projects == 20", inv["progressive_projects"] == 20),
        ("architecture_case_studies >= 25", inv["architecture_case_studies"] >= 25),
        ("production_runbooks >= 50", inv["production_runbooks"] >= 50),
        ("interview_questions >= 400", inv["interview_questions"] >= 400),
        ("active_recall_flashcards >= 200", inv["active_recall_flashcards"] >= 200),
        ("architecture_talking_points >= 100", inv["architecture_talking_points"] >= 100),
        ("technology_matrix_entries >= 200", inv["technology_matrix_entries"] >= 200),
        ("python_keyword_api_entries >= 500", inv["python_keyword_api_entries"] >= 500),
        ("design_pattern_implementations >= 30", inv["design_pattern_implementations"] >= 30),
        ("performance_experiments >= 25", inv["performance_experiments"] >= 25),
        ("architecture_diagrams >= 30", inv["architecture_diagrams"] >= 30),
        ("banking_control_implementations >= 30", inv["banking_control_implementations"] >= 30),
        ("reusable_skills == 11", inv["reusable_skills"] == 11),
    ]
    inv_failures = [label for label, ok in assertions if not ok]
    if inv_failures:
        failed += 1
        print(f"  [FAIL] Inventory thresholds ({', '.join(inv_failures)})")
    else:
        print(
            f"  [PASS] Inventory thresholds verified "
            f"({inv['learning_modules']} modules, {inv['runnable_python_examples']} examples, "
            f"{inv['progressive_projects']} projects, {inv['interview_questions']} interview Qs)"
        )

    print("=" * 68)
    if failed:
        print(f"RESULTS: {len(checks) + 1 - failed} Passed, {failed} Failed")
        return 1
    print(f"RESULTS: {len(checks) + 1} Passed, 0 Failed")
    print("ALL TRACK CHECKS PASSED SUCCESSFULLY!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
