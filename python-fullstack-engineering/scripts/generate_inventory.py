"""Calculate actual verified inventory counts for python-fullstack-engineering.

Never fabricates counts: inspects live files, JSON catalogs, and structured headings
in the repository and prints a JSON + Markdown summary.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

TRACK_ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {".venv", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache"}


def _count_files(directory: Path, suffix: str) -> int:
    if not directory.exists():
        return 0
    return sum(
        1
        for p in directory.rglob(f"*{suffix}")
        if p.is_file() and not any(part in SKIP_DIRS for part in p.parts)
    )


def _count_regex(path: Path, pattern: str) -> int:
    if not path.exists():
        return 0
    return len(re.findall(pattern, path.read_text(encoding="utf-8"), flags=re.MULTILINE))


def _count_dir_regex(directory: Path, glob_pat: str, regex: str) -> int:
    if not directory.exists():
        return 0
    total = 0
    for p in directory.rglob(glob_pat):
        if p.is_file() and not any(part in SKIP_DIRS for part in p.parts):
            total += len(re.findall(regex, p.read_text(encoding="utf-8"), flags=re.MULTILINE))
    return total


def collect_inventory() -> dict[str, Any]:
    tech_catalog = TRACK_ROOT / "datasets" / "catalog" / "technologies.json"
    py_catalog = TRACK_ROOT / "datasets" / "catalog" / "python_matrix.json"

    tech_data = (
        json.loads(tech_catalog.read_text(encoding="utf-8")) if tech_catalog.exists() else {}
    )
    py_data = json.loads(py_catalog.read_text(encoding="utf-8")) if py_catalog.exists() else {}
    tech_count = (
        len(tech_data.get("technologies", [])) if isinstance(tech_data, dict) else len(tech_data)
    )
    py_matrix_count = len(py_data.get("entries", [])) if isinstance(py_data, dict) else len(py_data)

    levels = (
        [d for d in (TRACK_ROOT / "curriculum").iterdir() if d.is_dir() and d.name[0:2].isdigit()]
        if (TRACK_ROOT / "curriculum").exists()
        else []
    )
    modules = [d for lvl in levels for d in lvl.iterdir() if d.is_dir() and d.name[0:2].isdigit()]
    projects = (
        [d for d in (TRACK_ROOT / "projects").iterdir() if d.is_dir() and d.name[0:2].isdigit()]
        if (TRACK_ROOT / "projects").exists()
        else []
    )

    # Count distinct runnable coding examples across curriculum + recipes (def example_ or recipe_ functions)
    recipe_examples = _count_dir_regex(
        TRACK_ROOT / "recipes", "*.py", r"^def (?:example|recipe|demo)_[a-z0-9_]+\("
    )
    curriculum_examples = _count_dir_regex(
        TRACK_ROOT / "curriculum", "*.py", r"^def (?:example|demo|lesson)_[a-z0-9_]+\("
    )
    standalone_examples = _count_files(TRACK_ROOT / "recipes", ".py") + _count_files(
        TRACK_ROOT / "curriculum", ".py"
    )
    total_examples = max(recipe_examples + curriculum_examples, standalone_examples)

    exercises = _count_dir_regex(TRACK_ROOT / "exercises", "*.py", r"^def ex_[a-z0-9_]+\(")
    solutions = _count_dir_regex(TRACK_ROOT / "solutions", "*.py", r"^def ex_[a-z0-9_]+\(")
    design_patterns = _count_dir_regex(
        TRACK_ROOT / "design-patterns",
        "*.py",
        r"^class Pattern[A-Za-z0-9_]+|^def demo_pattern_[a-z0-9_]+\(",
    )
    benchmarks = _count_dir_regex(TRACK_ROOT / "experiments", "*.py", r"^def bench_[a-z0-9_]+\(")
    case_studies = _count_dir_regex(
        TRACK_ROOT / "docs" / "architecture", "*.md", r"^## Case Study \d+:"
    )
    runbooks = _count_dir_regex(TRACK_ROOT / "runbooks", "*.md", r"^## RB-\d+:")
    interview_qs = _count_dir_regex(TRACK_ROOT / "interview", "*.md", r"^### Q\d+:")
    flashcards = _count_regex(TRACK_ROOT / "interview" / "06_flashcards.md", r"^\| FC-\d+ \|")
    talking_points = _count_regex(
        TRACK_ROOT / "INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md", r"^\d+\.\s+\*\*`TP-PY-\d+`\*\*"
    )
    banking_controls = _count_regex(
        TRACK_ROOT / "governance" / "control-matrix" / "CONTROL_MATRIX.md", r"^\| CTRL-\d+ \|"
    )
    diagrams = _count_dir_regex(
        TRACK_ROOT / "docs" / "whiteboard_diagrams", "*.md", r"^## DIA-\d+:"
    )
    skills = (
        [
            d
            for d in (TRACK_ROOT.parent / "agent-skills" / "python-fullstack").iterdir()
            if d.is_dir() and (d / "SKILL.md").exists()
        ]
        if (TRACK_ROOT.parent / "agent-skills" / "python-fullstack").exists()
        else []
    )

    return {
        "learning_levels": len(levels),
        "learning_modules": len(modules),
        "runnable_python_examples": total_examples,
        "hands_on_exercises": exercises,
        "complete_solutions": solutions,
        "progressive_projects": len(projects),
        "architecture_case_studies": case_studies,
        "production_runbooks": runbooks,
        "interview_questions": interview_qs,
        "active_recall_flashcards": flashcards,
        "architecture_talking_points": talking_points,
        "technology_matrix_entries": tech_count,
        "python_keyword_api_entries": py_matrix_count,
        "design_pattern_implementations": design_patterns,
        "performance_experiments": benchmarks,
        "architecture_diagrams": diagrams,
        "banking_control_implementations": banking_controls,
        "reusable_skills": len(skills),
        "python_files_total": _count_files(TRACK_ROOT, ".py"),
        "markdown_files_total": _count_files(TRACK_ROOT, ".md"),
    }


def main() -> None:
    inv = collect_inventory()
    print(json.dumps(inv, indent=2))


if __name__ == "__main__":
    main()
