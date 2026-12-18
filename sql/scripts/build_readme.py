#!/usr/bin/env python3
"""Refresh the generated exercise matrix within the SQL Handbook reference."""

import argparse
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CURRICULUM_FILE = BASE_DIR / "scripts" / "curriculum_matrix.md"
README_FILE = BASE_DIR / "REFERENCE.md"
MATRIX_HEADING = "### 🗺️ Curriculum Track Overview\n"
NEXT_SECTION = "\n\n---\n\n## 🏛️ Architectural Deep Dives\n"


def build_readme(*, check: bool = False) -> int:
    readme = README_FILE.read_text(encoding="utf-8")
    start = readme.index(MATRIX_HEADING)
    end = readme.index(NEXT_SECTION, start)
    matrix = CURRICULUM_FILE.read_text(encoding="utf-8").strip()
    matrix = matrix.replace("(../labs/exercises/", "(labs/exercises/")
    if not matrix.startswith(MATRIX_HEADING):
        raise ValueError("The curriculum fragment is missing its track overview heading.")

    updated = readme[:start] + matrix + readme[end:]
    if updated == readme:
        print("The reference exercise matrix is current.")
    elif check:
        print("The reference exercise matrix is out of date. Run python scripts/build_readme.py.")
        return 1
    else:
        README_FILE.write_text(updated, encoding="utf-8")
        print("Updated the reference exercise matrix.")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check the matrix without writing it.")
    raise SystemExit(build_readme(check=parser.parse_args().check))
