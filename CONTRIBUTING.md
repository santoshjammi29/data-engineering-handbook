# Contributing to Data Engineering Handbook

Thank you for helping keep this learning and practice monorepo accurate, tested, and production-ready.

## Repository Layout

* **6 Core Tracks:** `databricks/`, `pyspark/`, `sql/`, `data-system-design/`, `dataops-cicd/`, `python-fullstack-engineering/`
* **Shared Visual Assets:** `assets/whiteboards/` (single canonical folder—do not duplicate `assets/whiteboards/` inside tracks or sub-tracks)
* **CI & Guardrails:** [`.github/workflows/ci.yml`](.github/workflows/ci.yml), [`.github/workflows/security.yml`](.github/workflows/security.yml), and [`.github/actions/validate-handbook/validate.py`](.github/actions/validate-handbook/validate.py)

## Before Opening a Pull Request

1. **Lint Python files** with Ruff:
   ```bash
   ruff check --select E,F,W,B,UP --ignore E501 .
   ```
2. **Run the relevant track test suite(s)** (see the commands in [`README.md`](README.md#local-validation--testing)).
3. **Keep Markdown links valid:**
   * Link whiteboards via relative paths to the single root `assets/whiteboards/` folder.
   * Never introduce links to deleted standalone repositories.
4. **Secret hygiene:** Never commit `.env` files, real API keys, tokens, or private cloud identifiers. All changes are scanned with Gitleaks using [`.gitleaks.toml`](.gitleaks.toml).
5. **Notebook hygiene:** Clear execution outputs and execution counts from `.ipynb` files before committing.

## Security Reports

Please report security issues privately using [`SECURITY.md`](SECURITY.md).
