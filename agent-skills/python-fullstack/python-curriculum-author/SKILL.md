---
name: python-curriculum-author
description: Author, expand, and modernize hands-on curriculum modules across Levels 00–09 of the Python Full-Stack Data Engineering Handbook.
---

# Python Curriculum Author (`python-curriculum-author`)

## Purpose
Author, expand, and modernize hands-on curriculum modules across Levels 00–09 of the Python Full-Stack Data Engineering Handbook.

## Activation Criteria
Trigger when creating a new curriculum lesson, upgrading a level README, adding runnable Python lesson modules, or aligning curriculum progression with Python 3.11+ and banking standards.

## Required Inputs
Target level (`curriculum/00_*` .. `curriculum/09_*`), learning objectives, target role tier (Beginner -> Distinguished Architect), and prerequisite modules.

## Step-by-Step Workflow
1. Inspect the target level directory and sibling modules to avoid duplicate coverage.
2. Outline learning objectives, mental models, and real-world banking/data use cases.
3. Write concise, runnable Python code (`def example_*` / `def lesson_*`) using strict typing, `Decimal` for currency, and UTC-aware `datetime`.
4. Pair every concept with a Bad vs. Good vs. Best contrast and at least one runnable `pytest` assertion.
5. Link the module from the level `README.md`, `TOPICS_DIRECTORY.md`, and `LEARNING_PATHS.md`.
6. Run `ruff`, `mypy`, `pytest`, and `validate_track.py` to verify zero errors.

## Coding & Documentation Standards
Python 3.11+ syntax (`from __future__ import annotations`, `X | Y` unions), Google/NumPy docstrings, deterministic execution (no live external network calls in unit tests), Mermaid-safe diagrams.

## Security Requirements
Use synthetic RFC-compliant identifiers only (`example.com`, mock IBANs); never commit real PII, PANs, credentials, or `.env` files.

## Validation Commands
```bash
uv run ruff check --select E,F,W,B,UP --ignore E501 .
uv run mypy
uv run pytest -q
uv run python scripts/validate_track.py
```

## Output Conventions
Module directory under `curriculum/<level>/<nn_topic>/` with `README.md` and runnable `.py` files plus unit tests.

## Definition of Done
Runnable examples pass `pytest`, strict `mypy` and `ruff` pass with 0 warnings, all relative Markdown links resolve, and inventory count updates via `scripts/generate_inventory.py`.

## Common Mistakes to Avoid
Writing non-runnable pseudocode in prose; using `float` for money; forgetting to link new modules in `TOPICS_DIRECTORY.md`; duplicating SQL/PySpark content already covered in sibling tracks.

## References
`../../AGENTS.md`, `../../TOPICS_DIRECTORY.md`, `../../BANKING_ENGINEERING_STANDARDS.md`, `../../docs/comparisons/README.md`
