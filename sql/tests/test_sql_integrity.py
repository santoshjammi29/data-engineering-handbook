"""
Test Suite: SQL File Standards & Integrity Verification
"""

import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
EXERCISES_DIR = BASE_DIR / "labs" / "exercises"

def test_exercise_count_and_distribution():
    manifest = json.loads((BASE_DIR / "manifest.json").read_text(encoding="utf-8"))
    entries = [
        entry for entry in manifest["entries"] if entry["type"] == "sql_exercise"
    ]
    catalog = [BASE_DIR / entry["relative_path"] for entry in entries]
    files = set(EXERCISES_DIR.glob("*/*.sql"))
    assert files and len(catalog) == len(set(catalog)), "No exercises or duplicate catalog paths"
    assert files == set(catalog), f"Catalog mismatch: {files.symmetric_difference(catalog)}"


def test_exercise_header_metadata():
    files = sorted(list(EXERCISES_DIR.glob("*/*.sql")))
    missing_metadata = []
    required_tags = [
        "EXERCISE:",
        "MODULE:",
        "LEVEL:",
        "ENGINES:",
        "BUSINESS CONTEXT:",
        "PROBLEM STATEMENT:",
        "-- --- [SOLUTION QUERY] ---"
    ]

    for f in files:
        content = f.read_text(encoding="utf-8")
        for tag in required_tags:
            if tag not in content:
                missing_metadata.append(f"{f.name} missing required tag: '{tag}'")

    assert not missing_metadata, "\n".join(missing_metadata)

if __name__ == "__main__":
    print("Running SQL Integrity Verification...")
    test_exercise_count_and_distribution()
    test_exercise_header_metadata()
    print("[PASS] SQL integrity and metadata verification passed successfully!")
