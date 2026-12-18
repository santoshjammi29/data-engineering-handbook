# AGENTS.md — Python Full-Stack Data Engineering Handbook

## Scope & Mission
This directory (`python-fullstack-engineering/`) is the sixth core learning track of `santoshjammi29/data-engineering-handbook`. It is an independently executable Python-first full-stack data engineering curriculum, recipe catalog, 20-project progression, and unified flagship reference application (**Banking Data Engineering & Intelligence Platform**).

## Mandatory Engineering Invariants
1. **Financial Precision**: Always use `decimal.Decimal` (or integer minor units) with explicit `ROUND_HALF_EVEN` quantization for monetary values. Never use binary `float` for ledger balances, FX conversions, interest, or reconciliation totals.
2. **Temporal Hygiene**: Always use timezone-aware UTC `datetime` (`datetime.now(UTC)`) for event/processing timestamps and keep `business_date: date` strictly separate from `processed_at: datetime`.
3. **Synthetic Data Only**: Never commit real PII, PANs, IBANs, credentials, SAS tokens, or production endpoints. Use RFC-compliant mock identifiers (`example.com`, `00000000-0000-0000-0000-000000000000`).
4. **Zero Fabricated Metrics**: Every inventory count in `README.md` and `IMPLEMENTATION_STATUS.md` MUST be generated or verified by `scripts/generate_inventory.py`. Every benchmark number in `experiments/BENCHMARK_RESULTS.md` MUST come from an actual run of `experiments/run_benchmarks.py`.
5. **Single Source of Truth for Matrices**: Edit `datasets/catalog/technologies.json` and `datasets/catalog/python_matrix.json`, then run `uv run python scripts/generate_matrices.py` to regenerate `TECHNOLOGY_MATRIX.md` and `PYTHON_KEYWORD_MATRIX.md`.
6. **Whiteboard Invariant**: Canonical `.webp` whiteboards live exclusively in the repository root `../assets/whiteboards/`. Never duplicate `.webp` directories inside `python-fullstack-engineering/`.
7. **Mermaid Safety**: Quote link labels containing parentheses (`-->|"Label (text)"|`), avoid raw `<` or `>` inside labels, avoid semicolons in `sequenceDiagram` notes, and escape literal `$` as `\$`.
8. **Code & CI Gates**: Before committing any change in this track, run:
   ```bash
   uv run ruff check --select E,F,W,B,UP --ignore E501 .
   uv run mypy
   uv run pytest -q
   uv run python scripts/validate_track.py
   ```
9. **Available Track Skills**: Consult `skills/<skill-name>/SKILL.md` for curriculum authoring, recipe generation, code review, banking controls, performance benchmarking, security review, interview authoring, diagram design, production readiness, and handbook maintenance.
