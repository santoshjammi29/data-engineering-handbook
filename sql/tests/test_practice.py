"""Try an independent SQL exercise through the CLI."""

from pathlib import Path
import subprocess
import sys

from scripts.sql_execution import EXERCISES_DIR, split_exercise


def test_practice_can_grade_and_preserve_an_attempt(tmp_path):
    script = EXERCISES_DIR.parent / "scripts" / "practice.py"

    def call(*args):
        return subprocess.run(
            [sys.executable, str(script), "--state-dir", str(tmp_path), *args],
            capture_output=True,
            text=True,
            check=False,
        )

    selected = call("list", "--api", "ROW_NUMBER")
    assert selected.returncode == 0 and "SQL-038" in selected.stdout
    select = call("start", "SQL-038")
    attempt = Path(select.stdout.strip())
    assert select.returncode == 0 and attempt.is_file()
    assert "WITH daily_activity AS" not in attempt.read_text()
    assert call("test", "SQL-038").returncode == 1
    assert "SQL-038" in call("review").stdout
    exercise = next(EXERCISES_DIR.glob("*/038_*.sql"))
    _, solution, _ = split_exercise(exercise)
    attempt.write_text(solution)
    assert call("start", "SQL-038").returncode == 0
    assert attempt.read_text() == solution
    assert call("test", "SQL-038").returncode == 0
    assert "passed 1" in call("progress").stdout
    assert call("reset", "SQL-038").returncode == 0
    assert not attempt.exists()
    (backup,) = tmp_path.glob("SQL-038.*.bak.sql")
    assert backup.read_text() == solution
