# Quarterly Technical Verification Checklist

> **Cadence**: Run on the first week of every quarter (Jan / Apr / Jul / Oct) alongside [`.github/workflows/security.yml`](../../.github/workflows/security.yml).  
> **Single Source of Truth**: [`versions.json`](../versions.json) and [`VERSION_AND_DEPENDENCY_GOVERNANCE.md`](./VERSION_AND_DEPENDENCY_GOVERNANCE.md).

---

## 1. Cloud Identity & Security Governance
- [ ] Verify Microsoft Entra Workload Identity Federation (WIF) issuer and subject claim guidance against Microsoft Learn (confirm `https://login.microsoftonline.com/<tenant-id>/v2.0` vs legacy `vstoken.dev.azure.com` retirement timeline: July 1, 2027).
- [ ] Audit `.gitleaks.toml` allowlists—remove expired exceptions and verify no blanket directory or wildcard UUID exemptions exist.
- [ ] Confirm all disabled external scanner branches (`SonarQube`, `Checkmarx`, `Snyk`, live `Fabric`/`Power BI`/`ADF`) still emit `Skipped` (`##vso[task.complete result=Skipped;]`), never a false green pass.
- [ ] Verify GitHub Actions in `.github/workflows/` are pinned to immutable 40-char commit SHAs and check for major updates (`actions/checkout`, `actions/setup-python`, `gitleaks/gitleaks-action`).

## 2. IaC, Database & Platform Toolchain Currency
- [ ] Compare `versions.json` pins against upstream releases:
  - Terraform CLI (`terraform_cli`) and `hashicorp/azurerm` (`azurerm_provider`)
  - `.NET` SDK (`dotnet_sdk`), `Microsoft.Build.Sql` NuGet SDK, and `SqlPackage` CLI
  - Node.js Active/Maintenance LTS (`nodejs_lts`, `logicapp_node_default_version`) and `@microsoft/azure-data-factory-utilities`
  - Python runtime (`python_ci`), `pytest`, `ruff`, and `gitleaks`
- [ ] Verify Azure DevOps Marketplace task major versions (`SonarQubePrepare@8`, `SonarCloudPrepare@3`, `CheckmarxAST@2`, `SnykSecurityScan@1`) and input property names (`task.json`).
- [ ] Confirm Microsoft certification references in [`ROADMAP.md`](./ROADMAP.md) match active Microsoft Learn exams (e.g., `AZ-400`, `DP-700`, `AZ-104`, `AZ-305`; no retired exams).

## 3. Automated Validation & Index Drift
- [ ] Run `python3 scripts/sync_manifest_and_indexes.py --check`.
- [ ] Run `python3 scripts/run_tests.py` and `pytest tests/ -v`.
- [ ] Run `ruff check .`, `yamllint`, `actionlint`, `terraform fmt -check`, `terraform validate`, `dotnet build`, `shellcheck`, `pwsh` parse, `lychee`, and Mermaid validation.
- [ ] Update `last_verified` in `versions.json` and modified docs.
