# Lab 13: Environment-Specific Variables and Key Vault Integration

> **Level**: `L2 (Practitioner)` | **Estimated Time**: 60 minutes  
> **Module Alignment**: [`projects/enterprise-azure-data-platform-devops/pipelines/README.md`](../projects/enterprise-azure-data-platform-devops/pipelines/README.md)

---

## 1. Learning Objective
Design and validate a 5-environment configuration architecture (`DEV → TEST → SIT → UAT → PROD`) combining YAML variable templates (`common.yml`, `environments/*.yml`), Key Vault-linked Variable Groups (`vg-ebdp-*`), Terraform `.tfvars`, and variable precedence rules.

## 2. Prerequisites
- [Lab 02](lab_02_azure_pipelines_multistage_templates.md), basic YAML and Terraform familiarity

## 3. Architecture
```mermaid
flowchart TB
    Common["variables/common.yml"] --> Env["variables/environments/<br/>dev..prod.yml"]
    Env --> VG["Key Vault Variable Group<br/>vg-ebdp-dev..prod"]
    VG --> Stage["stage-deploy-environment.yml"]
```

## 4. Repository Files Used
- [`projects/enterprise-azure-data-platform-devops/pipelines/variables/common.yml`](../projects/enterprise-azure-data-platform-devops/pipelines/variables/common.yml)
- [`projects/enterprise-azure-data-platform-devops/pipelines/variables/environments/`](../projects/enterprise-azure-data-platform-devops/pipelines/variables/environments/prod.yml)
- [`projects/enterprise-azure-data-platform-devops/pipelines/templates/stages/stage-deploy-environment.yml`](../projects/enterprise-azure-data-platform-devops/pipelines/templates/stages/stage-deploy-environment.yml)

## 5. Step-by-Step Tasks
1. Compare `dev.yml`, `test.yml`, `sit.yml`, `uat.yml`, and `prod.yml` under `pipelines/variables/environments/`.
2. Trace how `stage-deploy-environment.yml` loads `variables/environments/${{ parameters.environmentName }}.yml` and `group: vg-ebdp-${{ parameters.environmentName }}`.
3. Verify that zero secrets appear in any YAML or `.tfvars` file and validate 5-environment parity across YAML, `.tfvars`, ADF JSON, SQL Publish Profiles, and Power BI config.

## 6. Complete Code Examples
```bash
# Local 5-Environment Configuration Parity Check
python3 - <<'PY'
import json, pathlib, yaml
root = pathlib.Path("projects/enterprise-azure-data-platform-devops")
for env in ["dev", "test", "sit", "uat", "prod"]:
    yml = yaml.safe_load((root / f"pipelines/variables/environments/{env}.yml").read_text())
    vars_map = {v["name"]: v["value"] for v in yml["variables"]}
    assert vars_map["environmentName"] == env
    assert vars_map["serviceConnectionName"] == f"sc-ebdp-wif-{env}"
    assert (root / f"infra/terraform/environments/{env}.tfvars").exists()
    assert (root / f"adf/parameters/{env}.parameters.json").exists()
    assert (root / f"sql/EnterpriseBankingDwh/PublishProfiles/{env}.publish.xml").exists()
    print(f"PASS 5-env parity: {env} -> {vars_map['resourceGroupName']}")
PY
```

## 7. Expected Results
- Script outputs `PASS 5-env parity` for all 5 environments (`dev`, `test`, `sit`, `uat`, `prod`).

## 8. Common Mistakes
- Overriding the same key in both `environments/prod.yml` and `vg-ebdp-prod` (last-declared wins silently).
- Passing `prod` service connection into `dev` stage by hardcoding instead of environment-parameterized templates.

## 9. Troubleshooting
- **`Variable group vg-ebdp-prod could not be found or is not authorized`**: Authorize the pipeline under **Pipelines → Library → `vg-ebdp-prod` → Pipeline permissions**.

## 10. Completion Checklist
- [ ] Verified all 5 environment templates and Key Vault Variable Group naming.
- [ ] Executed 5-environment parity script cleanly.

## 11. Extension Challenge
Add a CI check rejecting any `prod` parameter file that contains the substring `dev`, `test`, `sit`, or `uat`.

## 12. Interview Questions
1. Explain variable precedence in Azure Pipelines across `variables/common.yml`, stage variable templates, Variable Groups, and queue-time overrides.
2. When should configuration live in Git (`environments/*.yml`) vs Azure Key Vault (`vg-ebdp-*`)?
