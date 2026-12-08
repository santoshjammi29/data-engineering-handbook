# Enterprise Version & Dependency Governance Framework

> **Last Reviewed**: 2026-12-02 · **Machine-Readable SSOT**: [`versions.json`](../versions.json) · **Quarterly Audit**: [`QUARTERLY_VERIFICATION_CHECKLIST.md`](./QUARTERLY_VERIFICATION_CHECKLIST.md)  
> **Policy Owner**: Platform Engineering & DevSecOps Guild  
> **Core Rule**: Never use uncontrolled `latest` tags in production deployment stages. Every tool, task major version, provider constraint, and GitHub Action is pinned in [`versions.json`](../versions.json), compatibility-tested in `DEV`/`TEST`/`SIT`, and updated via reviewed PRs.

---

## 1. Major Version Pinning vs. Exact Pinning vs. Immutable SHA Pinning

| Pinning Strategy | Example | Where Used | Trade-Off |
|---|---|---|---|
| **Major Version Pinning** | `AzureCLI@2`, `UseDotNet@2`, `SonarQubePrepare@8` | Azure DevOps built-in & marketplace tasks | Automatically receives backward-compatible security patches from Microsoft/vendor without breaking pipeline inputs; requires testing before major bumps (`@1 -> @2`). |
| **Controlled SemVer Range** | `azurerm ~> 3.110` (or `~> 4.0`), `terraform >= 1.10.0` | Terraform providers, Python/NuGet libraries (`requirements.txt`, `.sqlproj`) | Allows minor/patch fixes while blocking breaking major upgrades until tested. |
| **Exact Version Pinning** | `terraformVersion: '1.10.0'`, `gitleaksVersion: '8.21.2'` | Pipeline CLI installers (`TerraformInstaller@1`, Gitleaks tarball) | 100% deterministic builds across `PR_Validation` and `PROD` agents; requires scheduled monthly bumps. |
| **Immutable Commit SHA Pinning** | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` | GitHub Actions secondary CI workflows (`.github/workflows/`) | Protects against supply-chain tag hijacking (e.g., compromised upstream action tags). |

---

## 2. Enterprise Compatibility Matrix (23 Core Technologies)

*Versions below reflect official upstream documentation and configured baselines verified on **2026-12-01**.*

| Tool | Current Selected Version | Version Policy | Minimum Supported Version | Compatibility Constraints | Update Source | Update Frequency | Validation Required | Rollback Procedure |
|---|---|---|---|---|---|---|---|---|
| **Azure DevOps Task Major Versions** | `AzureCLI@2`, `AzurePowerShell@5`, `DotNetCoreCLI@2`, `PublishPipelineArtifact@1`, `DownloadPipelineArtifact@2` | Major version pin | Current supported major (`@2`/`@5`/`@1`) | `AzurePowerShell@5` requires `Az` modules; `AzureCLI@2` uses WIF `addSpnToEnvironment` | [Microsoft Learn Tasks](https://learn.microsoft.com/azure/devops/pipelines/tasks/reference/) | Quarterly review | Run `PR_Validation` + `Deploy_Dev` | Revert task `@major` tag in `templates/steps/` |
| **Azure Pipelines Agent** | `3.x` / `4.x` (Self-Hosted & Managed DevOps Pools) | Vendor-managed minor | `3.220+` (`.NET 6/8` agent) | Self-hosted pools must support `.NET 8` runtime & TLS 1.2+ | [Azure Pipelines Agents](https://learn.microsoft.com/azure/devops/pipelines/agents/agents) | Monthly (auto-update) | Verify job pickup on `pool-ebdp-private-nonprod` | Pin agent package version in VMSS/Docker image |
| **Microsoft-Hosted Agent OS** | `ubuntu-24.04` (with `ubuntu-22.04` fallback) | Explicit OS image pin | `ubuntu-22.04` | `ubuntu-20.04` retired; `ubuntu-24.04` requires explicit Terraform/Node/Dotnet setup tasks for exact versions | [Runner Images](https://github.com/actions/runner-images) | Semi-annual | Run full flagship `PR_Validation` | Revert `vmImageName` in `variables/common.yml` |
| **Azure CLI (`az`)** | `2.65+` | Controlled minor | `2.60.0` (WIF & Fabric/ADLS features) | Must match `AzureCLI@2` OIDC token exchange behavior | [Azure CLI Release Notes](https://learn.microsoft.com/cli/azure/release-notes-azure-cli) | Monthly | `az account get-access-token` WIF smoke test | Downgrade `azure-cli` OS package on private pool |
| **Azure PowerShell (`Az` modules)** | `Az 12.x` (`pwsh >= 7.4`) | Major version pin | `Az 11.x` / `pwsh 7.2` | `Az.DataFactory >= 1.18` required for `Stop-AzDataFactoryV2Trigger` | [Az PowerShell Releases](https://learn.microsoft.com/powershell/azure/release-notes-azureps) | Quarterly | Run `verify-deployment.ps1` & `Manage-AdfTriggers.ps1` in `DEV` | Pin `preferredAzurePowerShellVersion` in `AzurePowerShell@5` |
| **Terraform CLI** | `1.10.0` | Exact version pin (`TerraformInstaller@1`) | `1.7.0` | State file compatibility requires all pipelines/workstations on same minor (`1.10.x`) | [Terraform Releases](https://developer.hashicorp.com/terraform/install) | Monthly | `terraform fmt -check`, `terraform validate`, `plan` in `DEV` | Revert `terraformVersion` in `variables/common.yml` (if state not upgraded) |
| **Terraform `azurerm` Provider** | `~> 4.0` (evaluating `~> 5.0`, latest `5.15.0`) | Controlled minor range | `4.0.0` | Upgrading `4.x -> 5.0` stops auto-registration of ~60 legacy resource providers (must test in `DEV` first) | [AzureRM Changelog](https://registry.terraform.io/providers/hashicorp/azurerm/latest) | Quarterly | Isolated `DEV` `terraform plan` + `state` backup | Revert `.terraform.lock.hcl` & `backend.tf` constraint |
| **.NET SDK** | `8.0.x` LTS | Minor-track LTS pin (`UseDotNet@2`) | `8.0.100` | Required by `Microsoft.Build.Sql` SDK-style `.sqlproj` on Linux | [.NET Download Policy](https://dotnet.microsoft.com/download/dotnet/8.0) | Monthly Patch Tuesday | `dotnet build EnterpriseBankingDwh.sqlproj` | Revert `dotnetSdkVersion` in `variables/common.yml` |
| **`Microsoft.Build.Sql`** | `2.4.0` | Exact NuGet SDK pin in `.sqlproj` | `2.4.0` | Cross-platform `.sqlproj` compilation on Linux agents (`.NET 8+`) | [Microsoft.Build.Sql](https://www.nuget.org/packages/Microsoft.Build.Sql) | Quarterly | Verify `.dacpac` `model.xml` diff | Revert SDK attribute in `.sqlproj` |
| **`SqlPackage` CLI** | `170.6.60` | Exact tool pin (`170.6.60`) | `162.0` | Enforces `Encrypt=True` by default; supports Entra `--AccessToken` & `SqlAzureV12` | [SqlPackage Releases](https://learn.microsoft.com/sql/tools/sqlpackage/release-notes-sqlpackage) | Quarterly | Run `/Action:DeployReport` against `DEV` Azure SQL | Pin `dotnet tool install -g microsoft.sqlpackage --version <prev>` |
| **Node.js** | `20.x` LTS | LTS major pin (`NodeTool@0`) | `20.11.0` | Required by `@microsoft/azure-data-factory-utilities` & Snyk CLI | [Node.js Release Schedule](https://nodejs.org/en/about/releases) | Semi-annual | Run `npm run build validate` & `SnykSecurityScan@1` | Revert `nodeVersion` in `variables/common.yml` |
| **npm** | `10.x` (bundled with Node 20) | Bundled with Node LTS | `10.x` | Use `npm ci` with committed `package-lock.json` | [npm CLI Docs](https://docs.npmjs.com/) | Bundled | `npm ci && npm run build validate` | Revert Node version |
| **ADF Utilities (`@microsoft/azure-data-factory-utilities`)** | `1.0.x` | Exact lockfile pin | `1.0.0` | Generates `ARMTemplateForFactory.json`; must match ADF schema | [ADF CI/CD Improvements](https://learn.microsoft.com/azure/data-factory/continuous-integration-delivery-improvements) | Quarterly | Validate exported ARM template in `DEV` | Revert `package-lock.json` |
| **Python** | `3.11` | Minor version pin | `3.10` | Used by `tests/`, `scripts/`, Databricks wheels | [Python Release Cycle](https://devguide.python.org/versions/) | Annual minor | `pytest` + `ruff` + `pip-audit` | Revert `python-version` in CI |
| **Power BI Deployment Tooling** | REST API `v1.0` + `MicrosoftPowerBIMgmt` / Tabular Editor `2.x`/`3.x` | Major API / exact CLI pin | REST `v1.0` | Service Principal requires Tenant Setting + Workspace Admin | [Power BI REST APIs](https://learn.microsoft.com/rest/api/power-bi/) | Quarterly | Test `deployAll` in `DEV -> TEST` pipeline | Revert `powerbi-deploy.yml` / script tag |
| **Microsoft Fabric Tooling** | Fabric REST API `v1` + `fabric-cicd` | Major API pin (`v1`) | `v1` | Requires Fabric Capacity (`F4`–`F64`) & Entra token for `api.fabric.microsoft.com` | [Fabric REST API](https://learn.microsoft.com/rest/api/fabric/articles/) | Monthly | Validate `fabric-workspace-config.json` & `DEV` sync | Revert `fabric-cicd` pin |
| **Databricks CLI & DABs** | `0.220+` (`databricks.yml` v1) | Minimum minor pin | `0.220.0` | Required for Entra WIF auth & `bundle validate/deploy` | [Databricks CLI Releases](https://docs.databricks.com/aws/en/dev-tools/cli/install) | Monthly | `databricks bundle validate -t dev` | Pin previous CLI binary version |
| **SonarScanner / ADO Extension** | `SonarQubePrepare@8` / `SonarCloudPrepare@3` | Major version pin | `@7` (deprecated) -> `@8` | `@7` is deprecated in favor of `@8` (Server) and `@3` (Cloud); requires Java 17+ | [SonarSource ADO Docs](https://docs.sonarsource.com/sonarqube/latest/analyzing-source-code/ci/azure-pipelines/) | Quarterly | Test quality gate polling in `PR_Validation` | Revert task major `@8 -> @7` if server older |
| **Checkmarx One CLI / Extension** | `CheckmarxAST@2` | Major version pin | `@2` | Requires Checkmarx One tenant, service connection & regional URL | [Checkmarx ADO Plugin](https://docs.checkmarx.com/) | Quarterly | Dry-run + non-prod scan ID check | Revert task pin or CLI flag |
| **Snyk CLI / ADO Extension** | `SnykSecurityScan@1` | Major version pin (`@1`) | `@1` | Requires Node.js + npm on agent + Snyk token | [Snyk ADO Integration](https://github.com/snyk/snyk-azure-pipelines-task) | Monthly | Test `app` / `iac` threshold behavior | Pin Snyk CLI binary version |
| **Gitleaks** | `8.21.2` (`gitleaks-action@v3.0.0` SHA-pinned) | Exact binary / SHA pin | `8.18.0` | `.gitleaks.toml` rule syntax must stay compatible | [Gitleaks Releases](https://github.com/gitleaks/gitleaks/releases) | Monthly | Run `gitleaks dir --config .gitleaks.toml` | Revert `gitleaksVersion` in `variables/common.yml` |
| **Docker & Container Tooling** | Docker Engine `26+` / BuildKit / `Trivy` `0.56+` | Controlled minor / exact binary | Docker `24+` | Pin base images by immutable `@sha256:` digest, never `:latest` | [Docker Docs](https://docs.docker.com/engine/release-notes/) | Monthly | Build & Trivy scan in `DEV` | Revert base image digest in `aks-worker.dockerfile` |
| **Helm & AKS Tooling** | Helm `3.15+`, `kubectl` `1.30+` (within ±1 AKS minor) | Controlled minor (`±1` Kubernetes skew) | Helm `3.12` | `kubectl` must remain within `±1` minor version of AKS control plane | [AKS Kubernetes Releases](https://learn.microsoft.com/azure/aks/supported-kubernetes-versions) | Quarterly (aligned to AKS) | `helm template` + `helm lint` + `DEV` cluster dry-run | `helm rollback <release> <rev>` |

---

## 3. Automated Dependency Governance Schedule

- **Scheduled Security & Ecosystem Updates**: Monitor `pip` and `github-actions` dependencies.
- **Monthly Security & Dependency Governance Audit**: [`.github/workflows/security.yml`](../../.github/workflows/security.yml) runs on the `1st` of every month (and on manual `workflow_dispatch`) to audit security hygiene, verify SHA-pinned GitHub Actions, and verify `terraform` / `variables/common.yml` version pins.
- **Version-Bump Pull Request Process**:
  1. Open branch `chore/deps-yyyy-mm`.
  2. Update single logical group (e.g., `terraformVersion` or `requirements.txt`—never batch unrelated major upgrades).
  3. Run `python3 scripts/run_tests.py` + `DEV`/`TEST` pipeline dry-run.
  4. Require Platform Lead approval and attach release-note summary in PR description.

---

## 4. Standard Upgrade & Rollback Runbook

1. **Current Version Inventory**: Record current versions from `variables/common.yml`, `backend.tf`, `requirements.txt`, and `EnterpriseBankingDwh.sqlproj`.
2. **Release-Note Review**: Inspect breaking changes, deprecated flags, and minimum runtime requirements (e.g., Java 17 for SonarScanner `@8`, Node 20 for Snyk).
3. **Compatibility Check**: Cross-check against the Compatibility Matrix above (e.g., `kubectl` vs AKS version skew, `azurerm 3.x -> 4.0`).
4. **Non-Production Validation**: Apply bump on feature branch and validate in `DEV → TEST → SIT` (`terraform plan` zero unexpected resource replacements).
5. **Security Review**: Run `pip-audit`, `gitleaks`, and Snyk/Checkmarx against updated dependencies.
6. **Approval**: Obtain Tech Lead + Security sign-off via PR review (`main` branch policy).
7. **Production Rollout**: Promote through `UAT → PROD` with ServiceNow CRQ and Exclusive Lock active.
8. **Post-Upgrade Verification**: Execute `verify-deployment.ps1` and check Log Analytics for warnings/deprecated API calls.
9. **Rollback**: Revert the version-bump PR (`git revert <commit>`), re-run CI to publish a clean artifact, and restore Terraform state backup if a provider/CLI state format mismatch occurred (remembering Terraform state upgrades cannot always downgrade once written).
