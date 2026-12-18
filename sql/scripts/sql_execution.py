"""Execute handbook fixtures with isolated SQLite and DuckDB connections."""

from __future__ import annotations


from collections import Counter
from contextlib import closing
from decimal import Decimal
import json
import re
from pathlib import Path
import sqlite3

EXERCISES_DIR = Path(__file__).resolve().parent.parent / "labs" / "exercises"
SOLUTION_MARKER = "-- --- [SOLUTION QUERY] ---"
VERIFICATION_MARKER = "-- --- [VERIFICATION / ASSERTION] ---"
DIALECTS = ("sqlite", "duckdb")


def dialect_variant(path: Path, dialect: str) -> Path:
    return path.parent / "dialects" / f"{path.stem}.{dialect}.sql"


def supports_dialect(path: Path, dialect: str) -> bool:
    return dialect == "sqlite" or dialect_variant(path, dialect).is_file()


def split_exercise(path: Path) -> tuple[str, str, list[str]]:
    content = path.read_text(encoding="utf-8")
    setup, separator, remainder = content.partition(SOLUTION_MARKER)
    if not separator:
        raise ValueError("missing solution marker")
    solution, _, assertions = remainder.partition(VERIFICATION_MARKER)
    return setup, solution, (assertions or remainder).splitlines()


def statements(text: str):
    """Respect semicolons in quoted values and comments."""
    start = 0
    for index, char in enumerate(text, 1):
        if char == ";" and sqlite3.complete_statement(text[start:index]):
            yield text[start:index]
            start = index
    tail = text[start:]
    # Ignore only a trailing comment-only fragment, leaving comments inside
    # statements and multiline string literals to the SQL engine.
    if re.sub(r"(?:--[^\n]*|/\*.*?\*/)", "", tail, flags=re.S).strip():
        yield tail


def typed_row(row):
    # DuckDB can return Decimal for the same fixed-point expressions that SQLite
    # represents as floating point. Preserve the other type distinctions.
    return tuple(
        ("decimal", Decimal(str(value)))
        if isinstance(value, (float, Decimal))
        else (type(value).__name__, value)
        for value in row
    )


def validate_result(columns, rows, assertions):
    for line in assertions:
        line = line.strip()
        if line.startswith("-- ASSERT: ROW_COUNT ="):
            expected = int(line.split("=", 1)[1])
            if len(rows) != expected:
                raise ValueError(f"expected {expected} rows, got {len(rows)}")
        elif line.startswith("-- ASSERT: RESULT ="):
            expected = json.loads(line.split("=", 1)[1], parse_float=Decimal)
            if columns != expected["columns"]:
                raise ValueError(
                    f"expected columns {expected['columns']!r}, got {columns!r}"
                )
            actual_rows = list(map(typed_row, rows))
            expected_rows = list(map(typed_row, expected["rows"]))
            if not expected["ordered"]:
                actual_rows, expected_rows = (
                    Counter(actual_rows),
                    Counter(expected_rows),
                )
            if actual_rows != expected_rows:
                raise ValueError(f"expected rows {expected['rows']!r}, got {rows!r}")


def run_exercise(path: Path, dialect: str = "sqlite", *, attempt: Path | None = None):
    phase = "load fixture"
    try:
        if dialect not in DIALECTS:
            raise ValueError(f"unsupported dialect: {dialect}")
        setup, solution, assertions = split_exercise(path)
        if not supports_dialect(path, dialect):
            raise ValueError(f"no verified {dialect} variant for this exercise")
        if attempt is not None:
            if not any(
                line.strip().startswith("-- ASSERT: RESULT =") for line in assertions
            ):
                raise ValueError(
                    "submitted solutions require a complete expected result"
                )
            solution = attempt.read_text(encoding="utf-8")
        elif dialect != "sqlite":
            solution = dialect_variant(path, dialect).read_text(encoding="utf-8")

        phase = f"connect to {dialect}"
        if dialect == "duckdb":
            import duckdb

            connection = duckdb.connect(
                ":memory:", config={"enable_external_access": False}
            )
        else:
            connection = sqlite3.connect(":memory:")

        with closing(connection) as conn:
            phase = "setup"
            if dialect == "sqlite":
                conn.executescript(setup)
            else:
                conn.execute(setup)

            columns, rows = [], []
            phase = "solution"
            for index, statement in enumerate(statements(solution), 1):
                phase = f"solution statement {index}"
                result = conn.execute(statement)
                if result.description is not None:
                    columns = [item[0] for item in result.description]
                    rows = result.fetchall()

            phase = "validate result"
            validate_result(columns, rows, assertions)
        return True, None
    except Exception as exc:
        return False, f"{phase}: {exc}"
