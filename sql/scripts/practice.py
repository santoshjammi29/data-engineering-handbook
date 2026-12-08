#!/usr/bin/env python3
"""Browse SQL exercises and practice graded fixtures from a local workspace."""

import argparse
from collections import Counter
from contextlib import closing
import json
from pathlib import Path
import random
import sqlite3
import sys
from uuid import uuid4

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.sql_execution import (  # noqa: E402
    DIALECTS,
    EXERCISES_DIR,
    dialect_variant,
    run_exercise,
    split_exercise,
    supports_dialect,
)

ROOT = EXERCISES_DIR.parent


def exercise_id(entry):
    return "SQL-" + Path(entry["relative_path"]).name.split("_", 1)[0]


def module(entry):
    return Path(entry["relative_path"]).parent.name


def list_entries(entries):
    for entry in entries:
        practice = entry.get("practice")
        suffix = f" · {practice['minutes']} min" if practice else " · reference"
        print(f"{exercise_id(entry)} {entry['difficulty']} {entry['title']}{suffix}")


def select_entries(entries, args, query=""):
    return [
        entry
        for entry in entries
        if (not args.level or entry["difficulty"] == args.level)
        and (
            not args.topic
            or args.topic.casefold().replace("_", " ")
            in module(entry).casefold().replace("_", " ")
        )
        and (
            not args.api
            or any(
                args.api.casefold() in api.casefold()
                for api in entry.get("practice", {}).get("apis", [])
            )
        )
        and query.casefold()
        in (
            f"{exercise_id(entry)} {entry['title']} {module(entry).replace('_', ' ')} "
            + " ".join(entry.get("practice", {}).get("apis", []))
        ).casefold()
    ]


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state-dir", type=Path, default=ROOT / ".practice")
    subcommands = parser.add_subparsers(dest="command", required=True)
    for name in ("list", "search", "random", "session", "interview"):
        sub = subcommands.add_parser(name)
        sub.add_argument("--level", choices=[f"L{n}" for n in range(6)])
        sub.add_argument("--topic")
        sub.add_argument("--api")
        if name == "search":
            sub.add_argument("query")
        if name in {"session", "interview"}:
            sub.add_argument(
                "--duration", type=int, default=60 if name == "session" else 30
            )
        if name in {"random", "session", "interview"}:
            sub.add_argument(
                "--weak", action="store_true", help="Use failed or marked exercises"
            )
    for name in ("start", "hint", "test", "expected", "solution", "mark", "reset"):
        sub = subcommands.add_parser(name)
        sub.add_argument("id")
        if name == "hint":
            sub.add_argument("--step", type=int, default=1)
        if name in {"test", "solution"}:
            sub.add_argument("--dialect", choices=DIALECTS, default="sqlite")
    subcommands.add_parser("progress")
    subcommands.add_parser("review")
    return parser


def record(db, identifier, status, attempts=0):
    with db:
        db.execute(
            "INSERT INTO progress(id,status,attempts) VALUES(?,?,?) "
            "ON CONFLICT(id) DO UPDATE SET status=excluded.status, attempts=attempts+excluded.attempts",
            (identifier, status, attempts),
        )


def expected_result(assertions):
    for assertion in assertions:
        line = assertion.strip()
        if line.startswith("-- ASSERT: RESULT ="):
            return json.loads(line.split("=", 1)[1])
    raise ValueError("This exercise has no graded result yet")


def run(args, db, entries):
    command = args.command
    state = {row["id"]: row for row in db.execute("SELECT * FROM progress")}
    weak = {k for k, row in state.items() if row["marked"] or row["status"] == "failed"}
    if command in {"list", "search", "random", "session", "interview", "review"}:
        if command == "review":
            selected = [entry for entry in entries if exercise_id(entry) in weak]
        else:
            selected = select_entries(entries, args, getattr(args, "query", ""))
        if command in {"random", "session", "interview"}:
            selected = [
                entry
                for entry in selected
                if "practice" in entry and (not args.weak or exercise_id(entry) in weak)
            ]
            random.shuffle(selected)
            if command == "random":
                selected = selected[:1]
            else:
                if args.duration <= 0:
                    raise ValueError("Duration must be positive")
                schedule, minutes_left = [], args.duration
                for entry in selected:
                    minutes = entry["practice"]["minutes"]
                    if minutes <= minutes_left:
                        schedule.append(entry)
                        minutes_left -= minutes
                selected = schedule
        if not selected:
            raise ValueError("No exercises match this request")
        list_entries(selected)
        return 0
    if command == "progress":
        for name in sorted({module(entry) for entry in entries if "practice" in entry}):
            statuses = Counter()
            attempts = 0
            for entry in entries:
                if "practice" in entry and module(entry) == name:
                    row = state.get(exercise_id(entry))
                    statuses[row["status"] if row else "unattempted"] += 1
                    if row:
                        attempts += row["attempts"]
            summary = ", ".join(f"{key} {n}" for key, n in sorted(statuses.items()))
            print(f"{name}: {summary}, {attempts} submissions")
        return 0

    key = args.id.upper().removeprefix("SQL-").zfill(3)
    identifier = f"SQL-{key}"
    entry = next((entry for entry in entries if exercise_id(entry) == identifier), None)
    if entry is None:
        raise ValueError(f"Unknown exercise {args.id}")
    source = ROOT / entry["relative_path"]
    setup, solution, assertions = split_exercise(source)
    if command == "solution":
        if not supports_dialect(source, args.dialect):
            raise ValueError(f"No verified {args.dialect} variant for {identifier}")
        print(
            solution.strip()
            if args.dialect == "sqlite"
            else dialect_variant(source, args.dialect)
            .read_text(encoding="utf-8")
            .strip()
        )
        return 0

    practice = entry.get("practice")
    if not practice:
        raise ValueError(f"{identifier} is cataloged as a reference exercise")
    attempt = args.state_dir / f"{identifier}.sql"
    if command == "start":
        try:
            with attempt.open("x", encoding="utf-8") as file:
                file.write(f"-- {identifier} · {practice['minutes']} minutes\n")
                file.write(
                    f"-- Prerequisites: {', '.join(practice['prerequisites'])}\n"
                )
                file.write(f"-- {practice['problem']}\n")
                file.write(
                    "-- The grader loads the following fixture before running your query.\n"
                )
                file.writelines(
                    f"-- {line}\n"
                    for line in setup.splitlines()
                    if line.strip() and not line.strip().startswith("--")
                )
                file.write("\n-- Write your query below.\n")
            record(db, identifier, "started")
        except FileExistsError:
            pass
        print(attempt)
    elif command == "hint":
        if not 1 <= args.step <= len(practice["hints"]):
            raise ValueError(f"Choose hint 1 through {len(practice['hints'])}")
        print(practice["hints"][args.step - 1])
    elif command == "expected":
        print(json.dumps(expected_result(assertions), ensure_ascii=False, indent=2))
    elif command == "test":
        if not attempt.is_file():
            raise ValueError(f"Run practice start {identifier} first")
        if not supports_dialect(source, args.dialect):
            raise ValueError(f"No verified {args.dialect} variant for {identifier}")
        passed, error = run_exercise(source, args.dialect, attempt=attempt)
        record(db, identifier, "passed" if passed else "failed", attempts=1)
        if not passed:
            print(error, file=sys.stderr)
            return 1
        print(f"{identifier} passed on {args.dialect}")
    elif command == "mark":
        with db:
            db.execute(
                "INSERT INTO progress(id, status, marked) VALUES(?, 'unattempted', 1) "
                "ON CONFLICT(id) DO UPDATE SET marked=1",
                (identifier,),
            )
    elif command == "reset":
        if attempt.is_file():
            backup = attempt.with_name(f"{attempt.stem}.{uuid4().hex}.bak.sql")
            attempt.rename(backup)
            print(f"Saved attempt to {backup}")
        record(db, identifier, "unattempted")
    return 0


def main():
    parser = arguments()
    args = parser.parse_args()
    entries = [
        entry
        for entry in json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))[
            "entries"
        ]
        if entry["type"] == "sql_exercise"
    ]
    try:
        args.state_dir.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(args.state_dir / "progress.sqlite3")) as db:
            db.row_factory = sqlite3.Row
            with db:
                db.execute(
                    "CREATE TABLE IF NOT EXISTS progress (id TEXT PRIMARY KEY, status TEXT, "
                    "attempts INTEGER DEFAULT 0, marked INTEGER DEFAULT 0)"
                )
            return run(args, db, entries)
    except (OSError, sqlite3.Error, ValueError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
