"""Run the SQL corpus and targeted ordered, typed result contracts."""

import sqlite3
import subprocess
import sys

import pytest

from scripts.sql_execution import (
    EXERCISES_DIR,
    run_exercise,
    statements,
    validate_result,
)


@pytest.mark.parametrize("exercise_id", ["001", "038"])
def test_duckdb_variants(exercise_id):
    pytest.importorskip("duckdb")
    path = next(EXERCISES_DIR.glob(f"*/{exercise_id}_*.sql"))
    assert run_exercise(path, "duckdb") == (True, None)


@pytest.mark.parametrize("rows", [[(1,), (1,)], [(2,), (1,)], [(1.0,), (2,)]])
def test_ordered_result_rejects_wrong_duplicates_order_and_type(rows):
    contract = [
        '-- ASSERT: RESULT = {"columns":["id"],"rows":[[1],[2]],"ordered":true}'
    ]
    with pytest.raises(ValueError, match="expected rows"):
        validate_result(["id"], rows, contract)


def test_unordered_result_preserves_duplicates():
    contract = [
        '-- ASSERT: RESULT = {"columns":["id"],"rows":[[1],[1],[2]],"ordered":false}'
    ]
    validate_result(["id"], [(2,), (1,), (1,)], contract)
    with pytest.raises(ValueError, match="expected rows"):
        validate_result(["id"], [(1,), (2,)], contract)


def test_statement_split_preserves_semicolons_and_comment_text_in_literals():
    query = "SELECT 'start;\n-- literal line\nend'; -- trailing comment ;\n"
    (statement,) = statements(query)
    with sqlite3.connect(":memory:") as connection:
        assert connection.execute(statement).fetchall() == [
            ("start;\n-- literal line\nend",)
        ]


def test_no_match_is_a_usage_error():
    runner = EXERCISES_DIR.parent / "scripts" / "run_all_exercises.py"
    result = subprocess.run(
        [sys.executable, str(runner), "--module", "not-a-module"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 2
    assert "no exercises match" in result.stderr


def test_shared_activity_fixture_matches_sql_seed_and_contract():
    import json

    from scripts.sql_execution import split_exercise

    root = EXERCISES_DIR.parent
    fixture = json.loads((root / "fixtures/shared/activity-streaks.json").read_text())
    exercise = next(EXERCISES_DIR.glob("*/038_*.sql"))
    setup, _, assertions = split_exercise(exercise)
    with sqlite3.connect(":memory:") as connection:
        connection.executescript(setup)
        events = connection.execute("SELECT * FROM player_activity_log ORDER BY activity_id")
        assert [column[0] for column in events.description] == fixture["input_columns"]
        assert events.fetchall() == list(map(tuple, fixture["events"]))
    expected = next(line for line in assertions if line.startswith("-- ASSERT: RESULT ="))
    contract = json.loads(expected.split("=", 1)[1])
    assert contract["columns"] == fixture["output_columns"]
    assert contract["rows"] == fixture["expected_rows"]
