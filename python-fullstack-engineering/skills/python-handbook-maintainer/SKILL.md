---
name: python-handbook-maintainer
description: Maintain cross-track integrity, inventory synchronization, matrix generation, link health, and CI parity for `python-fullstack-engineering/`.
---

# Python Handbook Maintainer (`python-handbook-maintainer`)

## Purpose
Maintain cross-track integrity, inventory synchronization, matrix generation, link health, and CI parity for `python-fullstack-engineering/`.

## Activation Criteria
Trigger after bulk content additions, refactors, matrix updates, or before tagging/pushing changes to `data-engineering-handbook`.

## Required Inputs
Recent git changes, `datasets/catalog/*.json` updates, and track root documentation files.

## Step-by-Step Workflow
1. Regenerate derived matrices whenever JSON catalogs change (`uv run python scripts/generate_matrices.py`).
2. Run `uv run python scripts/generate_inventory.py` and reconcile `IMPLEMENTATION_STATUS.md` and `TOPICS_DIRECTORY.md` against live verified counts.
3. Run full quality and validation suite (`ruff`, `mypy`, `pytest`, `validate_track.py`).
4. Verify zero duplicate `assets/whiteboards/` directories, zero committed `.env` files, and clean git status.

## Coding & Documentation Standards
Single Source of Truth for matrices and inventory counts; zero fabricated numbers; zero broken relative Markdown links.

## Security Requirements
Run `validate_track.py --security-only` before every commit to catch accidental secret leaks.

## Validation Commands
```bash
uv run ruff check --select E,F,W,B,UP --ignore E501 .
uv run mypy
uv run pytest -q
uv run python scripts/validate_track.py
uv run python scripts/generate_inventory.py
```

## Output Conventions
Synchronized documentation, verified inventory JSON, and green CI validation report.

## Definition of Done
All 4 track gates (`ruff`, `mypy`, `pytest`, `validate_track.py`) pass with exit code 0 and zero drift between docs and disk.

## Common Mistakes to Avoid
Manually editing generated counts in `IMPLEMENTATION_STATUS.md` without running `generate_inventory.py`; forgetting to re-run link validation after renaming files.

## References
`../../AGENTS.md`, `../../scripts/validate_track.py`, `../../scripts/generate_inventory.py`, `../../TOPICS_DIRECTORY.md`
