# Chapter 04 — Azure DevOps YAML CI/CD & DevSecOps Production Lifecycle Story

> **Canonical Spine:** [`00_platform_spine_and_architecture.md`](00_platform_spine_and_architecture.md) · **Parent Index:** [`README.md`](README.md)  
> **Architecture Visuals:** [Enterprise DevSecOps Scanner Pipeline](../assets/whiteboards/enterprise_devsecops_scanner_pipeline.webp) · [Secret Scanning Defense-in-Depth](../assets/whiteboards/secret_scanning_defense_in_depth.webp) · [Lakehouse CI/CD Promotion Lifecycle](../assets/whiteboards/lakehouse_cicd_promotion_lifecycle_architecture.webp)  
> **FinScale Scope:** Zero-Trust DevSecOps control plane orchestrating **Bicep IaC**, **ADF ARM templates (`PrePostDeploymentScript.ps1`)**, **SQL Server `.dacpac` (`SqlPackage`)**, **Databricks `.whl` + Asset Bundles (`DABs`)**, **Power BI `.pbip`/TMDL**, and **Microsoft Fabric (`fabric-cicd`)** across `DEV`, `UAT`, and `PROD` using **OIDC Workload Identity Federation (WIF)** with zero static secrets.

---

## Interview Story Framing (60-Second & 3-Minute Walkthroughs)

### 60-Second Executive Pitch

> "At FinScale, I architected our unified **Azure DevOps YAML CI/CD and DevSecOps control plane** to deploy six tightly coupled data stacks—Bicep infrastructure, Azure Data Factory ARM packages, SQL Server `.dacpac` schemas, Databricks Python wheels and Asset Bundles (`DABs`), Power BI `.pbip`/TMDL models, and Microsoft Fabric `fabric-cicd` workspaces—from a single immutable **Build-Once, Promote-Everywhere** pipeline. We eliminated all static Service Principal client secrets and PAT tokens by migrating every Service Connection to **OIDC Workload Identity Federation (WIF)** backed by Entra ID Federated Identity Credentials. Every Pull Request passes a 5-gate DevSecOps gauntlet—**Gitleaks** secret scanning, **SonarQube** quality gates, **Checkov** IaC compliance, **Trivy/`pip-audit`** CVE checks, and **CycloneDX SBOM** generation—before merging to `main`. Production promotion is enforced by **Protected Environments** and **Required Template (`extends:`)** checks on `PROD` Service Connections so feature branches can never bypass staging or exfiltrate `PROD` tokens. After surviving a Friday `SEV-1` release failure caused by a legacy `AADSTS7000215` expired SPN secret and an attempted branch-policy bypass, we institutionalized 100% keyless WIF, ephemeral Private-VNet VMSS build agents, and deterministic stateless vs. stateful rollback playbooks."

### 3-Minute Principal Architecture Walkthrough

1. **Zero-Trust Identity & Network Control Plane:** In `sub-finscale-nonprod` and `sub-finscale-prod`, ADLS Gen2, Key Vault, SQL Database/MI, and Databricks (`adb-finscale-pay-prod-uks`) block public internet access behind **Azure Private Endpoints**. While PR validation (`ruff`, `pytest`, `bicep build`, `Gitleaks`, `Checkov`) runs on fast Microsoft-hosted `ubuntu-24.04` agents, any deployment job touching private data-plane endpoints executes on an **ephemeral Self-Hosted VMSS Agent Pool** inside our Hub VNet (`vnet-finscale-hub-uks`). Every Azure Resource Manager service connection (`sc-ado-wif-finscale-uat`, `sc-ado-wif-finscale-prod`) uses **OIDC Workload Identity Federation**, exchanging a short-lived Azure DevOps JWT for an Entra ID access token—zero expiring client secrets in Variable Groups.
2. **Modular `extends:` Templates & Build-Once Artifact Flow:** Rather than letting teams copy-paste 800-line YAML files, all repositories inherit a versioned central governance template (`finscale-ci-templates@refs/tags/v2.4.0`) organized into `stages/`, `jobs/`, and `steps/` with strictly typed `parameters:`. CI builds **once** on `main`—compiling Bicep JSON, exporting ADF `ARMTemplateForFactory.json`, compiling `FinScale.ODS.dacpac`, building `finscale_lakehouse.whl` + validating `databricks.yml`, and packaging `.pbip`/TMDL + `fabric-cicd` directories into an immutable Pipeline Artifact. Downstream `UAT` and `PROD` `deployment:` jobs **never re-compile from Git**; they download the exact signed artifact and promote it identically.
3. **Shift-Left Quality & 5-Gate DevSecOps Enforcement:** Azure Repos branch policies on `main` enforce 2 peer approvals, linked work items, and a mandatory PR Validation Pipeline running `ruff`, `pytest`, `sqlfluff`, `bicep build`, `databricks bundle validate`, `dotnet build`, and `@microsoft/azure-data-factory-utilities validate`, layered alongside **Gitleaks**, **SonarQube**, **Checkov**, **Trivy + `pip-audit`**, and **CycloneDX SBOM** artifacts.
4. **Protected Promotion, FinOps & `SEV-1` Resilience:** `PROD` Service Connections enforce **Branch Control (`refs/heads/main` only)**, **Required Template (`extends:`)**, **CAB / Staff Engineer manual approval**, and **Business-Hours / Change-Ticket gates**. Stateless stacks (DABs, ADF, Power BI, Fabric) roll back deterministically by redeploying the pinned `N-1` CI artifact; stateful SQL schemas roll forward via Expand-and-Contract `.dacpac` fixes. Path filters, `Cache@2`, shallow clones (`fetchDepth: 1`), `strategy: matrix:` test sharding, and VMSS scale-to-zero cut CI/CD compute spend by **~65%** and PR feedback times from **22 minutes to under 6 minutes**.

### FinScale Multi-Stack CI/CD & Zero-Trust Control Plane

```mermaid
flowchart LR
    subgraph REPO["Azure Repos & Governance Templates"]
        PR["Feature Branch Pull Request"]
        MAIN["Protected main Branch (2 Reviewers + Build Gate)"]
        TPL["Central Repo finscale-ci-templates (Locked extends Templates)"]
    end

    subgraph HOSTED["Microsoft-Hosted Pool (ubuntu-24.04)"]
        SEC["5-Gate DevSecOps (Gitleaks, SonarQube, Checkov, Trivy, SBOM)"]
        CI["Build-Once CI (Bicep, ADF ARM, .dacpac, .whl, .pbip, fabric-cicd)"]
        ART["Immutable Pipeline Artifact (Signed Release Bundle)"]
    end

    subgraph ENTRA["Entra ID & Azure DevOps Protected Resources"]
        WIF["OIDC Workload Identity Federation (Zero Client Secrets)"]
        ENV["Protected Environments (finscale-uat & finscale-prod CAB Gate)"]
    end

    subgraph VMSS["Self-Hosted Private VNet VMSS Pool (Hub VNet)"]
        CDUAT["Deploy UAT (deployment runOnce + Synthetic Smoke)"]
        CDPROD["Deploy PROD (Private Link Targets Only)"]
    end

    PR -->|"PR Validation Trigger"| SEC
    SEC -->|"Zero Critical Findings"| CI
    MAIN -->|"CI Trigger (Pinned extends)"| SEC
    TPL -.->|"Required Template Check"| ENV
    CI -->|"PublishPipelineArtifact"| ART
    ART -->|"Download Artifact (No Checkout)"| CDUAT
    CDUAT -->|"Smoke Pass + CAB Approval"| ENV
    ENV -->|"Issue Short-Lived OIDC JWT"| WIF
    WIF -->|"Scoped Entra Access Token"| CDPROD
    ART -->|"Exact Same Artifact Hash"| CDPROD
```

---

## Stage 1 — Provisioning & Configuration

### Protected Environments, Service Connections (OIDC WIF) & Variable Groups

FinScale isolates `DEV`, `UAT`, and `PROD` inside Azure DevOps project **`FinScale-DataPlatform`** using **Environment checks**, **OIDC Workload Identity Federation Service Connections**, and **Key Vault–backed Variable Groups**:

1. **Protected Environments (`finscale-dev`, `finscale-uat`, `finscale-prod`):**
   * `finscale-uat`: Automated deployment from `refs/heads/main`; enforces **Branch Control (`refs/heads/main`)** and **Required Template** check.
   * `finscale-prod`: Enforces **5 stacked checks**—**Approvals** (2 Staff Data Engineers / Release CAB, requester cannot self-approve), **Branch Control (`refs/heads/main` only)**, **Required Template** (`finscale-ci-templates/stages/promote-platform.yml`), **Business Hours** (`Mon–Thu 07:00–16:00 UTC` with emergency override audit), and an **Invoke Azure Function** gate verifying an approved ServiceNow Change Request (`CHG*`) state.
2. **Zero-Secret Service Connections (OIDC WIF):**
   * `sc-ado-wif-finscale-uat` maps via Federated Identity Credential to Entra ID identity `sp-ado-wif-finscale-uat` (scoped to `rg-finscale-pay-uat-uks`).
   * `sc-ado-wif-finscale-prod` maps via Federated Identity Credential to `sp-ado-wif-finscale-prod` (scoped strictly to `rg-finscale-pay-prod-uks` and `sub-finscale-prod`).
   * Neither service connection stores a `client_secret` or certificate. Azure DevOps requests an OIDC JWT (`api://AzureADTokenExchange`) per job and Entra ID verifies the exact `issuer` and `subject` (`sc://finscale-org/FinScale-DataPlatform/sc-ado-wif-finscale-prod`).
3. **Azure Key Vault–Linked Variable Groups:**
   * `vg-finscale-uat` and `vg-finscale-prod` bind to `kv-finscale-pay-{env}-uks` solely for environment metadata and legacy third-party API endpoints—**never** SPN secrets or Databricks PATs. `Allow access to all pipelines` is explicitly **disabled**, requiring per-pipeline authorization.

```bicep
// infra/bicep/modules/ado_wif_identity.bicep
// Provisions Entra User-Assigned Managed Identity + OIDC Federated Credential for Azure DevOps
param env string // 'uat' | 'prod'
param location string = 'uksouth'
param adoOrgId string
param adoOrgName string = 'finscale-org'
param adoProjectName string = 'FinScale-DataPlatform'

var serviceConnectionName = 'sc-ado-wif-finscale-${env}'
var identityName = 'mi-ado-wif-finscale-${env}-uks'

resource wifIdentity 'Microsoft.ManagedIdentity/userAssignedIdentities@2023-01-31' = {
  name: identityName
  location: location
}

resource adoFederatedCredential 'Microsoft.ManagedIdentity/userAssignedIdentities/federatedIdentityCredentials@2023-01-31' = {
  parent: wifIdentity
  name: 'fc-${serviceConnectionName}'
  properties: {
    audiences: [
      'api://AzureADTokenExchange'
    ]
    issuer: 'https://vstoken.dev.azure.com/${adoOrgId}'
    subject: 'sc://${adoOrgName}/${adoProjectName}/${serviceConnectionName}'
  }
}

output clientId string = wifIdentity.properties.clientId
output principalId string = wifIdentity.properties.principalId
```

### Microsoft-Hosted (`ubuntu-24.04`) vs. Self-Hosted Private VNet Agent Pool (`VMSS`)

Because FinScale disables public network access on `UAT`/`PROD` Azure SQL, ADLS Gen2, Key Vault, and Databricks (`Private Link`), Microsoft-hosted agents running on public Azure IPs **cannot** deploy `.dacpac`, upload DABs artifacts, or run `fabric-cicd` private checks against `PROD`. FinScale splits agent pools strictly by network trust boundary:

| Agent Pool | Hosted / Infra | Network Reachability | Assigned Workloads | Security & FinOps Guardrail |
| :--- | :--- | :--- | :--- | :--- |
| **`Azure Pipelines` (`ubuntu-24.04`)** | Ephemeral Microsoft-managed VM | Public internet only (zero Hub VNet access) | PR validation (`ruff`, `pytest`, `sqlfluff`, `bicep build`, `Gitleaks`, `Checkov`, `Trivy`, `npm build export`), artifact compilation | Fresh clean VM per job; zero persistent state; zero `PROD` network line-of-sight |
| **`pool-finscale-priv-vmss`** | Ephemeral Azure VMSS inside `vnet-finscale-hub-uks` (`snet-ado-agents`) | Private DNS + Private Endpoints to SQL, ADLS Gen2, Key Vault, Databricks, Synapse | `UAT` and `PROD` `deployment:` stages (`SqlPackage`, `DABs`, `ADF ARM`, `fabric-cicd`, `.pbip` XMLA), private integration smoke tests | Ephemeral re-image after **every single job** (`Tear down after use`), NSG denies inbound internet, **scale-to-zero (`Standby = 0`)** off-hours |

---

## Stage 2 — Development & Core Engineering Patterns

### Modular YAML Template Architecture (`finscale-ci-templates`)

FinScale enforces a dedicated template repository (`finscale-ci-templates`) separate from application code (`finscale-lakehouse`), structured into composable layers:

```text
finscale-ci-templates/
├── stages/
│   ├── pr-validation-stage.yml      # Runs ruff, pytest, sqlfluff, Gitleaks, Checkov, Trivy
│   ├── build-platform-stage.yml     # Compiles Bicep, ADF ARM, .dacpac, .whl, .pbip, fabric-cicd
│   └── promote-env-stage.yml        # Protected deployment: job (runOnce) using OIDC WIF
├── jobs/
│   ├── devsecops-scan-job.yml       # Matrix/parallel SARIF security scanners
│   └── deploy-all-stacks-job.yml    # Deterministic ordered rollout + smoke verification
└── steps/
    ├── install-databricks-cli.yml   # Pinned setup-cli/main/install.sh
    └── oidc-token-exchange.yml      # AzureCLI@2 issuing short-lived SQL/Databricks/Fabric tokens
```

Key engineering patterns enforced across templates:
* **Strictly Typed `parameters:`:** Templates reject untyped magic strings—environment names use `values: [dev, uat, prod]`, boolean flags control optional deploy toggles, and `stepList` parameters allow safe extension hooks without breaking security invariants.
* **Compile-Time (`${{ }}`) vs. Runtime (`condition:`) Expressions:** Static template branching (`${{ if eq(parameters.deploySql, true) }}`) happens at pipeline compile time before agents start; dynamic promotion gates (`condition: and(succeeded(), eq(variables['Build.SourceBranch'], 'refs/heads/main'))`) evaluate runtime job outcomes.
* **Build Once, Promote Everywhere:** The `Build_Platform` stage compiles all 6 stack artifacts **once**, attaches a provenance manifest (`build-manifest.json` with Git SHA + CycloneDX SBOM), and publishes `finscale-release-bundle`. Downstream `deployment:` jobs **never** run `uv build`, `dotnet build`, or `npm run build` again—they download `finscale-release-bundle` directly.
* **`deployment:` Job Checkout Rule:** Unlike standard `job:` definitions, Azure DevOps `deployment:` jobs **do not automatically run `checkout: self`**. Either package every required deployment script (`PrePostDeploymentScript.ps1`, `databricks.yml`, `fabric_workspace/`) inside the CI Pipeline Artifact (FinScale's preferred immutable pattern) or add an explicit `- checkout: self` with `persistCredentials: false`.

### **Bad** vs. **Good** Pipeline Architecture

* **Bad Pattern (Copy-Pasted Inline YAML + Static Secret + Rebuild-Per-Stage):**
  An 800-line per-repo `azure-pipelines.yml` copied across teams that authenticates with a stored `$(ARM_CLIENT_SECRET)` variable group, checks out `main` again inside `Deploy_PROD`, and re-runs `pip install` / `uv build` / `npm build` before deploying to `PROD`:

```yaml
# BAD: Static secret, rebuild-in-PROD drift, and zero template governance
stages:
  - stage: Deploy_PROD
    jobs:
      - job: PushDirectToProd # Normal job: skips Environment approval/branch checks!
        pool: { vmImage: 'ubuntu-24.04' }
        steps:
          - script: |
              # Rebuilding in PROD means upstream PyPI/npm changes since UAT silently enter PROD!
              pip install finscale-deps
              uv build --wheel
              az login --service-principal -u "$(ARM_CLIENT_ID)" -p "$(ARM_CLIENT_SECRET)" --tenant "$(TENANT_ID)"
              databricks bundle deploy -t prod
```

*Why this fails in production:* (1) A normal `job:` bypasses `finscale-prod` Environment approvals; (2) `$(ARM_CLIENT_SECRET)` is a rotating outage bomb (`AADSTS7000215`) and exfiltration target; (3) rebuilding in `PROD` breaks **Build Once, Promote Everywhere**—the bits deployed to `PROD` are **not** the bits tested in `UAT`.

* **Good Pattern (Locked Central `extends:` Template + OIDC WIF + Immutable Artifact Promotion):**
  The repository's `azure-pipelines.yml` contains **only** a declarative `extends:` invocation pinned to a signed tag in `finscale-ci-templates`, ensuring `UAT` and `PROD` promote the exact CI artifact via OIDC WIF:

```yaml
# finscale-lakehouse/azure-pipelines.yml (GOOD: Consumer repo delegates to locked central template)
trigger:
  branches:
    include: [main]
  paths:
    include: [infra/**, adf/**, database/**, src/**, resources/**, pbi/**, fabric/**, databricks.yml]

pr:
  branches:
    include: [main]

resources:
  repositories:
    - repository: templates
      type: git
      name: FinScale-DataPlatform/finscale-ci-templates
      ref: refs/tags/v2.4.0 # Pinned immutable release tag

extends:
  template: stages/platform-lifecycle.yml@templates
  parameters:
    serviceName: finscale-payments-platform
    enableDevDeploy: true
    enableUatDeploy: true
    enableProdDeploy: true
```

```yaml
# finscale-ci-templates/stages/platform-lifecycle.yml (Multi-tool orchestrator excerpt)
parameters:
  - name: serviceName
    type: string
  - name: enableDevDeploy
    type: boolean
    default: true
  - name: enableUatDeploy
    type: boolean
    default: true
  - name: enableProdDeploy
    type: boolean
    default: true

stages:
  - stage: Validate_And_Build
    displayName: 'PR & CI: Security Gates + Build Immutable Bundle'
    jobs:
      - template: ../jobs/devsecops-scan-job.yml
      - job: BuildImmutableBundle
        dependsOn: DevSecOpsScan
        pool: { vmImage: 'ubuntu-24.04' }
        steps:
          - checkout: self
            fetchDepth: 1
            persistCredentials: false

          - task: UseDotNet@2
            inputs: { packageType: 'sdk', version: '8.0.x' }

          - task: NodeTool@0
            inputs: { versionSpec: '20.x' }

          - script: |
              set -euo pipefail
              # 1. Bicep IaC compilation
              mkdir -p "$(Build.ArtifactStagingDirectory)/bicep"
              az bicep build --file infra/bicep/main.bicep --outfile "$(Build.ArtifactStagingDirectory)/bicep/main.json"

              # 2. ADF ARM export (@microsoft/azure-data-factory-utilities)
              npm --prefix adf-ci ci
              npx @microsoft/azure-data-factory-utilities export \
                "$(System.DefaultWorkingDirectory)/adf" \
                "/subscriptions/$(DEV_SUB_ID)/resourceGroups/rg-finscale-pay-dev-uks/providers/Microsoft.DataFactory/factories/adf-finscale-pay-dev-uks" \
                "$(Build.ArtifactStagingDirectory)/adf-arm"

              # 3. SQL .dacpac compile
              dotnet build database/FinScale.ODS.sqlproj -c Release -o "$(Build.ArtifactStagingDirectory)/dacpac"

              # 4. Databricks Python wheel + DABs validation
              pip install uv
              curl -fsSL https://raw.githubusercontent.com/databricks/setup-cli/main/install.sh | sh
              uv sync --frozen --extra dev
              uv run ruff check src/ tests/
              uv run pytest -q tests/
              uv build --wheel --out-dir "$(Build.ArtifactStagingDirectory)/wheel"
              WHEEL_FILE=$(ls "$(Build.ArtifactStagingDirectory)"/wheel/*.whl | head -n 1)
              mkdir -p "$(Build.ArtifactStagingDirectory)/dabs"
              cp databricks.yml "$(Build.ArtifactStagingDirectory)/dabs/"
              cp -r resources "$(Build.ArtifactStagingDirectory)/dabs/resources"
              (cd "$(Build.ArtifactStagingDirectory)/dabs" && databricks bundle validate -t prod --var="wheel_path=${WHEEL_FILE}")

              # 5. Package Power BI (.pbip/TMDL) + Fabric (fabric-cicd) assets cleanly
              cp -r pbi "$(Build.ArtifactStagingDirectory)/pbi"
              cp -r fabric "$(Build.ArtifactStagingDirectory)/fabric"
            displayName: 'Compile & Validate All 6 Data Stack Artifacts'

          - publish: '$(Build.ArtifactStagingDirectory)'
            artifact: 'finscale-release-bundle'

  - ${{ if eq(parameters.enableDevDeploy, true) }}:
      - template: promote-env-stage.yml
        parameters:
          envName: 'dev'
          dependsOnStage: 'Validate_And_Build'
          adoEnvironment: 'finscale-dev'
          serviceConnection: 'sc-ado-wif-finscale-dev'
          agentPool: 'Azure Pipelines'
          vmImage: 'ubuntu-24.04'

  - ${{ if eq(parameters.enableUatDeploy, true) }}:
      - template: promote-env-stage.yml
        parameters:
          envName: 'uat'
          dependsOnStage: 'Deploy_dev'
          adoEnvironment: 'finscale-uat'
          serviceConnection: 'sc-ado-wif-finscale-uat'
          agentPool: 'pool-finscale-priv-vmss'

  - ${{ if eq(parameters.enableProdDeploy, true) }}:
      - template: promote-env-stage.yml
        parameters:
          envName: 'prod'
          dependsOnStage: 'Deploy_uat'
          adoEnvironment: 'finscale-prod' # Protected: CAB approval + Branch Control + Required Template
          serviceConnection: 'sc-ado-wif-finscale-prod'
          agentPool: 'pool-finscale-priv-vmss'
```

---

## Stage 3 — Testing & Quality Verification

### PR Build Validation Gate (`pr:` Trigger + Branch Policies)

Azure Repos Branch Policies on `main` enforce **2 reviewer sign-offs**, **Comment Resolution**, **Linked Work Item**, and a **mandatory Build Validation pipeline** that runs every stack linter and compiler before merge is allowed:

| Stack | PR Validation Tooling | What It Catches Before Merge |
| :--- | :--- | :--- |
| **Python / PySpark** | `ruff check`, `mypy --strict`, `pytest` (with `chispa` Spark fixtures) | Logic regressions, schema drift, missing type annotations, unused imports |
| **SQL Server (`.sqlproj`)** | `sqlfluff lint --dialect tsql`, `dotnet build`, `tSQLt` container suite | `NOLOCK` leaks, unsafe `DROP` / narrowing casts, stored procedure regressions |
| **Bicep IaC** | `az bicep lint` + `az bicep build` + `az deployment group what-if` (against `DEV`) | Invalid API versions, missing Private Endpoint bindings, unintended resource destruction |
| **Azure Data Factory** | `npx @microsoft/azure-data-factory-utilities validate` | Broken `@pipeline()` expressions, missing Linked Services, cyclic dependencies |
| **Databricks DABs** | `databricks bundle validate -t prod --var="wheel_path=..."` | Invalid cluster policy tags, missing `run_as` SPN, broken `python_wheel_task` entrypoints |
| **Power BI & Fabric** | TMDL syntax parser (`pbi-tools` / Tabular Editor CLI BPA) + `fabric-cicd` dry-run | Broken DAX measures, unsupported DirectQuery fallback expressions, invalid Lakehouse GUID tokens |

### 5-Gate DevSecOps Scanner Pipeline

As illustrated in [Enterprise DevSecOps Scanner Pipeline](../assets/whiteboards/enterprise_devsecops_scanner_pipeline.webp), FinScale blocks any PR failing security or compliance thresholds across five automated gates:

1. **Gitleaks (Secret Detection):** Scans commit diffs (`gitleaks protect --staged` locally + `gitleaks detect --log-opts` in PR CI) for Entra secrets, SAS signatures, API keys, and connection strings.
2. **SonarQube (SAST & Coverage):** Enforces FinScale's Quality Gate (`>= 80%` new-code unit test coverage, `0` Blocker/Critical security hotspots, zero SQL injection string concatenation).
3. **Checkov (IaC Policy-as-Code):** Audits compiled Bicep/ARM templates against CIS Azure benchmarks (`CKV_AZURE_35` storage network default deny, `CKV_AZURE_44` TLS 1.2+, `CKV_AZURE_109` Key Vault firewall enabled).
4. **Trivy & `pip-audit` (Supply-Chain & CVE Gate):** Scans Python wheels, `uv.lock`, `package-lock.json`, and CI runner container images (`--severity HIGH,CRITICAL --exit-code 1`).
5. **CycloneDX SBOM (`cyclonedx-py` / `trivy fs --format cyclonedx`):** Generates a machine-readable Software Bill of Materials (`sbom.cdx.json`) archived alongside `finscale-release-bundle` for regulatory auditability.

```yaml
# finscale-ci-templates/jobs/devsecops-scan-job.yml
jobs:
  - job: DevSecOpsScan
    displayName: '5-Gate DevSecOps & SARIF Security Checks'
    pool:
      vmImage: 'ubuntu-24.04'
    timeoutInMinutes: 15
    steps:
      - checkout: self
        fetchDepth: 0 # Full commit depth required for Gitleaks diff history
        persistCredentials: false

      - script: |
          set -euo pipefail
          # Gate 1: Gitleaks Secret Scan (write SARIF directly to ArtifactStagingDirectory)
          docker run --rm \
            -v "$(Build.SourcesDirectory):/repo:ro" \
            -v "$(Build.ArtifactStagingDirectory):/out" \
            zricethezav/gitleaks:v8.21.2 \
            detect --source="/repo" --redact --report-format=sarif --report-path="/out/gitleaks.sarif" --exit-code 1

          # Gate 2: Checkov IaC Compliance Scan on Bicep & ARM
          pip install --no-cache-dir uv checkov==3.2.300 pip-audit==2.7.3 cyclonedx-bom==4.6.0
          checkov -d "$(Build.SourcesDirectory)/infra/bicep" \
            --framework bicep --soft-fail-on LOW,MEDIUM --hard-fail-on HIGH,CRITICAL \
            -o sarif --output-file-path "$(Build.ArtifactStagingDirectory)"

          # Gate 3: Trivy FS + uv.lock-aligned pip-audit CVE Gate
          trivy fs "$(Build.SourcesDirectory)" --scanners vuln,misconfig \
            --severity HIGH,CRITICAL --exit-code 1 --format sarif \
            -o "$(Build.ArtifactStagingDirectory)/trivy.sarif"
          uv export --frozen --no-hashes -o "$(Build.ArtifactStagingDirectory)/requirements-lock.txt"
          pip-audit -r "$(Build.ArtifactStagingDirectory)/requirements-lock.txt" --strict

          # Gate 4: CycloneDX SBOM Generation
          cyclonedx-py environment -o "$(Build.ArtifactStagingDirectory)/sbom.cdx.json"
        displayName: 'Run Gitleaks, Checkov, Trivy, pip-audit & CycloneDX SBOM'

      - task: PublishBuildArtifacts@1
        condition: always()
        inputs:
          PathtoPublish: '$(Build.ArtifactStagingDirectory)'
          ArtifactName: 'CodeAnalysisLogs' # Surfaced in Azure DevOps Advanced Security / SARIF viewer
```

---

## Stage 4 — CI/CD & Production Deployment

### Multi-Stage Promotion (`deployment:` Job + `runOnce`) & OIDC WIF Execution

`promote-env-stage.yml` executes inside a `deployment:` job (`strategy: runOnce:`) bound to the protected `finscale-prod` Environment. Notice three critical production invariants:
1. **`deployment:` job skips `checkout: self`:** It only downloads `finscale-release-bundle` from CI, guaranteeing no unreviewed repository drift sneaks in.
2. **Scoped OIDC Tokens Per Stack:** `AzureCLI@2` exchanges the federated Azure DevOps OIDC token for resource-scoped Entra ID tokens—`https://database.windows.net/` for `SqlPackage`, `2ff814a6-3304-4ab8-85cb-cd0e6f879c1d` for Databricks DABs, and `https://api.fabric.microsoft.com` for `fabric-cicd` / Power BI XMLA.
3. **Deterministic Rollout Order + Post-Deploy Smoke Check:** Infrastructure (`Bicep`) → Database Schema (`.dacpac` with `/p:DatabaseLockTimeout=10`) → ADF (`PrePostDeploymentScript.ps1` pre-deploy stop triggers → ARM deploy → post-deploy restart triggers) → Databricks (`DABs`) → Fabric (`fabric-cicd`) → Power BI (`.pbip`/XMLA) → **Synthetic Smoke Gate**.

```yaml
# finscale-ci-templates/stages/promote-env-stage.yml
parameters:
  - name: envName
    type: string
  - name: dependsOnStage
    type: string
  - name: adoEnvironment
    type: string
  - name: serviceConnection
    type: string
  - name: agentPool
    type: string
  - name: vmImage
    type: string
    default: ''

stages:
  - stage: Deploy_${{ parameters.envName }}
    displayName: 'Promote Immutable Bundle to ${{ upper(parameters.envName) }}'
    dependsOn: ${{ parameters.dependsOnStage }}
    condition: and(succeeded(), eq(variables['Build.SourceBranch'], 'refs/heads/main'))
    jobs:
      - deployment: DeployPlatform_${{ parameters.envName }}
        environment: ${{ parameters.adoEnvironment }}
        timeoutInMinutes: 30
        pool:
          ${{ if ne(parameters.vmImage, '') }}:
            vmImage: ${{ parameters.vmImage }}
          ${{ else }}:
            name: ${{ parameters.agentPool }}
        strategy:
          runOnce:
            deploy:
              steps:
                # Note: deployment jobs skip checkout:self by default; only CI bundle is downloaded.
                - download: current
                  artifact: 'finscale-release-bundle'

                - task: AzureCLI@2
                  displayName: '1. Deploy Bicep + SQL .dacpac + Databricks DABs + Fabric via OIDC WIF'
                  inputs:
                    azureSubscription: ${{ parameters.serviceConnection }}
                    scriptType: 'bash'
                    scriptLocation: 'inlineScript'
                    inlineScript: |
                      set -euo pipefail
                      BUNDLE="$(Pipeline.Workspace)/finscale-release-bundle"
                      ENV="${{ parameters.envName }}"
                      RG="rg-finscale-pay-${ENV}-uks"

                      # A. Bicep Incremental IaC Rollout
                      az deployment group create \
                        --resource-group "${RG}" \
                        --template-file "${BUNDLE}/bicep/main.json" \
                        --parameters env="${ENV}"

                      # B. SQL .dacpac Publish via Entra OIDC Token (zero passwords)
                      SQL_TOKEN=$(az account get-access-token --resource https://database.windows.net/ --query accessToken -o tsv)
                      sqlpackage /Action:Publish \
                        /SourceFile:"${BUNDLE}/dacpac/FinScale.ODS.dacpac" \
                        /TargetServerName:"sql-finscale-pay-${ENV}-uks.database.windows.net" \
                        /TargetDatabaseName:"sqldb-finscale-ods-${ENV}" \
                        /AccessToken:"${SQL_TOKEN}" \
                        /p:BlockOnPossibleDataLoss=True \
                        /p:DropObjectsNotInSource=False \
                        /p:DatabaseLockTimeout=10 \
                        /p:ExcludeObjectTypes="Users;RoleMembership;Logins"

                      # C. Databricks DABs Deploy with Immutable CI Wheel
                      curl -fsSL https://raw.githubusercontent.com/databricks/setup-cli/main/install.sh | sh
                      export DATABRICKS_TOKEN=$(az account get-access-token \
                        --resource 2ff814a6-3304-4ab8-85cb-cd0e6f879c1d --query accessToken -o tsv)
                      WHEEL_FILE=$(ls "${BUNDLE}"/wheel/*.whl | head -n 1)
                      (cd "${BUNDLE}/dabs" && databricks bundle deploy -t "${ENV}" --var="wheel_path=${WHEEL_FILE}")

                      # D. Microsoft Fabric & Power BI (.pbip/TMDL) Deploy via OIDC AzureCliCredential + fabric-cicd SDK
                      export BUNDLE ENV
                      FABRIC_WORKSPACE_ID="$(FABRIC_WORKSPACE_ID)" python3 - <<'PY'
                      import os
                      from azure.identity import AzureCliCredential
                      from fabric_cicd import FabricWorkspace, publish_all_items

                      workspace = FabricWorkspace(
                          workspace_id=os.environ["FABRIC_WORKSPACE_ID"],
                          repository_directory=f"{os.environ['BUNDLE']}/fabric",
                          environment=os.environ["ENV"].upper(),
                          token_credential=AzureCliCredential(),
                      )
                      publish_all_items(workspace)
                      PY

                - task: AzurePowerShell@5
                  displayName: '2. Pre-Deploy: Stop Active ADF Triggers'
                  inputs:
                    azureSubscription: ${{ parameters.serviceConnection }}
                    ScriptType: 'FilePath'
                    ScriptPath: '$(Pipeline.Workspace)/finscale-release-bundle/adf-arm/PrePostDeploymentScript.ps1'
                    ScriptArguments: >
                      -armTemplate "$(Pipeline.Workspace)/finscale-release-bundle/adf-arm/ARMTemplateForFactory.json"
                      -ResourceGroupName "rg-finscale-pay-${{ parameters.envName }}-uks"
                      -DataFactoryName "adf-finscale-pay-${{ parameters.envName }}-uks"
                      -predeployment $true
                      -deleteDeployment $false
                    azurePowerShellVersion: 'LatestVersion'

                - task: AzureResourceManagerTemplateDeployment@3
                  displayName: '3. Deploy ADF ARM Template'
                  inputs:
                    deploymentScope: 'Resource Group'
                    azureResourceManagerConnection: ${{ parameters.serviceConnection }}
                    resourceGroupName: 'rg-finscale-pay-${{ parameters.envName }}-uks'
                    location: 'UK South'
                    templateLocation: 'Linked artifact'
                    csmFile: '$(Pipeline.Workspace)/finscale-release-bundle/adf-arm/ARMTemplateForFactory.json'
                    csmParametersFile: '$(Pipeline.Workspace)/finscale-release-bundle/adf-arm/ARMTemplateParametersForFactory.json'

                - task: AzurePowerShell@5
                  displayName: '4. Post-Deploy: Purge Orphaned ADF Resources & Restart Triggers'
                  inputs:
                    azureSubscription: ${{ parameters.serviceConnection }}
                    ScriptType: 'FilePath'
                    ScriptPath: '$(Pipeline.Workspace)/finscale-release-bundle/adf-arm/PrePostDeploymentScript.ps1'
                    ScriptArguments: >
                      -armTemplate "$(Pipeline.Workspace)/finscale-release-bundle/adf-arm/ARMTemplateForFactory.json"
                      -ResourceGroupName "rg-finscale-pay-${{ parameters.envName }}-uks"
                      -DataFactoryName "adf-finscale-pay-${{ parameters.envName }}-uks"
                      -predeployment $false
                      -deleteDeployment $true
                    azurePowerShellVersion: 'LatestVersion'

                - task: AzureCLI@2
                  displayName: '5. Post-Deploy Canary & Smoke Verification'
                  inputs:
                    azureSubscription: ${{ parameters.serviceConnection }}
                    scriptType: 'bash'
                    scriptLocation: 'inlineScript'
                    inlineScript: |
                      set -euo pipefail
                      ENV="${{ parameters.envName }}"
                      # Fail release gate if any ADF trigger remained Stopped after post-deploy restart
                      STOPPED=$(az datafactory trigger list \
                        --resource-group "rg-finscale-pay-${ENV}-uks" \
                        --factory-name "adf-finscale-pay-${ENV}-uks" \
                        --query "[?properties.runtimeState!='Started'].name" -o tsv)
                      if [[ -n "$STOPPED" ]]; then
                        echo "ERROR: Stopped ADF triggers detected after rollout: ${STOPPED}" >&2
                        exit 1
                      fi
```

### Deterministic Rollback Matrix (Stateless vs. Stateful)

| Stack | Rollback Class | Exact Recovery Action | Why Naive Rollback Fails |
| :--- | :--- | :--- | :--- |
| **Databricks DABs, ADF ARM, Power BI `.pbip`, Fabric `fabric-cicd`** | **Stateless / Declarative** | Re-run/promote the pinned **`N-1` immutable CI artifact** (or Git release tag `v2.3.9`) through the protected `Deploy_PROD` pipeline | Rebuilding from an old branch risks dependency drift; re-deploying the archived `N-1` artifact is deterministic |
| **SQL Server `.dacpac`** | **Stateful Schema** | **Forward-Fix Only:** Revert stored-procedure code via forward `.dacpac` (`Release N+1`) or run Expand-and-Contract; **never** redeploy `N-1.dacpac` with `DropObjectsNotInSource=True` | Redeploying `N-1` drops new columns/tables written since `Release N`, permanently destroying live financial records |
| **Delta Lake Tables (`Silver`/`Gold`)** | **Stateful Data** | Execute `RESTORE TABLE finscale_prod.silver.payment_settlements TO VERSION AS OF <pre_release_version>` after rolling back the DABs `.whl` | Rolling back code without restoring corrupted Delta state leaves downstream Fabric Direct Lake dashboards serving bad totals |

---

## Stage 5 — Security & Governance Hardening

### Zero-Secret OIDC Flow, `Required Template` & Least-Privilege `System.AccessToken`

1. **OIDC Workload Identity Federation (Zero Static Secrets):** During job initialization, the Azure DevOps agent requests a signed OIDC ID token from the Azure DevOps OIDC endpoint (`System.OidcRequestUri`) containing claims `iss`, `sub` (`sc://finscale-org/FinScale-DataPlatform/sc-ado-wif-finscale-prod`), and `aud` (`api://AzureADTokenExchange`). `AzureCLI@2` exchanges that short-lived JWT at Entra ID's `/oauth2/v2.0/token` endpoint for an Azure AD access token valid for ~60 minutes—eliminating SPN rotation outages and stored credentials entirely.
2. **`Required Template` Enforcement on `PROD` Resources:** Simply putting `extends:` in `azure-pipelines.yml` does **not** prevent an engineer from creating a second pipeline `rogue.yml` on a branch that references `sc-ado-wif-finscale-prod`. FinScale configures the **Required Template** check directly inside **Project Settings → Service Connections (`sc-ado-wif-finscale-prod`) → Approvals and checks** and **Environments (`finscale-prod`)**, mandating `finscale-ci-templates/stages/platform-lifecycle.yml@refs/tags/v2.4.0`. Without that exact `extends:` lineage, Azure DevOps **refuses to issue the OIDC token**.
3. **`System.AccessToken` Scope & `persistCredentials: false`:**
   * Enable **Limit job authorization scope to current project for non-release pipelines** and **Protect access to repositories in YAML pipelines** in Project Settings so pipelines cannot silently clone unrelated org repos.
   * Every `checkout: self` explicitly sets `persistCredentials: false` (never leaving the Git OAuth bearer token inside `.git/config` where third-party npm/pip build scripts could read it).
4. **Locked Variable Groups & Secure Files:** All `Variable Groups` and `Secure Files` turn OFF `Allow access to all pipelines` and require explicit admin approval per pipeline definition.

### 4-Layer Secret Defense-in-Depth & `< 15-Minute` Rotation Playbook

As shown in [Secret Scanning Defense-in-Depth](../assets/whiteboards/secret_scanning_defense_in_depth.webp), secret hygiene operates across four concentric rings:

```mermaid
flowchart LR
    L1["Layer 1: Local Dev pre-commit Gitleaks Hook"] -->|"Blocks Commit Locally"| L2["Layer 2: PR Gitleaks + Azure Repos Push Protection"]
    L2 -->|"Blocks Merge to main"| L3["Layer 3: Nightly Deep-History & Pipeline Log Scrub"]
    L3 -->|"Alerts Security Ops"| L4["Layer 4: Under 15-Min Incident Rotation Playbook"]
```

* **Layer 1 (Developer Workstation):** Mandatory `.pre-commit-config.yaml` runs `gitleaks protect --staged` before a commit ever leaves the laptop.
* **Layer 2 (PR Gate & Push Protection):** Azure Repos Push Protection + PR CI `gitleaks detect` block any secret from reaching `main`.
* **Layer 3 (Deep Audit):** Nightly scheduled job scans full Git history (`fetchDepth: 0`) and Azure DevOps pipeline diagnostic logs for accidental token prints (`##[debug]` exposure).
* **Layer 4 (`< 15-Minute` Incident Rotation Playbook):** If a legacy credential or SAS token ever leaks: (1) immediately revoke/delete the credential (`az ad sp credential delete` or regenerate ADLS/Key Vault version), (2) invalidate active Entra refresh tokens (`az rest --method POST ... revokeSignInSessions`), (3) purge Git history with `git filter-repo` + force-push protected recovery, and (4) audit Azure Activity + Key Vault diagnostic logs for unauthorized access within the exposure window.

---

## Stage 6 — Performance, Scale & FinOps Tuning

### Cutting CI/CD Wall-Clock Time (`22 min` → `< 6 min`) & Agent Spend (`~65%`)

1. **`Cache@2` for Dependencies:** Caching `~/.cache/uv`, `adf-ci/node_modules`, and NuGet packages keyed on lockfile hashes (`uv.lock`, `package-lock.json`, `packages.lock.json`) eliminates repeated multi-hundred-MB downloads on ephemeral `ubuntu-24.04` runners:

```yaml
- task: Cache@2
  displayName: 'Cache uv & npm Dependencies'
  inputs:
    key: 'deps | "$(Agent.OS)" | uv.lock | adf-ci/package-lock.json'
    restoreKeys: |
      deps | "$(Agent.OS)"
    path: '$(Pipeline.Workspace)/.cache'
```
2. **Monorepo Path Filters (`paths: include:`):** Editing `database/stored_procs/**` should not trigger a 10-minute Databricks wheel + Power BI `.pbip` pipeline. Each domain pipeline (or stage template condition via `git diff --name-only`) skips unaffected stacks while preserving full-platform runs on shared `infra/**` or `finscale-ci-templates` changes.
3. **Parallel `strategy: matrix:` Test Execution:** Splitting unit tests, Spark `chispa` suites, and `tSQLt` checks across `maxParallel: 4` matrix shards cuts PR feedback from **22 minutes to 5.5 minutes**.
4. **Shallow Clones (`fetchDepth: 1`):** Build and deploy jobs use `fetchDepth: 1` (downloading only the single commit snapshot instead of 4+ years of Git history), reserving `fetchDepth: 0` strictly for the dedicated Gitleaks security-scan job.
5. **`timeoutInMinutes` Guardrails:** Every CI job sets `timeoutInMinutes: 15` (deploy jobs `30`) with `cancelTimeoutInMinutes: 2`. A hung `SqlPackage` lock or stalled pytest fixture terminates cleanly instead of holding a paid Microsoft-hosted parallel job or VMSS instance for Azure DevOps's default `60 minutes`.
6. **Self-Hosted VMSS Ephemeral Scale-to-Zero Rules:** `pool-finscale-priv-vmss` configures **`Standby agent count = 0`** outside UK business hours (`19:00–07:00 UTC`), **`Max instances = 6`**, and **`Delay in minutes before deleting excess idle agents = 15`**. Ephemeral VMSS runners spin up in ~90 seconds on demand during `UAT`/`PROD` merges and scale straight back to `0` compute cost overnight—saving **~65%** compared to running dedicated permanent jumpbox VMs 24/7.

---

## Stage 7 — Production SEV-1 War Story (Incident & Recovery)

### Incident Timeline: Friday `16:40 UTC` `PROD` Release Collapse (`AADSTS7000215` + Branch Bypass Attempt)

* **Context:** Prior to completing FinScale's Zero-Trust WIF migration, the legacy ADF + Databricks deployment pipeline still authenticated through an older Service Principal secret stored in a shared Variable Group (`ARM_PROD_SECRET`), and one legacy `UAT` service connection had not yet enabled the `Required Template` check.
* **Alert (`16:43 UTC`):** A Friday afternoon regulatory hotfix (`release-2026.11.14`) partially deployed `finscale-ods.dacpac`, paused ADF triggers via `PrePostDeploymentScript.ps1 -predeployment $true`, and then crashed abruptly on the Databricks DABs step with **`ERROR: AADSTS7000215: Invalid client secret provided`**—leaving `PROD` ADF triggers **stopped** ahead of the `17:00 UTC` intraday settlement batch! Worse, during scramble triage, a well-meaning engineer pushed a `hotfix/emergency-skip-uat` branch editing `azure-pipelines.yml` inline to bypass `UAT` and push directly to `PROD`.

```mermaid
sequenceDiagram
    autonumber
    participant Rel as Friday PROD Release (16:40 UTC)
    participant ADF as ADF Factory (adf-finscale-pay-prod-uks)
    participant Entra as Microsoft Entra ID
    participant Dev as On-Call Engineer (Hotfix Branch)
    participant ADO as Azure DevOps Protected Checks
    participant Lead as Staff Platform Engineer

    Rel->>ADF: Run PrePostDeploymentScript (Pause all PROD triggers)
    ADF-->Rel: Triggers stopped for ARM deployment
    Rel->>Entra: Authenticate Databricks step using legacy ARM_PROD_SECRET
    Entra-->Rel: Reject with AADSTS7000215 (12-month SPN secret expired at 16:00 UTC)
    Note over Rel,ADF: PROD pipeline aborts mid-release leaving ADF triggers Stopped
    Dev->>ADO: Push hotfix/emergency-skip-uat branch removing UAT stage
    ADO->>ADO: Evaluate Branch Control and Required Template on finscale-prod
    ADO-->Dev: BLOCKED (refs/heads/main and extends template check failed)
    Lead->>Entra: Inspect Sign-in Logs and Azure DevOps Audit Logs
    Lead->>ADO: Provision OIDC WIF Service Connection sc-ado-wif-finscale-prod
    Lead->>ADF: Merge hotfix via main, deploy via WIF, and verify triggers Started
```

### Triage Sequence (Exact Logs & Audit Checks)

1. **Pipeline & Entra Sign-In Log Triage (`16:45 UTC`):** Inspecting the failed `AzureCLI@2` task log revealed `AADSTS7000215: Invalid client secret provided. Ensure the secret being sent in the request matches the secret expected by the application.` Cross-checking **Entra ID → App Registrations → `sp-finscale-prod-legacy` → Certificates & secrets** showed its 365-day client secret had expired at **`16:00 UTC`** that exact afternoon—nobody owned the calendar reminder.
2. **ADF Partial-State Impact Assessment (`16:47 UTC`):** Checking `adf-finscale-pay-prod-uks` confirmed `PrePostDeploymentScript.ps1` had stopped `tr_hourly_settlement_ingest` right before the crash. With the `17:00 UTC` batch 13 minutes away, `PROD` ingestion would miss its SLA unless safely restored.
3. **Azure DevOps Audit Log Catch (`16:49 UTC`):** Simultaneously, Azure DevOps **Organization Settings → Auditing** showed the blocked run from `hotfix/emergency-skip-uat`. Because `finscale-prod` already enforced `Branch Control (refs/heads/main)` and `Required Template`, Azure DevOps rejected the unauthorized pipeline before it ever touched `PROD`—proving why Protected Resource checks must live on the **Environment and Service Connection**, never solely inside repository YAML.

### Immediate Mitigation (`16:50 UTC` – `17:06 UTC`)

1. **Abort & Stabilize ADF Triggers (`16:52 UTC`):** Confirmed `.dacpac` changes were additive and backward-compatible, then safely restarted `tr_hourly_settlement_ingest` via controlled OIDC-authenticated admin CLI so the `17:00 UTC` settlement batch triggered on time.
2. **Quarantine Legacy Secret & Cut Over to OIDC WIF (`16:58 UTC`):** Rather than generating another risky static secret, created the Federated Identity Credential on `mi-ado-wif-finscale-prod` (`sc-ado-wif-finscale-prod`), verified `Required Template` + `Branch Control` on both `UAT` and `PROD`, and deleted the expired legacy secret from Entra ID and the Variable Group.
3. **Clean Hotfix Re-Run (`17:06 UTC`):** Deleted the unmerged `hotfix/emergency-skip-uat` branch, re-ran the validated `main` release through `sc-ado-wif-finscale-prod` with `PrePostDeploymentScript.ps1`, and verified all triggers, DABs jobs, and SQL endpoints healthy.

### Permanent Fix & Institutionalized Guardrails

* **100% Keyless OIDC WIF Mandate:** Deleted every remaining client-secret Service Connection across `DEV`, `UAT`, and `PROD` and enabled an **Azure Policy** audit/deny rule flagging any new App Registration password credential created for CI/CD.
* **Symmetric Protection on `UAT` and `PROD`:** Applied `Branch Control (refs/heads/main)` and `Required Template` checks equally to `sc-ado-wif-finscale-uat` and `sc-ado-wif-finscale-prod` (closing the `UAT` gap spotted during audit triage).
* **Atomic Trigger Guard:** Updated the release playbook and `PrePostDeploymentScript` wrapper with a `condition: failed()` cleanup handler (or controlled hold alert) so a mid-flight failure never leaves ADF triggers silently paused without paging on-call.

---

## Stage 8 — Best Practices Checklist & Tough Interview Follow-Up Traps

### Production Readiness Checklist

* [ ] **Identity & Provisioning:** 100% of Azure DevOps Service Connections use **OIDC Workload Identity Federation** (`api://AzureADTokenExchange`) with zero client secrets; `UAT`/`PROD` target Private-Endpoint resources exclusively from an ephemeral **Self-Hosted VMSS Agent Pool** inside the Hub VNet.
* [ ] **Templates & Build Once:** Consumer repos use a pinned `extends:` tag (`finscale-ci-templates@refs/tags/v2.4.0`); CI builds `.json`, `.dacpac`, `.whl`, `.pbip`, and `fabric-cicd` **once**, and `deployment:` jobs promote that immutable artifact without rebuilding.
* [ ] **DevSecOps & PR Gates:** `main` branch policy requires 2 approvals + green PR checks (`ruff`, `pytest`, `sqlfluff`, `bicep build`, `adf validate`, `databricks bundle validate`) plus **Gitleaks**, **SonarQube**, **Checkov**, **Trivy/`pip-audit`**, and **CycloneDX SBOM**.
* [ ] **Hardened `PROD` Promotion:** `Required Template`, `Branch Control (refs/heads/main)`, `CAB Approvals`, and `Business Hours` checks enforced on both the `finscale-prod` Environment and `sc-ado-wif-finscale-prod` Service Connection; `persistCredentials: false` on all checkouts.
* [ ] **FinOps & Rollback Readiness:** `Cache@2`, `paths: include:`, `strategy: matrix:`, `fetchDepth: 1` (except Gitleaks), `timeoutInMinutes`, VMSS scale-to-zero (`Standby = 0`); stateless `N-1` artifact re-deploy tested alongside SQL forward-fix + Delta `RESTORE TABLE` procedures.

### Tough Interview Follow-Up Traps

1. **What is the critical security difference between `template:` (`steps:`/`stages:` include) and `extends:` in Azure DevOps YAML?**
   * *Trap:* Saying "`extends:` and `template:` are just two ways to reuse YAML steps—I use `stages: - template:` because it's more flexible."
   * *Answer:* A pipeline can include a `steps:` or `stages:` `template:` and still inject arbitrary malicious inline script steps *before or after* the template in the same file. Only **`extends:`** wraps the entire pipeline under a single root template controlled by the security team—and Azure DevOps's **Required Template** check on Protected Environments and Service Connections **only validates `extends:` lineage**, refusing to issue `PROD` OIDC tokens to any pipeline that merely uses `stages: - template:`.

2. **Why does "Build Once, Promote Everywhere" break catastrophically if you re-run `uv build` or `npm build` inside the `Deploy_PROD` stage?**
   * *Trap:* Claiming "rebuilding from the exact same `main` commit SHA in `PROD` produces the exact same binary, so it saves artifact storage."
   * *Answer:* Between `UAT` sign-off on Tuesday and `PROD` CAB rollout on Thursday, unpinned transitive dependencies, OS base image updates, or compromised upstream packages (`PyPI`/`npm`) can inject untested code or CVEs into the `PROD` build. You are no longer deploying what you tested in `UAT`. Compiling **once** in CI into an immutable, SBOM-backed Pipeline Artifact guarantees bit-for-bit parity between `UAT` validation and `PROD` execution.

3. **How does a `deployment:` job differ from a standard `job:` in Azure DevOps YAML—and what subtle checkout bug trips people up?**
   * *Trap:* Using a standard `job:` for `PROD` deployment or assuming `deployment:` automatically checks out the repo like `job:` does.
   * *Answer:* Only a **`deployment:`** job integrates with **Azure DevOps Environments** (unlocking `Approvals`, `Branch Control`, `Required Template`, deployment history tracking, and `runOnce`/`canary`/`rolling` lifecycle hooks). Crucially, unlike a normal `job:` which runs `checkout: self` automatically, a **`deployment:` job skips `checkout: self` by default** and only runs `download: current` for pipeline artifacts. Any script (`PrePostDeploymentScript.ps1`, `databricks.yml`) not packaged into the CI artifact will fail with `File not found` in `PROD` unless bundled during CI or explicitly checked out.

4. **If an external or malicious PR author modifies `azure-pipelines.yml` in a feature branch to run `env | base64` or `curl` `PROD` secrets to their server, how does Azure DevOps stop them?**
   * *Trap:* Relying on PR reviewers to spot the YAML change manually, or assuming PR triggers hide variables automatically everywhere.
   * *Answer:* Defense works at the **Protected Resource** layer, not YAML self-policing: (1) Azure DevOps **never passes secret variables or OIDC Service Connection tokens to PR builds from forks**, and for internal branches `sc-ado-wif-finscale-prod` + `finscale-prod` enforce **Branch Control (`refs/heads/main` only)** and **Required Template** checks—meaning Azure DevOps evaluates those checks *server-side before job dispatch* and refuses to mount `PROD` OIDC credentials or Key Vault variable groups onto any feature-branch run. Even if someone edits YAML on a PR, the agent holds **zero** `PROD` tokens.

5. **Walk through the exact OIDC Workload Identity Federation token flow—what prevents another Azure DevOps org or branch from impersonating FinScale's `PROD` identity?**
   * *Trap:* Thinking Azure DevOps sends a hidden secret to Entra ID under the hood, or that any pipeline in the tenant can use the Managed Identity.
   * *Answer:* There is no stored secret anywhere. When a `PROD` job starts (after passing all Protected Resource checks), Azure DevOps issues a short-lived signed **OIDC JWT** containing `iss` (`https://vstoken.dev.azure.com/<finscale-org-id>`), `aud` (`api://AzureADTokenExchange`), and exact `sub` (`sc://finscale-org/FinScale-DataPlatform/sc-ado-wif-finscale-prod`). `AzureCLI@2` posts that JWT as a `client_assertion` to Entra ID (`/oauth2/v2.0/token`). Entra ID validates the signature against Azure DevOps's public JWKS keys and verifies exact string equality on `issuer`, `subject`, and `audience` configured on `mi-ado-wif-finscale-prod` before minting a short-lived Azure/Databricks/SQL access token.

6. **How do you handle a failed `PROD` rollout differently for stateful SQL `.dacpac` changes versus stateless Databricks DABs or ADF ARM deployments?**
   * *Trap:* Saying "just click Redeploy on the previous `N-1` green pipeline run for all 6 stacks."
   * *Answer:* For **stateless/declarative** stacks (Databricks `.whl` + `databricks.yml`, ADF ARM + `PrePostDeploymentScript.ps1`, Power BI `.pbip`, Fabric `fabric-cicd`), redeploying the immutable `N-1` CI artifact cleanly restores prior code/definitions (paired with `RESTORE TABLE ... TO VERSION AS OF` if Delta data was mutated). For **stateful SQL schemas** (`.dacpac`), redeploying `N-1.dacpac` with `DropObjectsNotInSource=True` would **drop columns or tables added in Release `N` and destroy live transactions written since rollout**. SQL schemas must roll **forward** using Expand-and-Contract and an emergency forward-fix `.dacpac`.

7. **Why do FinScale's `UAT` and `PROD` deployment stages require a Self-Hosted Private VNet VMSS Agent Pool instead of Microsoft-hosted `ubuntu-24.04`, and how do you keep it secure and cheap?**
   * *Trap:* Running everything on Microsoft-hosted agents and temporarily opening SQL/Databricks/Key Vault firewalls to "Allow Azure Services" or dynamic agent IP ranges.
   * *Answer:* Opening `Allow Azure Services` on SQL/Storage/Key Vault allows *any* Azure tenant's resource to reach your control/data plane, violating Zero-Trust Private Link isolation. When `publicNetworkAccess: Disabled` is enforced, Microsoft-hosted public runners get `403 / DNS resolution` errors against Private Endpoints. Placing an **Azure VMSS Agent Pool** inside a dedicated subnet (`snet-ado-agents`) of the Hub VNet gives CI private DNS resolution to Private Endpoints with zero public exposure—while configuring **ephemeral single-use re-imaging** (zero cross-job secret residue) and **scale-to-zero (`Standby = 0`, 15-min idle teardown)** keeps VMSS spend ~65% lower than always-on build VMs.

---

> **Next Chapters (FinScale Index):** [`05_powerbi_production_story.md`](05_powerbi_production_story.md) *(Semantic Layer & Direct Lake)* · [`06_microsoft_fabric_production_story.md`](06_microsoft_fabric_production_story.md) *(Fabric OneLake & `fabric-cicd`)* · **Previous Chapter:** [`03_databricks_spark_python_story.md`](03_databricks_spark_python_story.md) · **Spine:** [`00_platform_spine_and_architecture.md`](00_platform_spine_and_architecture.md)
