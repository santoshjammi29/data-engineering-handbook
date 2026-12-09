# Lab 17: Power BI Deployment Automation (PBIP, REST API & XMLA)

> **Level**: `L2/L3 (Practitioner / Senior)` | **Estimated Time**: 75 minutes  
> **Module Alignment**: [`modules/14_powerbi_fabric_cicd_and_production_support/`](../modules/14_powerbi_fabric_cicd_and_production_support/README.md)  
> **External Dependency Disclosure**: Live `api.powerbi.com` `deployAll` calls require Power BI Premium/Fabric capacity and Service Principal tenant permissions. Local validation scripts are included.

---

## 1. Learning Objective
Automate Power BI promotion across `DEV → TEST → SIT → UAT → PROD` using `powerbi-deployment-config.json`, `powerbi-deploy.yml`, Power BI REST API `deployAll`, Deployment Rules / parameter updates, and post-deployment semantic model refreshes.

## 2. Prerequisites
- [Module 14](../modules/14_powerbi_fabric_cicd_and_production_support/powerbi-deployment-automation.md)

## 3. Architecture
```mermaid
flowchart TB
    PBIP["PBIP Repository"] --> Val["job-powerbi-validation.yml"]
    Val --> Dev["DEV Workspace"]
    Dev -->|"powerbi-deploy.yml<br/>(deployAll)"| Prod["PROD Workspace"]
    Prod --> Refresh["Post-Deploy Refresh &<br/>Check"]
```

## 4. Repository Files Used
- [`projects/enterprise-azure-data-platform-devops/databricks-fabric/powerbi-deployment-config.json`](../projects/enterprise-azure-data-platform-devops/databricks-fabric/powerbi-deployment-config.json)
- [`projects/enterprise-azure-data-platform-devops/pipelines/templates/jobs/job-powerbi-validation.yml`](../projects/enterprise-azure-data-platform-devops/pipelines/templates/jobs/job-powerbi-validation.yml)
- [`projects/enterprise-azure-data-platform-devops/pipelines/templates/powerbi-deploy.yml`](../projects/enterprise-azure-data-platform-devops/pipelines/templates/powerbi-deploy.yml)

## 5. Step-by-Step Tasks
1. Inspect `powerbi-deployment-config.json` across all 5 environments (`dev`, `test`, `sit`, `uat`, `prod`).
2. Examine `powerbi-deploy.yml` and trace how `sourceStageOrder` promotes sequentially (`STAGE_ORDER - 1 -> STAGE_ORDER`).
3. Run the local Power BI/Fabric metadata integrity verification below.

## 6. Complete Code Examples
```bash
python3 - <<'PY'
import json, pathlib
cfg = json.loads(pathlib.Path("projects/enterprise-azure-data-platform-devops/databricks-fabric/powerbi-deployment-config.json").read_text())
for i, env in enumerate(["dev", "test", "sit", "uat", "prod"]):
    entry = cfg["environments"][env]
    assert entry["stageOrder"] == i
    assert f"sql-ebdp-{env}-01.database.windows.net" == entry["sqlServer"]
    print(f"PASS Power BI stage {i} ({env}): {entry['workspaceName']} -> {entry['sqlServer']}")
PY
```

## 7. Expected Results
- Script validates stage ordering `0..4` and confirms `prod` never points to a non-prod SQL Server.

## 8. Common Mistakes
- Forgetting to add the Service Principal to the Entra Security Group enabled in Power BI Tenant Settings.
- Assigning engineers `Member`/`Contributor` in `PROD` workspaces (bypasses RLS!).

## 9. Troubleshooting
- **`403 Forbidden` on `deployAll`**: Check Admin access on Deployment Pipeline AND Member/Admin on both source and target workspaces.

## 10. Completion Checklist
- [ ] Verified 5-environment Power BI configuration and `powerbi-deploy.yml`.
- [ ] Understood PBIX vs PBIP and XMLA metadata-only vs full overwrite trade-offs.

## 11. Extension Challenge
Add a validation check in `powerbi-deploy.yml` verifying `UpdateParameters` or Deployment Rules before triggering `/refreshes`.

## 12. Interview Questions
1. Why is `.pbip` (TMDL + PBIR) superior to `.pbix` for enterprise GitOps?
2. How do you deploy semantic model changes without erasing 3 years of Incremental Refresh partitions?
