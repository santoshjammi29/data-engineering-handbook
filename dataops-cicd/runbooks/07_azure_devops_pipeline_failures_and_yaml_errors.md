# 🚨 Production Runbook 07: Azure DevOps Pipeline Failures & YAML Template Errors

> **Incident Severity**: `SEV-2`  
> **Domain**: Enterprise CI/CD Control Plane  
> **Target Systems**: Azure Pipelines YAML Engine, Variable Groups, Reusable Template Repositories, Pipeline Environments  
> **Objective**: Rapidly diagnose YAML parsing failures, compile-time vs runtime expression mismatches, template parameter expansion errors, and blocked stage approvals in Azure DevOps.

---

## Emergency Decision Tree

```mermaid
flowchart TD
    Alert["SEV-2 Alert: Azure<br/>Pipeline Failed<br/>at Queue, Parse, or<br/>Stage Execution"] --> Phase{"Failure Phase?"}

    Phase -->|"Before Any Job<br/>Starts (YAML Parse)"| CheckTemplate["Step 1: Inspect YAML<br/>Syntax, Template Refs,<br/>and Parameters"]
    Phase -->|"Waiting on<br/>Environment /<br/>Approval"| CheckGate["Step 1: Inspect<br/>Environment Approvals,<br/>Exclusive Locks, and<br/>Checks"]
    Phase -->|"Task Execution<br/>Failure Mid-Job"| CheckVars["Step 1: Inspect Variable<br/>Expansion,<br/>Artifact Paths, and Exit<br/>Codes"]

    CheckTemplate --> CompileErr{"Compile-Time ${{ }} vs<br/>Runtime $( ) Mismatch?"}
    CompileErr -->|"Yes"| FixExpr["Move Dynamic Vars to<br/>Runtime $( ) or<br/>Pass Explicit Stage<br/>Outputs"]
    CompileErr -->|"No: Missing File /<br/>Bad Ref"| FixRef["Verify Repository<br/>Resource Alias and<br/>Branch Ref"]

    CheckGate --> ResolveGate["Clear Stalled Lock or<br/>Notify Designated<br/>Approver Group"]
    CheckVars --> ReRunDebug["Re-Run Failed Jobs with<br/>System.Debug=true<br/>(Safe Masked Vars Only)"]
```

---

## 1. Incident Description

Enterprise Azure DevOps data platforms rely on multi-stage YAML pipelines composed of centralized template repositories (`resources.repositories`), conditional compile-time expressions (`${{ if ... }}`), runtime variables (`$(var)`), and protected Environments with approvals/checks.

Pipeline outages commonly fall into three classes:
1. **Compile-Time YAML Expansion Errors**: Syntax indentation errors, unknown template parameters, invalid `${{ variables.* }}` usage inside `condition:` or `templateContext`, or broken external template repository references.
2. **Variable & Output Propagation Failures**: Using `$(stageOutputVar)` before a dependency exists, forgetting `isOutput=true` on `##vso[task.setvariable]`, or missing `stageDependencies` path syntax.
3. **Environment Lock & Check Deadlocks**: `lockBehavior: sequential` or branch-control checks blocking legitimate hotfix releases.

---

## 2. Severity Classification

| Severity | Criteria | Response SLA | Notification Channel |
| :--- | :--- | :--- | :--- |
| **`SEV-1` (Critical)** | Shared central YAML template repo change broke all downstream product teams' production deployments simultaneously. | 15 minutes | PagerDuty + Platform CI/CD On-Call |
| **`SEV-2` (High)** | Single production data pipeline blocked from deploying an urgent hotfix due to YAML/stage/check error. | 30 minutes | `#devops-support` + Pipeline Owner |
| **`SEV-3` (Medium)** | PR validation pipeline failing on feature branch due to developer YAML syntax mistake. | 4 hours | PR comment / Team chat |

---

## 3. Symptoms

- Azure Pipelines UI immediately fails with red banner before allocating an agent:
  - `/pipelines/azure-pipelines.yml (Line: 42, Col: 11): Unexpected value 'dependsOn'`
  - `Template 'templates/deploy-dacpac.yml@platform-templates' could not be found at ref 'refs/heads/main'`
  - `A template expression is not allowed in this context`
  - `Unable to find variable group 'vg-prod-secrets' or unauthorized access`
- A downstream stage is permanently `Skipped` or `Pending` despite upstream stage `Succeeded`.
- Branch control check fails: `Branch 'refs/heads/hotfix/inc-123' is not allowed to deploy to Environment 'prod-sql'`.

---

## 4. Immediate Containment

1. **Revert Central Template Regressions First**: If a shared template repo (`platform-templates`) commit broke multiple pipelines, `git revert` the template PR immediately and pin affected consumer pipelines to a known-good Git tag (`ref: refs/tags/v2.4.1`).
2. **Do NOT Bypass Production Environment Checks**: Never remove required approvals or branch checks on `prod` environments to push a broken YAML through; fix the branch policy or cherry-pick to `main`.
3. **Use `Preview` / Expanded YAML Validation**: Download or render the expanded YAML via Azure Pipelines REST API before re-queueing failing production runs.

---

## 5. Diagnostic Commands

### Azure CLI (Validate Pipeline YAML, Inspect Run Logs & Approvals)
```bash
# 1. Dry-run / preview final expanded YAML without executing jobs
az pipelines runs show \
  --org "https://dev.azure.com/<ORG_NAME>" \
  --project "<PROJECT_NAME>" \
  --id "<RUN_ID>" \
  -o json

# 2. Validate YAML syntax and template expansion using the AzDO Preview REST API
az rest --method post \
  --uri "https://dev.azure.com/<ORG_NAME>/<PROJECT_NAME>/_apis/pipelines/<PIPELINE_ID>/preview?api-version=7.1" \
  --body '{"previewRun": true, "yamlOverride": null}' \
  --resource "499b84ac-1321-427f-aa17-267ca6975798" \
  -o json

# 3. List failed timeline records (exact job/task failure messages)
az rest --method get \
  --uri "https://dev.azure.com/<ORG_NAME>/<PROJECT_NAME>/_apis/build/builds/<RUN_ID>/timeline?api-version=7.1" \
  --resource "499b84ac-1321-427f-aa17-267ca6975798" \
  --query "records[?result=='failed'].{Name:name, Type:type, Issues:issues[0].message}" \
  -o table
```

### Bash (Local YAML Lint & Schema Validation)
```bash
# Validate YAML structure locally before pushing fixes
yamllint -d "{extends: relaxed, rules: {line-length: disable}}" azure-pipelines.yml templates/

# Check Python-based YAML syntax across all pipeline definitions
python3 -c "import glob, yaml; [yaml.safe_load(open(f)) for f in glob.glob('**/*.yml', recursive=True)]"
```

### PowerShell (Check Pipeline Permissions on Variable Groups & Environments)
```powershell
$token = az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv
$headers = @{ Authorization = "Bearer $token" }
Invoke-RestMethod -Uri "https://dev.azure.com/<ORG_NAME>/<PROJECT_NAME>/_apis/distributedtask/variablegroups?api-version=7.1" -Headers $headers |
  Select-Object -ExpandProperty value |
  Select-Object id, name, type
```

---

## 6. Logs and Telemetry to Inspect

- **Expanded Pipeline YAML (`Download logs -> azure-pipelines-expanded.yaml`)**: Shows exact post-template expansion YAML so you can inspect resolved parameters, loops (`${{ each }}`), and conditions.
- **Stage `Initialize job` Log**: Reveals missing Variable Group authorization (`Pipeline does not have permissions to use Variable Group`), missing repository checkout tokens, or artifact download failures.
- **Environment Check Logs**: Inside `Environments -> <env-name> -> Checks`, inspect exact rejection messages for **Branch control**, **Required template**, or **Invoke Azure Function / REST API** gates.

---

## 7. Root Cause Possibilities

1. **Compile-Time (`${{ }}`) vs Runtime (`$( )`) Confusion**: `${{ if eq(variables['Build.Reason'], 'PullRequest') }}` works because `Build.Reason` is known at compile time, whereas `${{ if eq(variables['MyDynamicOutput'], 'true') }}` always evaluates empty because `MyDynamicOutput` is only set at runtime.
2. **Broken Cross-Stage Output Reference**: Referencing `$(myVar)` across stages instead of `$[ stageDependencies.<StageName>.<JobName>.outputs['<StepName>.<VarName>'] ]`.
3. **Unpinned Central Template Ref**: Consuming `ref: refs/heads/main` without semantic version tags caused an upstream breaking parameter rename to break all consumer pipelines.
4. **Missing Resource Authorization**: A newly created pipeline has not yet been granted permission on a Variable Group, Service Connection, or Environment (requires first manual "Permit" click or REST authorization).

---

## 8. Recovery Steps

### Fix 1: Correct Cross-Stage Output Variable Syntax
```yaml
stages:
  - stage: Plan
    jobs:
      - job: TfPlan
        steps:
          - bash: |
              echo "##vso[task.setvariable variable=hasChanges;isOutput=true]true"
            name: checkPlan

  - stage: Apply
    dependsOn: Plan
    # Use runtime expression $[ ] with stageDependencies for cross-stage outputs
    condition: and(succeeded(), eq(stageDependencies.Plan.TfPlan.outputs['checkPlan.hasChanges'], 'true'))
    variables:
      planChanged: $[ stageDependencies.Plan.TfPlan.outputs['checkPlan.hasChanges'] ]
    jobs:
      - deployment: DeployProd
        environment: prod-data-platform
        strategy:
          runOnce:
            deploy:
              steps:
                - bash: echo "Applying plan (changed=$(planChanged))"
```

### Fix 2: Pin Consumer Pipeline to Verified Template Release Tag
```yaml
resources:
  repositories:
    - repository: platform-templates
      type: git
      name: Platform-Core/azure-pipeline-templates
      ref: refs/tags/v2.4.1   # Pin semantic tag instead of floating refs/heads/main
```

### Fix 3: Authorize Variable Group / Environment Resource
In Azure DevOps UI on the blocked run (`Waiting for permission review`), have a Project Administrator click **Permit** (or authorize via `pipelines/pipelinePermissions` REST API).

---

## 9. Validation Steps

- [ ] `az rest .../preview` returns `200 OK` with fully rendered `finalYaml` and zero template errors.
- [ ] Pipeline dry-run / `Plan` stage evaluates cross-stage conditions accurately.
- [ ] All required Environment checks (`Branch control`, `Required template`, `Approvals`) pass without bypass.

---

## 10. Prevention Measures

- **Semantic Tagging for Shared Templates**: Version `platform-templates` with SemVer tags (`v2.x.y`) and require PR validation against canary consumer pipelines before advancing `v2` major aliases.
- **PR YAML Preview Gate**: Add a CI check calling the Azure Pipelines `/preview` API on every PR touching `.yml` templates.
- **Required Template Check**: Enforce the `Required template` check on Production Environments so only approved compliant YAML templates can deploy.

---

## 11. Escalation Criteria

- Escalate to **Platform CI/CD Engineering Lead (`SEV-1`)** if:
  - A central template bug blocks > 3 production release pipelines.
  - Azure DevOps service status reports degraded pipeline orchestration in the organization's region.

---

## 12. Post-Incident Review Template

```markdown
## Post-Incident Review: Azure Pipeline / YAML Failure
- **Incident ID**: INC-YYYY-XXXX
- **Pipeline / Template**: `<pipeline_name> (<template_ref>)`
- **Failure Phase**: [YAML Parse / Template Expansion / Environment Gate / Runtime Var]
- **Root Cause**: [Unpinned template ref / Compile vs runtime expression / Missing resource auth]
- **Action Items**:
  1. [ ] Pin template repository to semantic version tag.
  2. [ ] Add `/preview` API validation check to template repo PR gate.
```
