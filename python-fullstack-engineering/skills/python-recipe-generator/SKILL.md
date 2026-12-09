---
name: python-recipe-generator
description: Generate self-contained, production-tested coding recipes with Bad vs. Good vs. Best comparisons across the 14 recipe domains.
---

# Python Recipe Generator (`python-recipe-generator`)

## Purpose
Generate self-contained, production-tested coding recipes with Bad vs. Good vs. Best comparisons across the 14 recipe domains.

## Activation Criteria
Trigger when adding reusable Python, FastAPI, Polars, DuckDB, SQLAlchemy, Azure/Databricks, streaming, or banking-control code recipes.

## Required Inputs
Recipe domain (`recipes/01_*` .. `recipes/14_*`), specific problem statement, failure/anti-pattern to contrast, and expected performance/correctness invariant.

## Step-by-Step Workflow
1. Inspect the target domain under `recipes/` to match existing function naming (`def recipe_*` or `def example_*`).
2. Implement a deterministic, self-contained runnable recipe with explicit type annotations.
3. Document the Bad (hazard), Good (safe baseline), and Best (Staff/banking standard) progression.
4. Add automated `pytest` assertions verifying both happy path and edge cases (e.g., rounding, null handling, idempotency).
5. Register the recipe in `recipes/README.md` and `docs/comparisons/README.md` if it introduces a new pattern.

## Coding & Documentation Standards
Zero global mutable state; explicit `Decimal` and `UTC` hygiene; `pathlib.Path` over `os.path`; context managers for all resources.

## Security Requirements
Parameterized queries only; `extra='forbid'` in Pydantic schemas; no `eval()`, `exec()`, `pickle.loads()` on untrusted input, or shell injection.

## Validation Commands
```bash
uv run ruff check --select E,F,W,B,UP --ignore E501 recipes/
uv run mypy recipes/
uv run pytest -q -k recipe
```

## Output Conventions
Runnable `.py` recipe file under `recipes/<domain>/` with docstring, test coverage, and index link.

## Definition of Done
Recipe runs cleanly via `uv run python`, passes `ruff`/`mypy`/`pytest`, and demonstrates measurable correctness or performance advantage.

## Common Mistakes to Avoid
Using `requests.get` inside `async def` recipes; relying on live external URLs; skipping edge-case tests; omitting trade-off notes.

## References
`../../AGENTS.md`, `../../docs/comparisons/README.md`, `../../docs/cheat_sheets/README.md`
