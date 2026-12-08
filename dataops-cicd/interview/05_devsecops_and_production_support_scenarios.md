# Tier 5: DevSecOps, Production Support, SRE & Power BI Scenario Bank

> **Target Roles**: DevSecOps Engineer • DataOps Engineer • Production Support / SRE Engineer • DevOps Technical Lead • Azure DevOps / Platform Architect  
> **Scope**: 13 real-world enterprise delivery, security, recovery, and multi-service outage scenarios built around Azure DevOps YAML, Entra WIF, DevSecOps gates (SonarQube, Checkmarx One, Snyk, Gitleaks), SQL DACPAC, ADF, Logic Apps, and Power BI / Fabric.

---

### S1. How would you design a secure multi-environment pipeline (`DEV → TEST → SIT → UAT → PROD`)?
**Model Answer**:
1. **Build Once, Promote Everywhere**: Compile `.sqlproj` -> `.dacpac`, validate Terraform/ADF/Logic Apps/Power BI configs, generate a CycloneDX SBOM and SHA256 checksum manifest once in `Build_Immutable_Artifacts`, and promote the exact same artifacts via `DownloadPipelineArtifact@2`.
2. **Environment Isolation**: Separate non-secret topology (`pipelines/variables/environments/<env>.yml`, `.tfvars`) from Key Vault-linked Variable Groups (`vg-ebdp-<env>`), bound to dedicated per-environment Entra UAMI Workload Identity Federation service connections (`sc-ebdp-wif-dev` … `sc-ebdp-wif-prod`).
3. **Server-Side Governance**: Enforce manual 2-person approvals (no self-approval), `Branch control` (`refs/heads/main`), `Exclusive Lock`, Business Hours, and ServiceNow `sn_chg_rest` API checks on Azure DevOps Environments and Service Connections—never relying on YAML `condition:` alone.

### S2. How would you prevent a developer from deploying directly to `PROD`?
**Model Answer**:
A developer can modify `azure-pipelines.yml` on a feature branch, so YAML `condition:` checks are bypassable. Prevention requires four server-enforced Azure DevOps controls:
1. **Repository Branch Policy** on `main` (2 reviewers, build validation, block self-approval of PRs).
2. **Service Connection Security** on `sc-ebdp-wif-prod`: uncheck *"Grant access permission to all pipelines"* and add a **Branch control** check restricting token exchange strictly to `refs/heads/main`.
3. **Environment Security** on `ebdp-prod`: require 2-person approval (excluding requester), **Required Template** check pointing to `@platform-templates` on an immutable SemVer tag, and **Business Hours**.
4. **Private Agent Pool Security**: restrict `pool-ebdp-private-prod` (which holds Private Endpoint line-of-sight to `PROD` SQL/Key Vault) strictly to approved production pipelines.

### S3. How would you implement approval checks and distinguish YAML vs. Azure DevOps UI checks?
**Model Answer**:
- **YAML** controls execution orchestration (`dependsOn`, `deployment:` job targeting `environment: 'ebdp-prod'`, `lockBehavior: sequential`, and `parameters`).
- **Azure DevOps UI Protected Resources** enforce non-bypassable checks *before* any step inside a `deployment:` job runs: **Approvals** (with *"Allow approvers to approve their own runs"* unchecked), **Branch control**, **Business hours**, **Exclusive lock**, **Required template**, and **Invoke REST API** (ServiceNow `sn_chg_rest/v1/change` checking `approval == 'approved'` and active change window).

### S4. How would you manage Service Principal authentication across `DEV → PROD`?
**Model Answer**:
Eliminate static client secrets by provisioning one **User-Assigned Managed Identity (UAMI)** per environment (`id-ebdp-ado-dev` … `id-ebdp-ado-prod`) scoped strictly to its target Resource Group (`Contributor` + `Key Vault Secrets User` + SQL `FROM EXTERNAL PROVIDER`), bound to an Azure DevOps `AzureRM` Service Connection via **Workload Identity Federation (WIF)** Federated Identity Credentials matching exact `issuer`, `subject` (`sc://<org>/<project>/<sc>`), and `aud` (`api://AzureADTokenExchange`).

### S5. How would you recover when a WIF service connection stops working in `PROD`?
**Model Answer**:
1. Inspect the exact `AADSTS` error (`AADSTS700213` = no matching FIC; `AADSTS700027` = invalid audience; `403 ForbiddenByRbac` = missing RBAC, not WIF auth failure).
2. Run `az identity federated-credential list` on `id-ebdp-ado-prod` and compare `issuer` (`https://vstoken.dev.azure.com/<org-guid>`) and `subject` (`sc://<org>/<project>/<sc-name>`) against the Azure DevOps Service Connection manual WIF details (common cause: Service Connection renamed).
3. Restore the matching FIC `subject` or Service Connection name, verify via a read-only `AzureCLI@2` `az account show` smoke job, and never fall back to creating an untracked permanent client secret.

### S6. How would you integrate SonarQube and Checkmarx One (plus Snyk and Gitleaks) as real gates?
**Model Answer**:
- Run **Gitleaks** (`fetchDepth: 0` or PR diff) + **SonarQube** (`SonarQubePrepare@8` with `sonar.qualitygate.wait=true` -> Build -> `SonarQubeAnalyze@8` -> `SonarQubePublish@8`) + **Checkmarx One** (`CheckmarxAST@2` with `--scan-types sast,sca,iac-security --threshold sast-high=0;sca-critical=0`) + **Snyk** (`SnykSecurityScan@1` with `failOnIssues: true`) inside `PR_Validation` and `Security_Validation`.
- Enforce the PR pipeline as a **Required Build Validation** branch policy on `main` so red Quality Gates or critical CVEs physically block PR merge, and govern any temporary waiver via a <=90-day AppSec-approved exception record.

### S7. How would you manage secrets accidentally leaked into Git?
**Model Answer**:
Deleting the secret in a follow-up commit is **not** remediation—`.git/objects` retains the credential forever. Execute the 3-step response:
1. **Revoke & Rotate Immediately (< 15 min)** at the provider (Entra credential, Storage key, SQL password, ServiceNow token, PAT).
2. **Purge Git History** using `git filter-repo --replace-text` across all branches/tags, coordinate force-push, and instruct engineers to re-clone (or `git fetch && git reset --hard`).
3. **Audit Access Logs** (`AzureActivity`, `SigninLogs`, Key Vault `AuditEvent`) for unauthorized access during the exposure window, and enforce `.pre-commit-config.yaml` + Gitleaks CI gates to prevent recurrence.

### S8. How would you roll back a failed SQL Server DACPAC deployment?
**Model Answer**:
Never attempt to roll back by publishing an older `.dacpac` with `BlockOnPossibleDataLoss=False`—that risks permanently dropping columns/data created since deployment. Instead:
1. Inspect `DeployReport-<env>.xml` and `dbo.DeploymentAuditLog` (`PRE_DEPLOY` UTC timestamp).
2. **If a stored procedure/view failed**: open an emergency `git revert` PR to compile a **new forward-fix `.dacpac`** restoring the prior procedure definition.
3. **If destructive DDL or corrupt DML backfill occurred**: execute **Azure SQL Point-in-Time Restore (PITR)** to a side-by-side recovery database using the recorded `PRE_DEPLOY` UTC timestamp, validate row counts, and cut over.
4. **Prevention**: Mandate 3-phase **Expand-and-Contract** migrations for breaking column changes.

### S9. How would you investigate an ADF pipeline that suddenly stopped running?
**Model Answer**:
Trace the 6-hop path (`Trigger -> Pipeline -> Activity -> Linked Service -> Integration Runtime -> Source/Sink`) starting with **`az datafactory trigger list`**:
1. Immediately check if a recent ARM deployment aborted after stopping triggers, leaving PROD triggers in `RuntimeState == 'Stopped'`!
2. Inspect `ADFTriggerRun` (schedule vs Tumbling Window stuck on `WaitingOnDependency`), `ADFPipelineRun`, and `ADFActivityRun` in Log Analytics KQL.
3. Check Integration Runtime status (`SHIR` offline / Managed Private Endpoint pending), Key Vault secret references, and environment parameter overrides (`prod.parameters.json`).

### S10. How would you diagnose a Power BI semantic model refresh that fails right after a SQL deployment?
**Model Answer**:
1. Query `GET /groups/{id}/datasets/{id}/refreshes?$top=5` (and Refresh History) to read the exact `serviceExceptionJson` error.
2. Compare against `DeployReport-prod.xml` and `DeploymentAuditLog`: did the SQL release rename/drop a column (`Column not found`), alter a view signature, or cause `Sch-M` blocking/timeout?
3. Also verify Power BI `SqlServerFqdn` parameter (`GET /datasets/{id}/parameters`) wasn't reset to `DEV`/`UAT` by a missing Deployment Rule, and check Gateway / Entra credentials. Fix via SQL Expand-and-Contract compatibility view or updated M parameter, then re-trigger `/refreshes`.

### S11. How would you troubleshoot an environment-specific configuration error (e.g., `PROD` reading `UAT`)?
**Model Answer**:
1. Inspect the immutable `ebdp-platform-bundle` and `release-manifest.json` from the exact failing `Build.BuildId` (`prod.tfvars`, `prod.parameters.json`, `variables/environments/prod.yml`, `powerbi-deployment-config.json`).
2. Check Azure Pipelines variable precedence (did a Variable Group `vg-ebdp-prod` key silently collide with `environments/prod.yml` or a queue-time override?).
3. Immediately pause `PROD` triggers/Power BI report access, purge any cross-environment data pollution, fix the parameter file via PR, and add a CI test asserting no `prod` config contains `dev`/`test`/`sit`/`uat` endpoints.

### S12. How would you manage a `SEV-1` production incident affecting multiple data services?
**Model Answer**:
Follow the 12-step methodology:
1. Declare `SEV-1`, separate **Incident Commander (IC)** (coordinates bridge, comms, approvals) from **Domain Triagers** (SQL, ADF, Power BI).
2. Run **read-only** checks first: check **Azure Service Health** (rule out regional Azure outage), inspect recent releases (`AzureActivity` + `DeploymentAuditLog`), and use KQL `CorrelationId` joins to separate downstream symptoms (Power BI failure) from upstream primary failure (SQL lock or Key Vault rotation).
3. Contain blast radius (pause triggers, hold releases), execute approved recovery (`PITR` / `Forward-Fix` / `Slot Swap`), validate end-to-end row counts + Power BI refresh, and lead a 48h **blameless post-mortem** producing automated CI/CD guardrails.

### S13. How would you introduce centralized pipeline templates across multiple domain teams?
**Model Answer**:
1. Publish versioned templates (`stages/`, `jobs/`, `steps/`) in a protected central `platform-templates` repo pinned via immutable Git tags (`refs/tags/v2.4.0`).
2. Start with a voluntary **Golden Path** for 2 pilot teams (providing immediate value: built-in WIF, DACPAC, ADF trigger management, Gitleaks, and SonarQube so teams delete 400 lines of duplicate YAML).
3. Once proven, migrate `extends:` templates and enforce the **Required Template** check on `UAT`/`PROD` Azure DevOps Environments with a published 90-day `v1` deprecation policy and inner-source PR workflow.
