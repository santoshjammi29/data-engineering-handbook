# Changelog

All notable changes to **The Enterprise Azure DevOps, DataOps & Platform Engineering Handbook** are documented in this file.

## [2.0.0] - 2026-12-02

### Added
- `versions.json`: Central machine-readable Single Source of Truth (SSOT) for tool, task, provider, and dependency versions.
- `scripts/sync_manifest_and_indexes.py`: Automated generator and drift validator (`--write` / `--check`) syncing `README.md` and directory indexes from `manifest.json` and `versions.json`.
- Folder index guides: `modules/README.md`, `architectures/README.md`, `runbooks/README.md`, and `docs/README.md`.
- `docs/QUARTERLY_VERIFICATION_CHECKLIST.md` and `docs/DOC_TEMPLATE.md` for quarterly currency audits.
- `MIGRATION.md` documenting all v1 → v2 structural moves, renames, and compatibility stubs.
- `.github/workflows/quality-gates.yml` running `yamllint`, `actionlint`, `terraform fmt/validate`, `dotnet build`, `pwsh`, `shellcheck`, `ruff`, `pytest`, `lychee`, `mermaid-cli`, and SSOT drift checks.
- `.dockerignore` and runnable Databricks Asset Bundle (DABs) Python stubs in `modules/09` and flagship `databricks-fabric/notebooks/`.
- Declarative `dbo/Tables/TransactionStatusLookup.sql` in `modules/02`.
- Editable SVG diagram sources in `docs/diagrams_src/` for regenerated Azure DevOps visual blueprints.

### Fixed (Technical & Security)
- Tightened `.gitleaks.toml` allowlist (removed wildcard UUID exemption and blanket `docs/`/`tests/` exemptions).
- Enforced `SKIPPED`-not-green (`##vso[task.complete result=Skipped;]`) across SonarQube, Checkmarx One, Snyk, ADF, Logic Apps, DABs/Fabric, Power BI, and rollback templates.
- Split flagship `terraform-deploy.yml` into `Terraform_Plan` (saved `tfplan` artifact) + approval-gated `Terraform_Apply`, checked `-detailed-exitcode`, and aligned `backend.tf` (`azurerm ~> 4.0`, `use_azuread_auth = true`) and `main.tf` (Node `~20`, `enabled_metric`, `rbac_authorization_enabled`).
- Upgraded `.sqlproj` files to `Microsoft.Build.Sql` `2.4.0` (`net8.0`), pinned `SqlPackage` `170.6.60`, removed unsafe `dev.publish.xml` fallback in `dacpac-deploy.yml`, and added NULL guards + PreDeployment drop guidance to `expand_contract_migration.sql`.
- Updated Entra WIF documentation (`modules/06`, `curriculum/level_3`, `exercises/lab_15`) for the Microsoft Entra issuer (`login.microsoftonline.com/<tenant-id>/v2.0`) and 2026–2027 retirement of `vstoken.dev.azure.com`.
- Fixed `verify-deployment.ps1` null safety under `Set-StrictMode`, `adf-deploy.yml` `-ArmTemplateFile`, `logicapps-deploy.yml` native `az webapp deploy`, `powerbi-deploy.yml` operation polling, `release-promotion-pipeline.yml` boolean conditions, `modules/06/.pre-commit-config.yaml` (`--dialect tsql` + `gitleaks`), and migrated reusable GitHub Actions workflows off AWS S3 / archived `data-diff`.

### Fixed (Visual Assets & Links)
- Updated `assets/repo-header.svg` to reflect the unified Azure DevOps handbook title and stack.
- Regenerated `cross_service_incident_propagation.webp`, `devsecops_quality_gates_pipeline.webp`, `enterprise_azure_data_platform_flagship.webp` (added `SIT`), and `logic_apps_consumption_vs_standard.webp` (consistent dark-grid theme, fixed arrow routing and wrapping) from `docs/diagrams_src/*.svg` and embedded DevSecOps/Incident diagrams in `modules/11` and `modules/13`.
- Fixed 8 broken heading anchors in `architectures/01`–`04` and added anchor verification to `tests/test_repo_quality_gates.py`.

### Changed
- Condensed `README.md` from 393 lines to under 120 lines with 3 clear start paths and generated catalog table.
- Unified project title, description, and `MIT` license metadata across `README.md`, `CONTRIBUTING.md`, `CITATION.cff`, `pyproject.toml`, `manifest.json`, and `versions.json`.
- Archived `docs/ENTERPRISE_AZURE_DEVOPS_AUDIT.md` to `docs/archive/2026-12-enterprise_azure_devops_baseline_audit.md`.
- Replaced retired `DP-203` certification references with `DP-700` across `README.md` and `docs/ROADMAP.md`.
- Consolidated dual curriculum taxonomy by migrating the 109 cross-platform topics to `curriculum/extended/cross_platform_topics.md` and retaining a compatibility stub at `topics/README.md`.
- Renumbered interview files sequentially (`05_devsecops_and_production_support_scenarios.md`, `06_flashcards_deck_50.md`) via `git mv`.
- Aligned `modules/01`–`05`, `09`, and `13` headers/footers with `versions.json`, `docs/DOC_TEMPLATE.md`, and canonical pointers to `projects/enterprise-azure-data-platform-devops/` and `runbooks/`.
- Removed unintended `uv.lock` file from repository tracking.
