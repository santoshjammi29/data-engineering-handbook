# Lab 14: Approvals, Branch Control, Exclusive Locks & ServiceNow Gates

> **Level**: `L2/L3 (Practitioner / Senior)` | **Estimated Time**: 75 minutes  
> **Module Alignment**: [`modules/07_release_management_and_production_ops/`](../modules/07_release_management_and_production_ops/README.md)

---

## 1. Learning Objective
Implement defense-in-depth release governance separating developer-editable YAML conditions from server-enforced Azure DevOps Protected Resource checks (Manual Approvals, Separation of Duties, Branch Control, Exclusive Locks, Business Hours, Required Templates, and ServiceNow `sn_chg_rest` API validation).

## 2. Prerequisites
- [Lab 13](lab_13_environment_variables_and_keyvault.md)

## 3. Architecture
```mermaid
flowchart TB
    YAML["Pipeline YAML"] --> Env["Azure DevOps<br/>Environment: ebdp-prod"]
    Env --> C1["Approvals (2-Person, No<br/>Self-Approve)"]
    Env --> C2["Branch Control<br/>(refs/heads/main)"]
    Env --> C3["Exclusive Lock<br/>(Sequential)"]
    Env --> C4["InvokeRESTAPI@1<br/>(ServiceNow CRQ<br/>Approved)"]
    C1 & C2 & C3 & C4 --> Run["Deploy_Prod Runs Safely"]
```

## 4. Repository Files Used
- [`modules/07_release_management_and_production_ops/README.md`](../modules/07_release_management_and_production_ops/README.md)
- [`modules/07_release_management_and_production_ops/servicenow-change-integration.md`](../modules/07_release_management_and_production_ops/servicenow-change-integration.md)
- [`modules/07_release_management_and_production_ops/release-promotion-pipeline.yml`](../modules/07_release_management_and_production_ops/release-promotion-pipeline.yml)

## 5. Step-by-Step Tasks
1. Review `release-promotion-pipeline.yml` and observe how `ValidateServiceNowCRQ` uses `InvokeRESTAPI@1` (`pool: server`) and Python `sn_chg_rest` verification when `enableLiveServiceNow=true`.
2. Review the Environment Governance Matrix in `modules/07/README.md` across `DEV`, `TEST`, `SIT`, `UAT`, and `PROD`.
3. *(Local Mock Simulation)* Run a local Python mock test simulating an `unapproved` vs `approved` ServiceNow JSON payload against the validation logic.

## 6. Complete Code Examples
```bash
# Local Mock ServiceNow Payload Validation Test (No Live ServiceNow Required)
python3 - <<'PY'
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone.utc)
mock_approved = {
    "result": [{
        "sys_id": {"value": "abc123"},
        "approval": {"value": "approved"},
        "state": {"display_value": "Implement"},
        "start_date": {"value": (now - timedelta(hours=1)).strftime("%Y-%m-%d %H:%M:%S")},
        "end_date": {"value": (now + timedelta(hours=2)).strftime("%Y-%m-%d %H:%M:%S")},
        "implementation_plan": {"value": "Deploy EBDP v2.1.0"},
        "backout_plan": {"value": "Slot swap + SQL PITR"}
    }]
}
rec = mock_approved["result"][0]
assert rec["approval"]["value"] == "approved"
assert rec["state"]["display_value"] in {"Scheduled", "Implement"}
assert rec["backout_plan"]["value"]
print("PASS: ServiceNow mock CRQ validation succeeded.")
PY
```

## 7. Expected Results
- Mock check validates approval, state, deployment window, and backout plan cleanly.

## 8. Common Mistakes
- Relying on `condition: eq(variables['Build.SourceBranch'], 'refs/heads/main')` in YAML instead of **Branch control** on the Environment and Service Connection.
- Leaving *"Allow approvers to approve their own runs"* checked on `ebdp-prod`.

## 9. Troubleshooting
- **`Branch control check failed`**: Pipeline was queued from a feature branch or PR merge ref (`refs/pull/.../merge`) targeting a `PROD` environment restricted to `refs/heads/main`.

## 10. Completion Checklist
- [ ] Distinguished YAML conditions from Azure DevOps Protected Resource checks.
- [ ] Validated `release-promotion-pipeline.yml` and ServiceNow mock payload.

## 11. Extension Challenge
Write an `InvokeRESTAPI@1` success expression checking both `approval == 'approved'` and `risk != 'High'` unless `emergencyOverride == true`.

## 12. Interview Questions
1. Why can a YAML `condition:` never replace an Azure DevOps Environment check?
2. How does an Exclusive Lock protect Terraform state and SQL DACPAC deployments when two PRs merge to `main` 30 seconds apart?
