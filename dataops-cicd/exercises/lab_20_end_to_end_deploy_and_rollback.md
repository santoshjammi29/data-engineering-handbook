# Lab 20: End-to-End Enterprise Deployment and Rollback Drill

> **Level**: `L3/L4 (Senior / Architect)` | **Estimated Time**: 120 minutes  
> **Module Alignment**: [`projects/enterprise-azure-data-platform-devops/`](../projects/enterprise-azure-data-platform-devops/README.md)

---

## 1. Learning Objective
Execute the full end-to-end `Enterprise Banking Data Platform (EBDP)` pipeline architecture locally (`PR_Validation` -> `Security_Validation` -> `Build_Immutable_Artifacts` -> `DEV/TEST/SIT/UAT/PROD` parity) and rehearse coordinated multi-workload rollback (`Rollback_Orchestration` + `rollback-playbook.md`).

## 2. Prerequisites
- Completed Labs `13`–`19`

## 3. Architecture
```mermaid
flowchart TB
    PR["PR_Validation"] --> Sec["Security_Validation"] --> Build["Build Once + SBOM"]
    Build --> Env["DEV → TEST → SIT → UAT →<br/>PROD"]
    Env -.->|"On Failure"| RB["Rollback_Orchestration +<br/>Playbook"]
```

## 4. Repository Files Used
- [`projects/enterprise-azure-data-platform-devops/pipelines/azure-pipelines-master.yml`](../projects/enterprise-azure-data-platform-devops/pipelines/azure-pipelines-master.yml)
- [`projects/enterprise-azure-data-platform-devops/scripts/rollback-playbook.md`](../projects/enterprise-azure-data-platform-devops/scripts/rollback-playbook.md)
- [`projects/enterprise-azure-data-platform-devops/scripts/verify-deployment.ps1`](../projects/enterprise-azure-data-platform-devops/scripts/verify-deployment.ps1)

## 5. Step-by-Step Tasks
1. Trace every template call from `azure-pipelines-master.yml` down to `stages/`, `jobs/`, `steps/`, and `variables/`.
2. Run the full repository test runner (`python3 scripts/run_tests.py`) to validate YAML, JSON, XML, Python AST, links, Mermaid diagrams, and template references.
3. Walk through `scripts/rollback-playbook.md` and `rollback-orchestration.yml` to verify rollback order across Power BI -> ADF/Logic Apps -> DABs -> SQL (Forward-Fix/PITR) -> Terraform.

## 6. Complete Code Examples
```bash
# Run full repository validation gate locally
python3 scripts/run_tests.py

# Verify every template referenced in azure-pipelines-master.yml exists on disk
python3 - <<'PY'
import pathlib, re
base = pathlib.Path("projects/enterprise-azure-data-platform-devops/pipelines")
master = (base / "azure-pipelines-master.yml").read_text()
for ref in re.findall(r"template:\s+(\S+)", master):
    target = (base / ref).resolve()
    assert target.exists(), f"Missing template: {ref}"
    print("Verified template ref:", ref)
PY
```

## 7. Expected Results
- All repository tests pass (`0 Failed`) and every template reference resolves.

## 8. Common Mistakes
- Rolling back Terraform before checking `terraform plan` for destructive resource replacement (`-/+`).
- Rebuilding artifacts in `PROD` instead of promoting the immutable build from `Build_Immutable_Artifacts`.

## 9. Troubleshooting
- **`Template not found`**: Check relative path resolution from the calling YAML file's directory (e.g., `../../variables/` from `templates/stages/`).

## 10. Completion Checklist
- [ ] Validated master pipeline and all template references.
- [ ] Rehearsed multi-workload rollback order.

## 11. Extension Challenge
Add an automated `DeployReport` XML parser step in `dacpac-deploy.yml` that fails before `/Action:Publish` if `<Operation Name="Drop" />` or `<Operation Name="TableDataMotion" />` appears in `PROD`.

## 12. Interview Questions
1. In a coordinated release touching Terraform, SQL DACPAC, ADF, Logic Apps, and Power BI, in what order should they deploy—and in what order should you roll back if Power BI or SQL fails?
2. How do you guarantee the exact artifact tested in `SIT` and `UAT` is what deploys to `PROD`?
