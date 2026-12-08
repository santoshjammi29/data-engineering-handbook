#!/usr/bin/env python3
"""Execute selected handbook exercises against an explicit SQL dialect."""

import argparse
from pathlib import Path
import sys
from time import perf_counter

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.sql_execution import (
    DIALECTS,
    EXERCISES_DIR,
    run_exercise,
    supports_dialect,
)  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--quiet", action="store_true", help="Show the summary and failures"
    )
    parser.add_argument("--module", help="Filter by module name")
    parser.add_argument("--exercise", help="Exercise ID, filename or filename stem")
    parser.add_argument("--dialect", choices=DIALECTS, default="sqlite")
    parser.add_argument(
        "--attempt", type=Path, help="Submitted query for a single exercise"
    )
    args = parser.parse_args()

    files = sorted(EXERCISES_DIR.glob("*/*.sql"))
    if args.module:
        files = [f for f in files if args.module in f.parent.name]
    if args.exercise:
        exercise_id = args.exercise.lower().removeprefix("sql-")
        if exercise_id.isdigit():
            exercise_id = exercise_id.zfill(3)
        files = [
            f for f in files if exercise_id in (f.stem.split("_", 1)[0], f.stem, f.name)
        ]
    if not files:
        parser.error("no exercises match the requested module or exercise")
    if args.attempt and len(files) != 1:
        parser.error("--attempt requires a single matching exercise")

    selected = [f for f in files if supports_dialect(f, args.dialect)]
    skipped = len(files) - len(selected)
    if not selected:
        parser.error(f"no matching exercises have a verified {args.dialect} variant")

    started = perf_counter()
    failures = []
    for path in selected:
        success, error = run_exercise(path, args.dialect, attempt=args.attempt)
        relative_path = path.relative_to(EXERCISES_DIR.parent)
        if not success:
            failures.append(relative_path)
            print(f"FAIL {relative_path} ({args.dialect}): {error}", file=sys.stderr)
        elif not args.quiet:
            print(f"PASS {relative_path} ({args.dialect})")
    print(
        f"{args.dialect}: {len(selected) - len(failures)}/{len(selected)} passed, "
        f"{len(failures)} failed, {skipped} without a verified variant "
        f"({perf_counter() - started:.2f}s wall time)"
    )
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
