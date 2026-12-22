"""Execute and verify all 12 Python 3 labs from curriculum-1200."""

from __future__ import annotations

import json
import sys
from pathlib import Path

DATA_PATH = Path(__file__).with_name("data_engineering_1200.json")


def _normalize(value: object) -> object:
    if isinstance(value, tuple):
        return [_normalize(v) for v in value]
    if isinstance(value, list):
        return [_normalize(v) for v in value]
    return value


def main() -> int:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    labs = data["verification_labs"]
    failures = 0

    for lab in labs:
        ns: dict[str, object] = {}
        exec(compile(lab["code"], f"{lab['id']}.py", "exec"), ns)  # noqa: S102
        actual = _normalize(ns.get("result"))
        expected = lab["expected_result"]
        if actual == expected:
            print(f"[PASS] {lab['id']} ({lab['module_id']}): {lab['title']}")
        else:
            failures += 1
            print(
                f"[FAIL] {lab['id']} ({lab['module_id']}): "
                f"expected={expected!r} actual={actual!r}"
            )

    print(f"\nVerified {len(labs) - failures}/{len(labs)} labs.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
