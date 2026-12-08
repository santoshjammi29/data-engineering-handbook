# Module 11 (Module K): Enterprise DevSecOps Quality Gates & Supply-Chain Security

> **Mastery Level**: `L2`–`L4` Practitioner to DevSecOps Architect | **Domain**: SonarQube, Checkmarx One, Snyk, Gitleaks, SBOM, Artifact Integrity & Exception Governance  
> **Primary Track**: Azure DevOps Security Gates + Shift-Left Pre-Commit | **License Disclosure**: SonarQube, Checkmarx One, and Snyk require external organization licenses/tokens for live scans; every template in this repo provides a local-verification mode that reports `Skipped` (never a false green pass) when external scanners are disabled.

![Enterprise DevSecOps Quality Gates Pipeline](../../assets/azure-devops-diagrams/devsecops_quality_gates_pipeline.webp)

---

## 1. Enterprise DevSecOps Execution Sequence

```mermaid
flowchart TD
    Dev["Developer Commit<br/>(Pre-commit: Gitleaks + Ruff + SQLFluff)"] --> GitVal["Git / Branch Validation<br/>(Branch Policies + Squash Merge)"]
    GitVal --> Secrets["Secret Scanning: Gitleaks<br/>(Diff + Full History + Custom Rules)"]
    Secrets --> Quality["Code Quality: SonarQube / SonarCloud<br/>(Quality Gate + New Code + Coverage)"]
    Quality --> SAST["SAST & SCA: Checkmarx One<br/>(CheckmarxAST@2: SAST, SCA, IaC)"]
    SAST --> Deps["Dependency / IaC / Container: Snyk<br/>(SnykSecurityScan@1 + License Policy)"]
    Deps --> Build["Build & Unit Tests<br/>(.sqlproj -> .dacpac + pytest)"]
    Build --> AssetVal["Platform Asset Validation<br/>(ADF, Logic Apps, Power BI, Terraform)"]
    AssetVal --> SBOM["Artifact Packaging & SBOM<br/>(CycloneDX + SHA256 Checksums)"]
    SBOM --> Verify["Artifact Integrity Validation<br/>(sha256sum -c Before Deploy)"]
    Verify --> Promote["DEV -> TEST -> SIT -> UAT -> PROD"]
```

*(Note: `Gitleaks`, `SonarQube`, `Checkmarx One`, and `Snyk` execute in parallel fan-out jobs inside `PR_Validation` and `Security_Validation` stages to keep PR feedback under 5 minutes while enforcing hard merge/release gates.)*

---

## 2. Tool Capability Comparison Matrix

| Capability | SonarQube (Server / Cloud) | Checkmarx One (`CheckmarxAST@2`) | Snyk (`SnykSecurityScan@1`) | Gitleaks (`v8.21+`) |
|---|---|---|---|---|
| **Code quality (Maintainability, Duplication, Complexity)** | **Primary** (Code Smells, Cognitive Complexity, Duplication %) | No | No | No |
| **SAST (Static Application Security Testing)** | Yes (Security Vulnerabilities & Security Hotspots) | **Primary** (Deep dataflow SAST across .NET, Python, JS, T-SQL) | Yes (Snyk Code — license dependent) | No |
| **SCA (Software Composition Analysis)** | Limited (via external/plugin integration) | **Yes** (`--scan-types sca`, transitive CVEs) | **Primary** (`testType: app`, reachability & fix PRs) | No |
| **Secret detection** | Basic token patterns | Yes (`2ms` / secret detection module) | Limited (IaC/code checks) | **Primary** (Entropy + regex + Git history + custom `.gitleaks.toml`) |
| **IaC scanning (Terraform, Bicep, ARM, Helm)** | Yes (Terraform/Bicep/K8s rules) | Yes (`--scan-types iac-security`) | Yes (Snyk IaC — paid/CLI `snyk iac test`) | No (catches embedded secrets in TF/ARM) |
| **Container scanning** | No | Yes (`--scan-types containers` — license dependent) | Yes (`testType: container` — Dockerfile + OS CVEs) | No |
| **Licence checks** | No | Yes (OSS license risk in SCA) | **Yes** (License compliance policies on Enterprise/Team tiers) | No |
| **PR integration (Decoration / Status Checks)** | **Yes** (Native Azure Repos PR comments & Quality Gate status) | **Yes** (PR decoration & scan summary) | **Yes** (PR checks & automated fix PRs) | **Yes** (Blocks PR pipeline + SARIF upload) |
| **Release gate (Hard Block)** | **Yes** (`sonar.qualitygate.wait=true` + `SonarQubePublish@8`) | **Yes** (`--threshold sast-high=0;sca-critical=0`) | **Yes** (`failOnIssues: true` + `severityThreshold`) | **Yes** (Non-zero exit code blocks merge/build) |

---

## 3. Tool-by-Tool Implementation Guides

### 3.1 SonarQube (Server `@8` vs. SonarQube Cloud `@3`)
- **SonarQube Server** (`SonarQubePrepare@8`, `SonarQubeAnalyze@8`, `SonarQubePublish@8`): Self-hosted inside corporate VNet; note that `@7` is deprecated by SonarSource in favor of `@8` (requires Java 17+ on build agents).
- **SonarQube Cloud** (`SonarCloudPrepare@3`, `SonarCloudAnalyze@3`, `SonarCloudPublish@3`): SaaS-hosted; requires an `organization` key alongside `projectKey`.
- **Key Concepts**:
  - **Quality Profiles**: Language-specific rule sets (C#/.NET, Python, T-SQL, Terraform).
  - **Quality Gates & "Clean as You Code" (New Code)**: Enforces strict thresholds on **New Code** (0 new Bugs, 0 new Vulnerabilities, Security Hotspots Reviewed = 100%, New Coverage >= 80%, New Duplicated Lines <= 3%) so legacy debt does not paralyze delivery while new commits stay clean.
  - **PR Decoration & Hard Blocking**: Set `sonar.qualitygate.wait=true` in `extraProperties` and include `SonarQubePublish@8` (`pollingTimeoutSec: 300`), AND mark the Azure Repos Branch Policy **Build Validation** as *Required* so a failing Quality Gate blocks PR merge.

### 3.2 Checkmarx One (`CheckmarxAST@2` & `cx scan create`)
- **Authentication**: Configure an Azure DevOps **Checkmarx One Service Connection** using either an **API Key** or **OAuth Client ID + Secret** + regional Server Base URL (`https://ast.checkmarx.net` or `https://eu.ast.checkmarx.net`), assigned minimum `plugin-scanner` role.
- **Capabilities**: Unified AST platform covering **SAST**, **SCA** (`--sca-resolver` if offline dependencies exist), **IaC Security** (`--scan-types iac-security`), and **Containers** (subject to Checkmarx One licensing).
- **Thresholds & Audit Evidence**: Pass `--threshold sast-high=0;sca-critical=0` in `additionalParams`; capture the emitted `CHECKMARXAST_CXONESCANID` variable for compliance audit trails.
- **False-Positive & Suppression Governance**: Never suppress findings silently in code comments without an AppSec-approved triage state (`Not Exploitable` / `Proposed Not Exploitable`) in Checkmarx One with ticket ID and expiry date.

### 3.3 Snyk (`SnykSecurityScan@1`)
- **Authentication**: Configure a **Snyk Authentication** Service Connection storing the Snyk API Token (`serviceConnectionEndpoint`). Requires **Node.js and npm** on the agent (`NodeTool@0`).
- **Four Scan Modes & Licensing Reality**:
  - **Snyk Open Source (`testType: 'app'`)**: Scans `requirements.txt`, `package-lock.json`, `.csproj` dependencies.
  - **Snyk Code (`testType: 'code'`)**: SAST analysis (requires Snyk Code entitlement).
  - **Snyk Container (`testType: 'container'`)**: Scans Docker image + Dockerfile (`dockerImageName`, `targetFile`).
  - **Snyk IaC (`testType: 'command'`, `snyk iac test`)**: Scans Terraform/Bicep/Helm (advanced custom rules & license policies depend on Snyk plan tier).
- **Baseline vs. New Findings**: Use `--severity-threshold=high` and `snyk monitor` (`monitorWhen: 'always'`) to separate continuous drift alerting on main from PR-blocking new high/critical issues.

### 3.4 Gitleaks Secret Scanning & Credential Incident Lifecycle
Deleting a secret in a follow-up commit **does not remediate a leak**—the secret remains permanently readable in `.git/objects` history!

1. **Developer Pre-Commit**: [`.pre-commit-config.yaml`](../../.pre-commit-config.yaml) runs `gitleaks` locally before commit creation.
2. **Pull Request & Branch Scanning**: `step-gitleaks-scan.yml` scans PR workspace and branch commits using `.gitleaks.toml`.
3. **Full-History & Scheduled Scanning**: `.github/workflows/security.yml` runs `fetch-depth: 0` on pushes, PRs, and weekly cron (`0 6 * * 1`) to catch historical secrets or newly added detector rules.
4. **Allowlist Governance (`.gitleaks.toml`)**: Every allowlisted regex/path must document a clear reason (e.g., RFC mock UUIDs in `tests/`), never blanket-allowlist production `pipelines/` or `infra/`.
5. **Mandatory Leak Response (If a Real Secret Enters Git)**:
   - **Step 1 (Immediate, < 15 min)**: **Revoke and rotate** the leaked credential at the provider (Entra ID, Storage Account SAS/key, SQL password, ServiceNow token, PAT). Treat any pushed secret as permanently compromised.
   - **Step 2 (History Purge)**: Rewrite repository history using `git filter-repo --replace-text` (or BFG Repo-Cleaner) and coordinate force-push + fresh clones across all engineers (see [Runbook 05](../../runbooks/05_ci_runner_credential_compromise_and_token_rotation.md)).
   - **Step 3 (Audit)**: Inspect Azure Activity Log / Entra Sign-in Logs / Key Vault Audit Logs for unauthorized usage during the exposure window.

---

## 4. Additional Supply-Chain & Pipeline Security Controls

- **CycloneDX SBOM & SHA256 Integrity**: [`step-generate-release-manifest.yml`](../../projects/enterprise-azure-data-platform-devops/pipelines/templates/steps/step-generate-release-manifest.yml) generates `ebdp-sbom.cdx.json` and `checksums.sha256` during the single `Build` stage, verified in `Post_Deploy` before/after promotion.
- **Least-Privilege Service Connections & Pipeline Permissions**: Disable *"Grant access permission to all pipelines"* on every Service Connection, Variable Group, and Private Agent Pool.
- **Build Agent Security**: Prefer ephemeral Microsoft-hosted or Managed DevOps Pools that wipe disk state after every job, preventing cross-build credential/cache poisoning.
- **Secure Artifact Retention**: Retain signed `PROD` artifacts and SBOMs for regulatory audit windows (e.g., 1–7 years in immutable storage / Azure Artifacts), while expiring intermediate `DEV`/PR artifacts in 14–30 days.

---

## 5. Severity Blocking & Exception Governance Policy

See **[`security-exception-policy.md`](./security-exception-policy.md)** for the full blocking matrix (`CRITICAL`/`HIGH`/`MEDIUM`/`LOW`) and mandatory exception schema (`Owner`, `Justification`, `Compensating Control`, `Expiry Date <= 90 days`, `AppSec Approver`), and **[`azure-pipelines-devsecops.yml`](./azure-pipelines-devsecops.yml)** for the complete standalone DevSecOps reference pipeline.

---

## 6. Official Documentation References (Verified 2026-12-01)

- [SonarSource Docs: Azure Pipelines Integration (`SonarQubePrepare@8` / `SonarCloudPrepare@3`)](https://docs.sonarsource.com/sonarqube/latest/analyzing-source-code/ci/azure-pipelines/)
- [Checkmarx Docs: Checkmarx One Azure DevOps Plugin (`CheckmarxAST@2`)](https://docs.checkmarx.com/)
- [Snyk Docs: Azure Pipelines Integration (`SnykSecurityScan@1`)](https://github.com/snyk/snyk-azure-pipelines-task)
- [Gitleaks Official Documentation](https://github.com/gitleaks/gitleaks)
- [CycloneDX SBOM Standard](https://cyclonedx.org/specification/overview/)
