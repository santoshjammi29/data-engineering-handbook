# Lab 04: Azure Data Factory ARM CI/CD & Logic Apps (Consumption vs Standard) Deployment

> **Level**: `L2 (Practitioner)` | **Estimated Time**: 90 minutes  
> **Prerequisites**: PowerShell 7 (`pwsh`), Azure CLI (`az`), `jq`  
> **Flagship Reference**: [`adf/`](../projects/enterprise-azure-data-platform-devops/adf/) & [`logicapps/`](../projects/enterprise-azure-data-platform-devops/logicapps/)

---

## Learning Objectives
1. Explain the ADF GitOps workflow (`feature branch` -> `main` -> `adf_publish` ARM template -> `TEST/UAT/PROD` override).
2. Customize `arm-template-parameters-definition.json` to parameterize ADLS URLs, Key Vault URIs, and SQL FQDNs cleanly.
3. Contrast **Logic Apps Consumption** (ARM template per workflow + managed API connections) with **Logic Apps Standard** (single-tenant zip deployment + `host.json` + `connections.json`).

---

## Exercises

### Exercise 4.1 — Validate ADF Custom Parameterization & Environment Overrides
Inspect:
- [`arm-template-parameters-definition.json`](../projects/enterprise-azure-data-platform-devops/adf/arm-template-parameters-definition.json)
- [`parameters/dev.parameters.json`](../projects/enterprise-azure-data-platform-devops/adf/parameters/dev.parameters.json)
- [`parameters/prod.parameters.json`](../projects/enterprise-azure-data-platform-devops/adf/parameters/prod.parameters.json)

Verify that **zero connection strings or secrets** appear in any `.parameters.json` file; only environment endpoint URLs and Key Vault URIs are overridden.

### Exercise 4.2 — Walk Through Safe ADF Trigger Lifecycle Automation
Review [`Manage-AdfTriggers.ps1`](../projects/enterprise-azure-data-platform-devops/adf/scripts/Manage-AdfTriggers.ps1):
1. **Pre-Deployment (`-Action Stop`)**: Queries `Get-AzDataFactoryV2Trigger`, stops only `Started` triggers so ARM deployment does not fail with `TriggerCannotBeUpdatedWhileActive`.
2. **Post-Deployment (`-Action Start -DeleteOrphanedResources`)**: Parses `ARMTemplateForFactory.json`, deletes orphaned triggers removed from Git, and restarts only triggers declared in the release.

### Exercise 4.3 — Package & Inspect Logic Apps Standard vs Consumption
Compare:
- `logicapps/consumption/template.json` + `parameters.dev.json` (uses Key Vault reference for `teamsWebhookUrl`)
- `logicapps/standard/` (`host.json`, `connections.json` using `ManagedServiceIdentity`, `parameters.json`, and `workflows/alert-dispatcher/workflow.json`)

---

## Verification Commands

```bash
# 1. Validate all ADF and Logic Apps JSON definitions
python3 -c "
import json, pathlib
for folder in ['adf', 'logicapps']:
    for p in sorted((pathlib.Path('projects/enterprise-azure-data-platform-devops') / folder).rglob('*.json')):
        json.loads(p.read_text(encoding='utf-8'))
        print('PASS JSON:', p)
"

# 2. Verify no hardcoded secrets or SAS signatures exist in parameter files
grep -rnE "(AccountKey=|SharedAccessSignature|sig=|password)" \
  projects/enterprise-azure-data-platform-devops/adf \
  projects/enterprise-azure-data-platform-devops/logicapps || echo "PASS: Zero hardcoded secrets"

# 3. Package Logic App Standard zip archive locally to verify structure
(cd projects/enterprise-azure-data-platform-devops/logicapps/standard && zip -r /tmp/lab04-la-standard.zip .)
unzip -l /tmp/lab04-la-standard.zip
```

---

## Deliverables
- [ ] All ADF and Logic Apps JSON files validated cleanly.
- [ ] Verified `Manage-AdfTriggers.ps1` implements `-Action Stop` and `-Action Start -DeleteOrphanedResources` with `SupportsShouldProcess`.
- [ ] Built `/tmp/lab04-la-standard.zip` containing `host.json`, `connections.json`, `parameters.json`, and `workflows/alert-dispatcher/workflow.json` at zip root.
