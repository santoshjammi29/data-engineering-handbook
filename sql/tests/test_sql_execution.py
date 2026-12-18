"""Execute every canonical SQL exercise in SQLite."""

from scripts.sql_execution import EXERCISES_DIR, run_exercise


def test_all_sql_execution():
    files = sorted(EXERCISES_DIR.glob("*/*.sql"))
    assert files, "No SQL exercises discovered"
    failed = []
    for path in files:
        success, error = run_exercise(path)
        if not success:
            failed.append(f"{path.parent.name}/{path.name}: {error}")
    assert not failed, "\n".join(failed)
