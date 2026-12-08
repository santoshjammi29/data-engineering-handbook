# Lab 19: ADF, SQL DACPAC & Logic Apps Cross-Service Incident Simulation

> **Level**: `L3 (Senior Engineer)` | **Estimated Time**: 90 minutes  
> **Module Alignment**: [`modules/13_enterprise_data_platform_production_support/`](../modules/13_enterprise_data_platform_production_support/README.md)

---

## 1. Learning Objective
Diagnose multi-service failures across Azure SQL DACPAC (`SqlPackage`), Azure Data Factory (triggers, IR, parameters), and Azure Logic Apps (Consumption & Standard `connections.json`), separating initial alerts from root causes using read-only diagnostics.

## 2. Prerequisites
- [Lab 03](lab_03_sql_dacpac_sqlpackage.md), [Lab 04](lab_04_adf_logicapps_cicd.md), [Module 13](../modules/13_enterprise_data_platform_production_support/adf-sql-logicapps-deep-troubleshooting.md)

## 3. Architecture
```mermaid
flowchart LR
    SQL["SQL DACPAC"] --> ADF["ADF Pipeline"] --> LA["Logic App Alert"] --> Mon["Log Analytics KQL"]
```

## 4. Repository Files Used
- [`modules/13_enterprise_data_platform_production_support/adf-sql-logicapps-deep-troubleshooting.md`](../modules/13_enterprise_data_platform_production_support/adf-sql-logicapps-deep-troubleshooting.md)
- [`modules/13_enterprise_data_platform_production_support/cross-service-incident-simulations.md`](../modules/13_enterprise_data_platform_production_support/cross-service-incident-simulations.md)
- [`modules/13_enterprise_data_platform_production_support/azure-monitor-kql-observability.md`](../modules/13_enterprise_data_platform_production_support/azure-monitor-kql-observability.md)

## 5. Step-by-Step Tasks
1. Trace **Simulation 1** (SQL rename breaks ADF + Power BI), **Simulation 6** (Key Vault rotation breaks Logic Apps + ADF), and **Simulation 9** (`TableDataMotion` `Sch-M` lock cascades to timeouts).
2. Classify every diagnostic command in `adf-sql-logicapps-deep-troubleshooting.md` into `[READ-ONLY]` vs `[MUTATING]`.
3. Validate `DeployReport` safety locally against `EnterpriseBankingDwh` publish profiles.

## 6. Complete Code Examples
```bash
# Local Verification of SQL Safety Invariants & ADF Parameter Isolation
python3 - <<'PY'
import json, pathlib, xml.etree.ElementTree as ET
prod_xml = ET.fromstring(pathlib.Path("projects/enterprise-azure-data-platform-devops/sql/EnterpriseBankingDwh/PublishProfiles/prod.publish.xml").read_text())
ns = {"msb": "http://schemas.microsoft.com/developer/msbuild/2003"}
assert prod_xml.find(".//msb:BlockOnPossibleDataLoss", ns).text == "True"
assert prod_xml.find(".//msb:DropObjectsNotInSource", ns).text == "False"

prod_adf = json.loads(pathlib.Path("projects/enterprise-azure-data-platform-devops/adf/parameters/prod.parameters.json").read_text())
assert "prod" in prod_adf["parameters"]["sqlServerFqdn"]["value"]
print("PASS: SQL safety flags & PROD ADF parameter isolation verified.")
PY
```

## 7. Expected Results
- Script verifies `BlockOnPossibleDataLoss=True`, `DropObjectsNotInSource=False`, and `prod` ADF endpoint isolation.

## 8. Common Mistakes
- Running `KILL <spid>` on a massive `tmp_ms_xx` SQL rebuild without understanding transaction rollback duration.
- Leaving `PROD` ADF triggers in `Stopped` state after an aborted ARM deployment.

## 9. Troubleshooting
- **Logic App Standard `403` after deployment**: Verify `connections.json` `ManagedServiceIdentity` and API Connection `accessPolicies`.

## 10. Completion Checklist
- [ ] Completed 3 cross-service incident simulations.
- [ ] Verified read-only diagnostic sequence across SQL, ADF, and Logic Apps.

## 11. Extension Challenge
Write a KQL query joining `AzureActivity` (`deployments/write`) with `ADFPipelineRun` failures within 30 minutes after release.

## 12. Interview Questions
1. An ADF deployment aborted 10 minutes ago and now no nightly batches are running, yet zero failures show in ADF Monitor. What happened?
2. Why can deploying a `v1.3` DACPAC to roll back `v1.4` fail or cause data loss?
