# Visual Architecture & Operations Blueprints (18 Canonical Mermaid Diagrams)

> **Purpose**: Visual reference unifying all 18 core Azure DevOps, DevSecOps, Git, Power BI, and Production Support workflows. Every diagram defines component labels, execution/data direction, authentication boundaries, approval boundaries, failure paths, recovery actions, and a companion written explanation.  
> **Binary Blueprints**: See [`assets/azure-devops-diagrams/`](../assets/azure-devops-diagrams/) and the 52 canonical ecosystem blueprints in [`assets/whiteboards/`](../../assets/whiteboards) (`docs/whiteboard_diagrams/README.md`).

---

## 1. Enterprise CI/CD Architecture
```mermaid
flowchart TB
    Dev["Developer Workstation<br/>pre-commit + gitleaks"] -->|"git push feat/*"| Repo["Azure Repos Git<br/>Branch Policies"]
    Repo -->|"PR Trigger"| PR["PR Validation +<br/>DevSecOps<br/>SonarQube, Checkmarx,<br/>Snyk, Gitleaks"]
    PR -->|"Merge to main"| Build["Build Stage Once<br/>.dacpac + Bundle + SBOM<br/>+ SHA256"]
    Build -->|"AuthN: WIF OIDC"| DevEnv["DEV Auto-Deploy"]
    DevEnv -->|"Smoke Pass"| TestEnv["TEST Auto-Deploy"]
    TestEnv -->|"Exclusive Lock"| SitEnv["SIT Integration"]
    SitEnv -->|"QA Sign-Off"| UatEnv["UAT Business Approval"]
    UatEnv -->|"CAB + ServiceNow CRQ<br/>+ 2-Person"| ProdEnv["PROD Deployment"]
    ProdEnv -->|"Failed Smoke"| Rollback["Recovery: Slot Swap /<br/>PITR / Trigger Restore"]
    ProdEnv -->|"Healthy"| Mon["Azure Monitor KQL &<br/>Action Groups"]
```
*Explanation*: Code is validated and compiled **once** in CI into immutable artifacts (`ebdp-dacpac`, `ebdp-platform-bundle`, `ebdp-sbom-attestation`) and promoted sequentially across five isolated environments without rebuilding.

## 2. Azure DevOps Multi-Stage Pipeline
```mermaid
flowchart TD
    M["azure-pipelines-master.yml<br/>(loads variables/common.yml)"] --> S1["Stage: PR_Validation"]
    S1 -->|"Success"| S2["Stage: Security_Validation"]
    S2 -->|"Gate Passed"| S3["Stage: Build_Immutable_Artifacts"]
    S3 -->|"main branch only"| S4["Stage: Deploy_Dev"]
    S4 --> S5["Stage: Deploy_Test"]
    S5 --> S6["Stage: Deploy_Sit"]
    S6 -->|"Approval Boundary"| S7["Stage: Deploy_Uat"]
    S7 -->|"CAB + Exclusive Lock"| S8["Stage: Deploy_Prod"]
    S8 --> S9["Stage: Post_Deploy_Prod"]
    S8 -.->|"On Failure"| RB["Job: Rollback_Orchestration_prod"]
```
*Explanation*: Compile-time `${{ if }}` parameters control which environments expand, while `dependsOn` enforces deterministic promotion and triggers `Rollback_Orchestration` automatically on job failure.

## 3. Reusable Build and Deployment Templates
```mermaid
flowchart TB
    Master["azure-pipelines-master.yml"] --> Stages["templates/stages/<br/>stage-pr-validation,<br/>stage-build,<br/>stage-deploy-environment"]
    Stages --> Jobs["templates/jobs/<br/>job-sql-build,<br/>job-package-artifacts,<br/>job-deployment-verification"]
    Stages --> Deploy["templates/<br/>terraform-deploy,<br/>dacpac-deploy,<br/>adf-deploy,<br/>logicapps-deploy,<br/>powerbi-deploy"]
    Jobs --> Steps["templates/steps/<br/>step-setup-toolchain,<br/>step-gitleaks,<br/>step-sonarqube,<br/>step-generate-release-manifest"]
```
*Explanation*: Separates orchestration (`stages/`), agent scheduling (`jobs/`), and atomic tasks (`steps/`), ensuring every template satisfies Azure Pipelines schema rules.

## 4. DEV / TEST / SIT / UAT / PROD Variable Flow
```mermaid
flowchart TB
    Common["variables/common.yml<br/>(Tool versions,<br/>projectCode)"] --> Env["variables/environments/env.yml<br/>(RG, WIF SC, SQL, ADF,<br/>PBI IDs)"]
    Env --> VG["Key Vault-Linked<br/>Variable Group<br/>vg-ebdp-env (Secrets<br/>Only)"]
    VG --> Stage["Stage Template Execution"]
    TF["infra/terraform/<br/>environments/env.tfvars"] --> Stage
```
*Explanation*: Non-secret topology lives in Git (`environments/*.yml` and `.tfvars`), while secrets live strictly in Azure Key Vault exposed through environment-scoped Variable Groups (`vg-ebdp-<env>`).

## 5. Azure DevOps Approvals and Resource Checks
```mermaid
flowchart TB
    YAML["Pipeline YAML<br/>(Conditionals only —<br/>Bypassable)"] -.->|"Requests Protected<br/>Resource"| Boundary["Azure DevOps Server<br/>Security Boundary<br/>(Cannot be bypassed by<br/>YAML)"]
    Boundary --> EnvCheck["Environment Checks<br/>2-Person Approval, No<br/>Self-Approve, Business<br/>Hours, Exclusive Lock"]
    Boundary --> SCCheck["Service Connection<br/>Security<br/>Pipeline Allowlist +<br/>Branch Control<br/>refs/heads/main"]
    Boundary --> SNOW["InvokeRESTAPI@1<br/>ServiceNow sn_chg_rest<br/>Approved + Active Window"]
    EnvCheck & SCCheck & SNOW -->|"All Pass"| Deploy["Execute Deployment Job"]
    EnvCheck -.->|"Rejected / Timeout"| Halt["Abort Deployment Safely"]
```
*Explanation*: YAML conditions never enforce security; protected resource checks on Environments, Service Connections, Variable Groups, and Private Agent Pools enforce server-side governance.

## 6. Service Principal vs. Managed Identity vs. WIF
```mermaid
flowchart TD
    AppReg["App Registration<br/>(Global Tenant Blueprint)"] --> SP["Service Principal<br/>(Receives RBAC & SQL Roles)"]
    UAMI["User-Assigned Managed<br/>Identity (Standalone ARM<br/>Resource, Zero Secrets)"] --> SP
    SAMI["System-Assigned MI<br/>(1:1 with ADF / Logic App)"] --> SP
    ADO["Azure Pipelines / GitHub"] -->|"OIDC Signed JWT"| WIF["Workload Identity Federation<br/>(Entra FIC Validates iss, sub, aud)"]
    WIF -->|"Short-Lived OAuth Token"| UAMI
```
*Explanation*: UAMI + WIF eliminates client secrets entirely by exchanging short-lived OIDC assertions for Entra tokens scoped per environment.

## 7. Entra Federated Identity Authentication Sequence
```mermaid
%%{init: {'sequence': {'actorMargin': 20, 'width': 120}}}%%
sequenceDiagram
    participant Pipeline as Azure DevOps<br/>Job<br/>(sc-ebdp-wif-prod)
    participant Issuer as vstoken.dev.azure.com/<br/>(ORG_GUID)
    participant Entra as Microsoft Entra<br/>ID (UAMI FIC)
    participant Azure as Key Vault / SQL<br/>/ ARM

    Pipeline->>Issuer: 1. Request OIDC Assertion
    Issuer-->>Pipeline: 2. Signed JWT (iss, sub,<br/>aud=api://AzureADTokenExchange)
    Pipeline->>Entra: 3. Token Exchange Request
    Entra->>Entra: 4. Exact-Match iss + sub + aud
    Note over Entra: If SC renamed, fails with<br/>AADSTS700213
    Entra-->>Pipeline: 5. Short-Lived Access Token
    Pipeline->>Azure: 6. Authorize via Azure RBAC /<br/>Key Vault RBAC
```
*Explanation*: Exact claim matching (`iss`, `sub`, `aud`) binds an Entra UAMI to a single Azure DevOps Service Connection; renaming the Service Connection breaks `sub` until FIC is updated.

## 8. SonarQube, Checkmarx, Snyk and Gitleaks Quality Gates
```mermaid
flowchart TB
    Commit["Commit / PR"] --> GL["Gitleaks<br/>Secrets & History"]
    Commit --> SQ["SonarQube @8/@3<br/>New Code Gate & Coverage"]
    Commit --> CX["Checkmarx One @2<br/>SAST + SCA + IaC"]
    Commit --> SN["Snyk @1<br/>Dependencies + License +<br/>Container"]
    GL & SQ & CX & SN -->|"Zero Critical/High"| Pass["Allow PR Merge & Build"]
    GL -.->|"Secret Found"| Rot["Revoke Secret + git<br/>filter-repo"]
    CX & SN -.->|"Critical CVE"| Exc["Fix Package OR 90-Day<br/>AppSec Exception"]
```
*Explanation*: Four complementary scanners run in parallel with distinct responsibilities and feed a unified severity-blocking and time-boxed exception policy.

## 9. Release Version Upgrade Lifecycle
```mermaid
flowchart TB
    Inv["1. Version Inventory"] --> Notes["2. Release Notes &<br/>Breaking Checks"]
    Notes --> Compat["3. Compatibility Matrix<br/>Check"]
    Compat --> NonProd["4. DEV → TEST → SIT<br/>Validation"]
    NonProd --> Sec["5. pip-audit / Snyk<br/>Security Check"]
    Sec --> Approve["6. Tech Lead PR Approval"]
    Approve --> Prod["7. UAT → PROD Rollout"]
    Prod --> Post["8. Verify Smoke & KQL<br/>Logs"]
    Post -.->|"Regression"| Revert["9. git revert PR &<br/>Redeploy Previous Pin"]
```
*Explanation*: Tool and provider upgrades (`terraform`, `azurerm`, `.NET`, `SonarQubePrepare@8`) follow a strict 9-step lifecycle governed by `docs/VERSION_AND_DEPENDENCY_GOVERNANCE.md`.

## 10. Git Branching and Merge Strategies
```mermaid
flowchart TB
    M1["main: C1"] --> M2["main: C2 (Squash PR #1)"] --> M3["main: C3 (Squash PR #2)"] --> Tag["Tag: v1.4.0"]
    M1 -.->|"feat/sql-proc"| F1["WIP 1"] --> F2["WIP 2"] -.->|"Squash Merge"| M2
    M3 -.->|"hotfix/pbi-rule"| H1["Fix"] -.->|"PR Merge"| Tag
```
*Explanation*: Trunk-based short-lived branches + Squash merges keep `main` clean and make `git revert` atomic during production incidents.

## 11. Git Rebase vs. Merge
```mermaid
flowchart LR
    subgraph MergePath["git merge --no-ff (Preserves<br/>Branch Topology)"]
        MM1["M1"] --> MM2["M2"] --> MM3["Merge Commit M3"]
        MM1 --> MF1["F1"] --> MM3
    end
    subgraph RebasePath["git rebase origin/main<br/>(Linear History, New SHAs)"]
        RM1["M1"] --> RM2["M2"] --> RF1["F1'"] --> RF2["F2'"]
    end
```
*Explanation*: Rebase replays local unpushed commits cleanly onto `main` (rewriting SHAs), whereas merge preserves original branch history with a 2-parent merge commit.

## 12. Git Cherry-Pick and Revert
```mermaid
flowchart LR
    Main["main: M1 - → M2 (bad) -<br/>→ M3 (fix) - → M4<br/>(revert M2)"]
    Rel["release/v1.4: R1 - → M3'<br/>(cherry-pick -x M3)"]
    M3 -.->|"git cherry-pick -x"| Rel
```
*Explanation*: `git revert` safely undoes pushed commits by appending an inverse commit; `git cherry-pick -x` copies a targeted hotfix commit to a release branch.

## 13. Git Recovery Decision Tree
```mermaid
flowchart TD
    Q["Need to Recover in Git?"] --> Pushed{"Already pushed<br/>to main?"}
    Pushed -->|"Yes"| Rev["SAFE: git revert sha"]
    Pushed -->|"No: Lost local<br/>commit"| Ref["SAFE: git reflog + git<br/>switch -c recover sha"]
    Pushed -->|"No: Bad local commit"| Soft["SAFE: git reset --soft<br/>HEAD~1"]
    Pushed -->|"Need to find broken<br/>commit"| Bis["SAFE: git bisect start<br/>HEAD good_tag"]
```
*Explanation*: Never rewrite shared `main` history; rely on `git revert` for remote rollbacks and `git reflog` for local branch/rebase recovery.

## 14. ADF Production Troubleshooting
```mermaid
flowchart TB
    Alert["ADF Failure / Missing<br/>Data"] --> Trig["1. Check Trigger<br/>RuntimeState<br/>(Stopped post-deploy?)"]
    Trig --> Pipe["2. Check PipelineRun &<br/>Params"]
    Pipe --> Act["3. Check ActivityRun<br/>ErrorCode"]
    Act --> LS["4. Check Linked Service<br/>& KV URI"]
    LS --> IR["5. Check SHIR / Managed<br/>VNet IR"]
    IR --> Fix["Recover: Fix Param/RBAC<br/>→ Restart Intended<br/>Triggers"]
```
*Explanation*: Always verify the full 6-hop chain (`Trigger -> Pipeline -> Activity -> Linked Service -> Integration Runtime -> Source/Sink`), checking immediately whether PROD triggers were left `Stopped`.

## 15. SQL Deployment and Recovery
```mermaid
flowchart TD
    Start["SQL DACPAC Deploy Issue"] --> Check["Inspect DeployReport.xml<br/>& DeploymentAuditLog"]
    Check --> Type{"Failure Type?"}
    Type -->|"Blocking / Sch-M Lock"| Lock["Query sys.dm_exec_requests<br/>& TableDataMotion"]
    Type -->|"Broken Proc / View"| Fwd["SAFE: Forward-Fix Git<br/>Revert PR -> New DACPAC"]
    Type -->|"Data Loss / Corrupt Backfill"| PITR["SAFE: Azure SQL PITR<br/>to Pre-Deploy UTC Timestamp"]
```
*Explanation*: DACPAC deployments are forward-only; never force `BlockOnPossibleDataLoss=False` to downgrade—use Forward-Fix PRs or Azure SQL PITR.

## 16. Logic Apps Authentication Troubleshooting
```mermaid
flowchart TD
    Err["Logic App 401 / 403 / KV Error"] --> Kind{"Hosting Model?"}
    Kind -->|"Consumption"| Cons["Check<br/>Microsoft.Web/connections<br/>OAuth Status<br/>Re-authorize or Migrate<br/>to MI"]
    Kind -->|"Standard"| Std["Check connections.json,<br/>Access Policy<br/>principalId & Key Vault<br/>Secrets User RBAC"]
```
*Explanation*: Consumption relies on `Microsoft.Web/connections` ARM state; Standard combines `connections.json` (`@appsetting`) with Managed Identity RBAC and API Connection access policies.

## 17. Power BI Deployment Lifecycle
```mermaid
flowchart TB
    PBIP["PBIP (TMDL + PBIR) in<br/>Git"] --> Dev["DEV Workspace<br/>updateFromGit"]
    Dev -->|"REST API: deployAll"| Test["TEST / SIT / UAT<br/>Deployment Rules Rebind<br/>SQL"]
    Test -->|"Service Principal +<br/>Approval"| Prod["PROD Workspace<br/>XMLA / Dataset Refresh"]
    Prod -.->|"Refresh Failure"| Triage["Check Capacity Metrics,<br/>Gateway & M Params"]
```
*Explanation*: PBIP enables Git code review, while Fabric/Power BI Deployment Pipelines + REST `deployAll` + Deployment Rules promote models safely with post-deploy refresh verification.

## 18. End-to-End Data Platform Incident Propagation
```mermaid
flowchart TB
    ADO["ADO Release"] --> SQL["SQL DACPAC"] --> ADF["ADF Ingestion"] --> Lake["ADLS / Databricks /<br/>Fabric"] --> DWH["SQL DWH"] --> PBI["Power BI Model & Reports"]
    LA["Logic Apps + Azure<br/>Monitor KQL"] -.->|"Correlates BuildId,<br/>CorrelationId, UTC"| ADO & ADF & PBI
```
*Explanation*: Downstream Power BI errors frequently originate upstream in SQL schema drift, ADF parameter overrides, Key Vault rotation, or Terraform network changes; correlation IDs and `DeploymentAuditLog` pinpoint the root cause.
