# Contributing to the Data Engineering Handbooks

Handbooks that call the [shared CI workflow](.github/workflows/handbook-ci.yml) inherit its static checks. Check the consuming repository’s workflow for its selected inputs and pinned revision.

## Change the shared validator

| Change | Source |
| --- | --- |
| Add a static check or improve a diagnostic | [Python validator](actions/validate-handbook/validate.py) |
| Pass a new option into the validator | [Composite action inputs and environment](actions/validate-handbook/action.yml) |
| Expose an option to consuming repositories | [Reusable workflow inputs](.github/workflows/handbook-ci.yml) |

Run `INPUT_REQUIRE_MANIFEST=false python3 actions/validate-handbook/validate.py` from this repository's root. To verify a new rule, also run the validator against a handbook that exercises it. Check both the valid example and the diagnostic for an invalid one. Consumers that pin a commit SHA receive a shared change when their reference is updated.

## Core Rules (Enforced by CI)

1. **Zero Labs, Zero Bloat:**
   - Do **not** add `Dockerfile`, `docker-compose.yml`, `.devcontainer/`, `labs/`, `datasets/`, `sample_data/`, `spark-warehouse/`, or `metastore_db/`.
   - Do **not** commit binary artifacts or raw data files (`.parquet`, `.csv`, `.tsv`, `.orc`, `.avro`, `.xlsx`, `.db`, `.sqlite*`, `.jar`, `.whl`, `.zip`, `.tar`, `.gz`).
   - The default size limit is 500 KiB. A caller can override it with `max_file_kb`.
   - Avoid `.ipynb` notebooks unless explicitly permitted by the repository; when permitted, strip 100% of cell `outputs` and `execution_count` values before committing.

2. **Code Quality & Modern Spark / SQL Standards:**
   - Python files must parse cleanly (`ast.parse`) and pass `ruff check --select E,F,W,B,UP --ignore E501`.
   - Do not leave unused `SparkSession` boilerplate instantiations.
   - Prefer ANSI-safe Spark 4.0+ idioms (`F.try_cast`, `F.try_divide`, `SparkSession.builder` without `sparkContext` / `.rdd` / `dbutils` inside portable core modules).
   - SQL files must be non-empty and have balanced `/* ... */` block comments.

3. **Documentation, Links & Ecosystem Contract:**
   - Every relative Markdown link must resolve to an existing file on disk.
   - When `manifest.json` and `TAXONOMY.md` (or `docs/TAXONOMY.md`) are required by a repository, keep `manifest.json` valid JSON with all referenced paths present on disk.

## Pull Request Workflow

1. Fork and create a feature branch from `main`.
2. Keep changes focused and code-only.
3. Run static checks locally (`python3 -m compileall -q .` and `ruff check --select E,F,W,B,UP --ignore E501 .`).
4. Open a PR using the repository checklist and confirm the **Handbook CI** check passes (<30s).
