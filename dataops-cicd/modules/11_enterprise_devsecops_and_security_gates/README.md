# Module 11 (Module K): Enterprise DevSecOps Quality Gates & Supply-Chain Security

> **Mastery Level**: `L2`–`L4` Practitioner to DevSecOps Architect | **Domain**: SonarQube, OpenText Fortify (SCA/FoD), Checkmarx One, Snyk, Secret Scanners (Gitleaks, TruffleHog, GHAS, detect-secrets), Trivy, Checkov, Semgrep, OPA/Conftest, JFrog Artifactory/Xray, SBOM & Exception Governance  
> **Primary Track**: Azure DevOps Security Gates + Shift-Left Pre-Commit | **License Disclosure**: SonarQube, OpenText Fortify, Checkmarx One, Snyk, and JFrog Xray require external organization licenses/tokens for live scans; every template in this repo provides a local-verification mode that reports `Skipped` (never a false green pass) when external scanners are disabled.

![Enterprise DevSecOps Scanner & Supply-Chain Pipeline](../../../assets/whiteboards/enterprise_devsecops_scanner_pipeline.webp)

---

## 1. Enterprise DevSecOps Execution Sequence

```mermaid
flowchart TD
    Dev["Developer Commit<br/>(Pre-commit: Gitleaks +<br/>detect-secrets + Ruff +<br/>SQLFluff)"] --> Push["Push Protection & Branch<br/>Policy (GHAS / AzDO<br/>Pre-Receive + Squash<br/>Merge)"]
    Push --> Secrets["Secret Scanning<br/>(Gitleaks Diff +<br/>TruffleHog Verified +<br/>Full History)"]
    Secrets --> Quality["Code Quality & Fast SAST<br/>(SonarQube Quality Gate<br/>+ Semgrep PR Rules)"]
    Quality --> SAST["Deep Enterprise SAST<br/>(OpenText Fortify<br/>SCA/FoD or Checkmarx<br/>One)"]
    SAST --> Deps["SCA, IaC, Container &<br/>Policy (Snyk + Trivy +<br/>Checkov + OPA/Conftest)"]
    Deps --> Build["Build & Unit Tests<br/>(.sqlproj to .dacpac + pytest)"]
    Build --> Registry["Artifact Registry &<br/>Attestation (JFrog<br/>Artifactory/Xray +<br/>CycloneDX SBOM + Cosign)"]
    Registry --> Verify["Artifact Integrity Validation<br/>(sha256sum -c Before Deploy)"]
    Verify --> Promote["DEV to TEST to SIT to UAT to PROD"]
```

*(Note: Secret scanning, SonarQube, Semgrep, Fortify/Checkmarx, Snyk, Trivy, Checkov, and OPA execute in parallel fan-out jobs inside `PR_Validation` and `Security_Validation` stages to keep PR feedback under 5 minutes while running deep nightly/release SAST asynchronously where needed.)*

---

## 2. Master Tool Capability Comparison Matrix

| Capability | SonarQube (Server `@8` / Cloud `@3`) | OpenText Fortify (SCA / FoD) | Checkmarx One (`CheckmarxAST@2`) | Snyk (`SnykSecurityScan@1`) | Trivy + Checkov + Semgrep + OPA | Secret Scanners (Gitleaks / TruffleHog / GHAS) |
|---|---|---|---|---|---|---|
| **Code quality (Maintainability, Complexity, Coverage)** | **Primary** (Code Smells, Cognitive Complexity, New Code Coverage) | No | No | No | No | No |
| **Deep Enterprise SAST (Dataflow / Taint Analysis)** | Good (Vulnerabilities & Security Hotspots) | **Primary** (Deep inter-procedural taint analysis, 30+ languages, compliance packs) | **Primary** (Deep SAST across .NET, Python, JS, T-SQL) | Yes (Snyk Code — license dependent) | Semgrep: Fast AST/rule-based PR SAST | No |
| **SCA (Dependencies & Transitive CVEs)** | Limited (plugin/external) | Yes (via Fortify Debricked / Sonatype integration) | **Yes** (`--scan-types sca`) | **Primary** (`testType: app`, reachability & fix PRs) | **Trivy** (`trivy fs` / `trivy image`) + JFrog Xray | No |
| **Secret detection** | Basic token patterns | Basic hardcoded credential rules | Yes (`2ms` module) | Limited | Trivy (`--scanners secret`) | **Primary** (Pre-commit + Push Protection + Verified Live Checks) |
| **IaC & Policy-as-Code (Terraform, Bicep, ARM, K8s)** | Yes (TF/Bicep/K8s rules) | Limited (IaC add-on) | Yes (`--scan-types iac-security`) | Yes (`snyk iac test`) | **Primary** (**Checkov**, **Trivy IaC**, **OPA/Conftest**) | Catches embedded secrets in TF/ARM/YAML |
| **Container & Registry Scanning** | No | No | Yes (license dependent) | Yes (`testType: container`) | **Trivy** + **JFrog Xray** + **Cosign** | Detects secrets baked into image layers |
| **Compliance & Audit Workflows** | Clean as You Code + OWASP/CWE reports | **Primary** (Audit Workbench, SSC governance, PCI/ISO/DORA reports) | Yes (AppSec triage states + Scan ID) | Yes (OSS license compliance policies) | SARIF export + OPA policy logs | SARIF + Git audit logs + rotation SLA |
| **Release gate (Hard Block)** | **Yes** (`sonar.qualitygate.wait=true`) | **Yes** (`PolicyFailAction: true` / SSC gate) | **Yes** (`--threshold sast-high=0;sca-critical=0`) | **Yes** (`failOnIssues: true`) | **Yes** (`--exit-code 1` / `conftest test`) | **Yes** (Pre-receive block + non-zero CI exit) |

---

## 3. Tool-by-Tool Implementation Guides

### 3.1 SonarQube (Server `@8` vs. SonarQube Cloud `@3`)
- **SonarQube Server** (`SonarQubePrepare@8`, `SonarQubeAnalyze@8`, `SonarQubePublish@8`): Self-hosted inside a corporate VNet; note that `@7` is deprecated by SonarSource in favor of `@8` (requires Java 17+ on build agents).
- **SonarQube Cloud** (`SonarCloudPrepare@3`, `SonarCloudAnalyze@3`, `SonarCloudPublish@3`): SaaS-hosted; requires an `organization` key alongside `projectKey`.
- **Key Concepts**:
  - **Quality Profiles**: Language-specific rule sets (C#/.NET, Python/PySpark, T-SQL, Terraform, YAML).
  - **Quality Gates & "Clean as You Code" (New Code)**: Enforces strict thresholds on **New Code** (0 new Bugs, 0 new Vulnerabilities, Security Hotspots Reviewed = 100%, New Coverage >= 80%, New Duplicated Lines <= 3%) so legacy technical debt does not paralyze delivery while every new PR stays clean.
  - **PR Decoration & Hard Blocking**: Set `sonar.qualitygate.wait=true` in `extraProperties` and include `SonarQubePublish@8` (`pollingTimeoutSec: 300`), AND mark the Azure Repos Branch Policy **Build Validation** as *Required* so a failing Quality Gate physically blocks PR merge.
  - **Data Engineering Tip**: Include `sonar.python.coverage.reportPaths=coverage.xml` and exclude generated `.dacpac`/dbt `target/` folders via `sonar.exclusions` so coverage metrics reflect real transformation code.

### 3.2 OpenText Fortify (Fortify SCA & Fortify on Demand)
OpenText Fortify is a staple enterprise SAST platform in heavily regulated organizations requiring deep inter-procedural taint analysis and auditable compliance evidence.
- **Two Deployment Models**:
  - **Fortify SCA + Software Security Center (SSC)** (Self-Hosted): Runs `sourceanalyzer` locally on private build agents in two phases (**Translation** -> **Scan**), producing an `.fpr` (Fortify Project Results) artifact uploaded to SSC via `fortifyclient`. Ideal for air-gapped or private-VNet build pools.
  - **Fortify on Demand (FoD)** (`FortifyOnDemandStatic@8`): Managed SaaS static/dynamic assessment authenticated via an Azure DevOps FoD Service Connection and `BsiToken` (Build Server Integration token).
- **Pipeline Integration Strategy (Avoiding PR Bottlenecks)**:
  - Deep Fortify SCA scans on large monorepos can take 15–45 minutes. Run **fast PR feedback** with **SonarQube + Semgrep + Gitleaks** (< 5 min) on every pull request, and run **Fortify SCA/FoD** on `main` merge, release candidate branches, and nightly schedules as a **mandatory `UAT`/`PROD` promotion gate**.
  - Use `step-fortify-scan.yml` (`enableFortify: false` by default so dry-run pipelines emit `Skipped`, never a false green pass).
- **Audit Workbench & False-Positive Governance**:
  - Never disable Fortify rulepacks globally. AppSec engineers triage findings inside SSC/FoD (`Not an Issue`, `Suspicious`, `Exploitable`) with mandatory justification and work-item linkage; subsequent scans inherit audited suppressions via the `.fpr` merge history.

### 3.3 Checkmarx One (`CheckmarxAST@2` & `cx scan create`)
- **Authentication**: Configure an Azure DevOps **Checkmarx One Service Connection** using either an **API Key** or **OAuth Client ID + Secret** + regional Server Base URL (`https://ast.checkmarx.net` or `https://eu.ast.checkmarx.net`), assigned minimum `plugin-scanner` role.
- **Capabilities**: Unified AST platform covering **SAST**, **SCA** (`--sca-resolver` if offline dependencies exist), **IaC Security** (`--scan-types iac-security`), and **Containers** (subject to Checkmarx One licensing).
- **Thresholds & Audit Evidence**: Pass `--threshold sast-high=0;sca-critical=0` in `additionalParams`; capture the emitted `CHECKMARXAST_CXONESCANID` variable for compliance audit trails.
- **False-Positive & Suppression Governance**: Never suppress findings silently in code comments without an AppSec-approved triage state (`Not Exploitable` / `Proposed Not Exploitable`) in Checkmarx One with ticket ID and expiry date.

### 3.4 Snyk (`SnykSecurityScan@1`)
- **Authentication**: Configure a **Snyk Authentication** Service Connection storing the Snyk API Token (`serviceConnectionEndpoint`). Requires **Node.js and npm** on the agent (`NodeTool@0`).
- **Four Scan Modes & Licensing Reality**:
  - **Snyk Open Source (`testType: 'app'`)**: Scans `requirements.txt`, `package-lock.json`, `.csproj` dependencies.
  - **Snyk Code (`testType: 'code'`)**: SAST analysis (requires Snyk Code entitlement).
  - **Snyk Container (`testType: 'container'`)**: Scans Docker image + Dockerfile (`dockerImageName`, `targetFile`).
  - **Snyk IaC (`testType: 'command'`, `snyk iac test`)**: Scans Terraform/Bicep/Helm (advanced custom rules & license policies depend on Snyk plan tier).
- **Baseline vs. New Findings**: Use `--severity-threshold=high` and `snyk monitor` (`monitorWhen: 'always'`) to separate continuous drift alerting on `main` from PR-blocking new high/critical issues.

### 3.5 Secret Scanner Ecosystem & 4-Layer Defense-in-Depth

![Secret Scanning Defense-in-Depth & Credential Incident Lifecycle](../../../assets/whiteboards/secret_scanning_defense_in_depth.webp)

Relying on a single regex scanner leaves blind spots. Production platforms layer **4 controls** across the commit lifecycle:

| Tool | Primary Role | Detection Method | Live Credential Verification? | Best Placement | Strengths / Trade-offs |
|---|---|---|---|---|---|
| **Gitleaks (`v8.21+`)** | Fast open-source secret scanner | Regex + Shannon entropy + custom `.gitleaks.toml` | No | Pre-commit, PR diff, weekly full-history | Sub-second execution, zero external network calls, great custom rule support; requires allowlist hygiene |
| **TruffleHog (`v3+`)** | Verified secret detector | 700+ detectors + **active API verification** | **Yes** (`--only-verified`) | PR/release CI, scheduled org-wide sweeps | Eliminates false positives by proving whether a leaked key is *active*; requires controlled outbound egress or internal verifier |
| **GHAS / AzDO Push Protection** | Server-side pre-receive gate | Platform-native partner patterns + custom regex | Partner revocation alerts | `git push` (before commit enters remote) | Stops secrets *before* they touch remote `.git/objects`; requires GHAS / GHAS for Azure DevOps license |
| **`detect-secrets` (Yelp)** | Baseline-driven Python/repo scanner | Plugin heuristics + `.secrets.baseline` diff | No | Developer pre-commit + legacy repo onboarding | Ideal for adopting secret scanning on legacy repos without blocking on historical findings |

#### Mandatory Credential Incident Lifecycle (If a Real Secret Enters Git)
Deleting a secret in a follow-up commit **does not remediate a leak**—the secret remains permanently readable in `.git/objects` history!
1. **Layer 1 — Developer Pre-Commit**: [`.pre-commit-config.yaml`](../../.pre-commit-config.yaml) runs `gitleaks` (and optionally `detect-secrets`) locally before commit creation.
2. **Layer 2 — Server Push Protection**: Enable GitHub Push Protection or **GitHub Advanced Security for Azure DevOps** secret scanning so `git push` is rejected before objects land on the server.
3. **Layer 3 — Pull Request & Full-History CI**: `step-secret-scanners.yml` runs Gitleaks (`--redact`) plus optional TruffleHog (`--only-verified --fail`) on PRs and weekly `fetch-depth: 0` full-history scans.
4. **Layer 4 — Mandatory Leak Response (< 15 min SLA)**:
   - **Step 1 (Immediate)**: **Revoke and rotate** the leaked credential at the provider (Entra ID, Storage Account SAS/key, SQL password, ServiceNow token, PAT). Treat any pushed secret as permanently compromised.
   - **Step 2 (History Purge)**: Rewrite repository history using `git filter-repo --replace-text` (or BFG Repo-Cleaner) and coordinate force-push + fresh clones across all engineers (see [Runbook 05](../../reference/runbooks/05_ci_runner_credential_compromise_and_token_rotation.md)).
   - **Step 3 (Audit)**: Inspect Azure Activity Log / Entra Sign-in Logs / Key Vault Audit Logs for unauthorized usage during the exposure window.

### 3.6 IaC, Container, Lightweight SAST, Policy-as-Code & Artifact Gates
- **Trivy (Aqua)**: Single fast open-source CLI (`trivy fs`, `trivy config`, `trivy image`) covering OS/language CVEs, IaC misconfigurations, secrets, and CycloneDX/SPDX SBOM generation.
- **Checkov**: Deep static security & compliance scanner for Terraform, Bicep, ARM, Helm, and Kubernetes YAML mapped to CIS, PCI-DSS, and ISO 27001 controls.
- **Semgrep**: Ultra-fast AST-based SAST (`semgrep ci --config auto`) that catches injection, unsafe deserialization, and custom organization anti-patterns in seconds during PR validation.
- **OPA / Conftest**: Policy-as-Code written in Rego (`conftest test tfplan.json --policy policy/`), enforcing custom enterprise guardrails (e.g., *"no public Storage Accounts"*, *"mandatory cost-center tags"*, *"Private Endpoints required in PROD"*) before `terraform apply` or `kubectl apply`.
- **JFrog Artifactory / Xray (or Sonatype Nexus)**: Acts as the single internal proxy/cache for PyPI, Maven, npm, and Docker images—blocking unvetted public downloads, quarantining critical CVEs before they reach build agents, and storing signed immutable release bundles.

---

## 4. Supply-Chain & Pipeline Hardening Controls

- **CycloneDX SBOM, Cosign & SHA256 Integrity**: [`step-generate-release-manifest.yml`](../../projects/enterprise-azure-data-platform-devops/pipelines/templates/steps/step-generate-release-manifest.yml) generates `ebdp-sbom.cdx.json` and `checksums.sha256` during the single `Build` stage, verified in `Post_Deploy` before/after promotion; container images are signed with **Sigstore Cosign** (keyless OIDC).
- **Least-Privilege Service Connections & Pipeline Permissions**: Disable *"Grant access permission to all pipelines"* on every Service Connection, Variable Group, and Private Agent Pool.
- **Build Agent Security**: Prefer ephemeral Microsoft-hosted or Managed DevOps Pools (or Packer + Ansible hardened private pools; see [Module 15](../15_ansible_configuration_management_and_automation/README.md)) that wipe disk state after every job.
- **Secure Artifact Retention**: Retain signed `PROD` artifacts and SBOMs for regulatory audit windows (1–7 years in immutable storage / Artifactory), while expiring intermediate `DEV`/PR artifacts in 14–30 days.

---

## 5. Severity Blocking & Exception Governance Policy

See **[`security-exception-policy.md`](./security-exception-policy.md)** for the full blocking matrix (`CRITICAL`/`HIGH`/`MEDIUM`/`LOW`) and mandatory exception schema (`Owner`, `Justification`, `Compensating Control`, `Expiry Date <= 90 days`, `AppSec Approver`), and **[`azure-pipelines-devsecops.yml`](./azure-pipelines-devsecops.yml)** for the complete standalone DevSecOps reference pipeline.

---

## 6. Interview & Architecture Talking Points (Staff / Principal Bar)

1. **Why run both SonarQube and Fortify / Checkmarx?** SonarQube excels at **developer-facing code quality** (Clean as You Code, cognitive complexity, duplication, coverage) with fast PR feedback, whereas Fortify SCA / Checkmarx One perform **deep inter-procedural taint analysis** and produce AppSec compliance audit trails. Layer fast gates (SonarQube + Semgrep + Gitleaks) on PRs and deep SAST (Fortify/Checkmarx) on `main`/release gates.
2. **How do you prevent security gates from killing developer velocity?** Run scanners in parallel fan-out jobs, enforce **New Code / incremental** blocking on PRs so legacy debt doesn't halt merges, use **TruffleHog `--only-verified`** to cut secret false-positive noise, and require time-boxed (<=90-day) AppSec exceptions rather than ad-hoc pipeline bypasses.
3. **Why is `git revert` useless for a leaked secret?** Git is content-addressable; the original commit blob stays in `.git/objects` and reflogs. Always **revoke/rotate first (< 15 min)**, then purge history (`git filter-repo`), then audit access logs—and prevent future leaks with **Push Protection** at the server boundary.
4. **Why never fake a green build when a scanner license is disabled?** Silent green passes create compliance blind spots. Every optional scanner template in this repo emits `##vso[task.complete result=Skipped;]` with a warning when disabled, verified by automated CI tests.

---

## 7. Official Documentation References (Verified 2026-12-08)

- [SonarSource Docs: Azure Pipelines Integration (`SonarQubePrepare@8` / `SonarCloudPrepare@3`)](https://docs.sonarsource.com/sonarqube/latest/analyzing-source-code/ci/azure-pipelines/)
- [OpenText Fortify Documentation (Fortify SCA, SSC & Fortify on Demand)](https://www.microfocus.com/documentation/fortify-static-code-analyzer-and-tools/)
- [Checkmarx Docs: Checkmarx One Azure DevOps Plugin (`CheckmarxAST@2`)](https://docs.checkmarx.com/)
- [Snyk Docs: Azure Pipelines Integration (`SnykSecurityScan@1`)](https://github.com/snyk/snyk-azure-pipelines-task)
- [Gitleaks Official Documentation](https://github.com/gitleaks/gitleaks) & [TruffleHog Official Documentation](https://github.com/trufflesecurity/trufflehog)
- [Aqua Trivy Documentation](https://trivy.dev/) & [Checkov Documentation](https://www.checkov.io/) & [Open Policy Agent / Conftest](https://www.conftest.dev/)
- [CycloneDX SBOM Standard](https://cyclonedx.org/specification/overview/)
