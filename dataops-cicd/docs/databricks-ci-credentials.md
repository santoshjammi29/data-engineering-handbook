# Databricks CI credentials: OIDC workload identity federation & environment-scoped secrets

The reusable workflows `reusable_dabs_deploy.yml` and `reusable_data_diff.yml` support secretless
**GitHub OIDC workload identity federation** (`permissions: id-token: write`) and bind jobs to
GitHub Environments (`environment: ${{ inputs.target_env }}`) while remaining backwards-compatible
with OAuth M2M / legacy callers:

1. **Federate with GitHub OIDC (recommended — zero stored secrets).** Create a Databricks service
   principal with an [OIDC federation policy](https://docs.databricks.com/aws/en/dev-tools/auth/provider-github)
   matching `repo:<org>/<repo>:environment:<env>`. Pass only `DATABRICKS_HOST` and
   `DATABRICKS_CLIENT_ID` (omit `DATABRICKS_CLIENT_SECRET` and `DATABRICKS_TOKEN`); both workflows
   automatically enable `DATABRICKS_AUTH_TYPE=github-oidc` (`permissions: id-token: write` on the
   caller job).
2. **Scope credentials to GitHub Environments** (`dev`, `staging`, `prod`) with required reviewers
   and deployment branch rules on `prod`, rather than repository-wide secrets.
3. **Least privilege.** Use a dedicated service principal per environment granted only the bundle's
   workspace and Unity Catalog permissions; avoid static personal access tokens (`DATABRICKS_TOKEN`).
4. **Rotate** any remaining OAuth client secret at least every 90 days (see
   `runbooks/06_zero_downtime_certificate_and_secret_rotation.md`).

The Databricks CLI is installed via the SHA-pinned `databricks/setup-cli` action (no unpinned
`curl | sh`). Bump the commit SHA and `version:` together during monthly `dependency-governance.yml`
reviews.
