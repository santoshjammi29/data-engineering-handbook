---
name: python-code-reviewer
description: Conduct rigorous Staff-level Python code reviews checking financial precision, async/concurrency safety, SQL/ORM hygiene, typing, security, and maintainability.
---

# Python Code Reviewer (`python-code-reviewer`)

## Purpose
Conduct rigorous Staff-level Python code reviews checking financial precision, async/concurrency safety, SQL/ORM hygiene, typing, security, and maintainability.

## Activation Criteria
Trigger before merging PRs, completing exercises/projects, or refactoring modules in `flagship-platform/`, `curriculum/`, `recipes/`, or `projects/`.

## Required Inputs
Git diff, target files/PR scope, and applicable ADRs or banking standards.

## Step-by-Step Workflow
1. Run static gates first (`ruff`, `mypy`, `pytest`, `validate_track.py`) to clear mechanical issues.
2. Audit financial & temporal invariants (`Decimal` + `ROUND_HALF_EVEN`, UTC `datetime`, `business_date` separation).
3. Inspect concurrency & I/O boundaries (no blocking calls in `async def`, shared `httpx.AsyncClient`, deterministic DB lock ordering).
4. Check security controls (RBAC, Maker-Checker, SQL parameterization, PII scrubbing, path traversal).
5. Classify findings as `Blocker`, `Major`, `Minor`, or `Suggestion` with concrete file/line references and minimal fix patches.

## Coding & Documentation Standards
Verify Root-Cause First and Minimal Blast Radius; demand tests for every bugfix; reject silent `except Exception: pass` blocks.

## Security Requirements
Flag any hardcoded secret, unmasked PII in logs, missing authorization check, or unsafe deserialization as an automatic Blocker.

## Validation Commands
```bash
uv run ruff check --select E,F,W,B,UP --ignore E501 .
uv run mypy
uv run pytest -q
```

## Output Conventions
Structured review report grouped by severity (`Blocker` -> `Minor`) with exact file paths, root causes, and actionable diffs.

## Definition of Done
All `Blocker` and `Major` findings resolved or formally waived with rationale, and all CI quality gates green.

## Common Mistakes to Avoid
Nitpicking formatting already handled by `ruff` while missing a subtle deadlock, N+1 query, or `float` rounding bug.

## References
`../../AGENTS.md`, `../../PRODUCTION_BEST_PRACTICES.md`, `../../BANKING_ENGINEERING_STANDARDS.md`
