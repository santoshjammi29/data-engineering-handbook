# PySpark GitOps, CI/CD & Databricks Asset Bundles (DABs) Guide

End-to-end engineering standard for building, testing, packaging, and deploying PySpark jobs reproducibly with zero manual workspace clicks.

## 1. Repository Layout & Packaging
- Keep reusable transformations in a pure Python package (`src/<pkg>/transforms.py`) decoupled from notebook widgets or `spark.read` side effects.
- Manage dependencies with `pyproject.toml` + lockfile (`uv.lock`) for deterministic builds.
- Build versioned wheel artifacts (`.whl`) in CI — never deploy raw copy-pasted notebooks to production.

## 2. Three-Tier Automated Test Pyramid
1. **Unit tests (CI, <5s)**: Test pure transformation functions with small fixture DataFrames (`pytest` + local SparkSession or stdlib mocks).
2. **Contract tests (PR gate)**: Verify output schema names, types, nullability, exact grain (`count == countDistinct(pk)`), and monetary checksums.
3. **Smoke / integration tests (Staging)**: Run the bundled wheel on a tiny serverless/ephemeral job cluster with synthetic data before promoting to `prod`.

## 3. Databricks Asset Bundles (`databricks.yml`)
```yaml
bundle:
  name: retail-ledger-pyspark
targets:
  dev:
    mode: development
    default: true
  staging:
    workspace:
      host: https://adb-staging.azuredatabricks.net
  prod:
    mode: production
    run_as:
      service_principal_name: sp-ledger-prod
    workspace:
      host: https://adb-prod.azuredatabricks.net
```
- Always run production jobs as a **Service Principal** (`run_as:`), never a personal user identity.

## 4. Keyless GitHub Actions OIDC Deployment
- Authenticate CI to Azure/AWS/Databricks using **OIDC federated identity** (short-lived tokens, zero static client secrets).
- Enforce PR gates before merge: `ruff check`, `mypy`, `pytest`, `gitleaks`, and `databricks bundle validate -t prod`.
- Tag every production release with a Git SHA so rollback is a single deterministic redeploy (`databricks bundle deploy -t prod`).

## 5. Safe Deployment & Rollback Rules
- Never hot-edit production jobs in the UI (creates silent config drift).
- Pin Delta table writes with schema enforcement (never blind `mergeSchema=true` on Gold tables).
- Keep previous wheel version + Delta Time Travel (`RESTORE TABLE ... TO VERSION AS OF ...`) ready for instant SEV-1 rollback.
