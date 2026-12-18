# Lab 18: Power BI Production Incident Investigation

> **Level**: `L2/L3 (Practitioner / Senior)` | **Estimated Time**: 75 minutes  
> **Module Alignment**: [`modules/14_powerbi_fabric_cicd_and_production_support/powerbi-production-incidents.md`](../modules/14_powerbi_fabric_cicd_and_production_support/powerbi-production-incidents.md)

---

## 1. Learning Objective
Systematically diagnose Power BI production failures—separating UI/visual slowness, RLS leakage, Gateway outages, Capacity throttling, and upstream SQL/ADF breaks using the Power BI Troubleshooting Decision Tree.

## 2. Prerequisites
- [Lab 17](lab_17_powerbi_deployment_automation.md), [Module 14](../modules/14_powerbi_fabric_cicd_and_production_support/powerbi-production-incidents.md)

## 3. Architecture
```mermaid
flowchart TB
    Symptom["Broken Executive Report"] --> Access["1. Access & RLS Check"]
    Access --> Refresh["2. Refresh History &<br/>Params"]
    Refresh --> Source["3. SQL / Gateway<br/>Reachability"]
    Source --> Cap["4. Capacity Metrics &<br/>DAX Studio"]
```

## 4. Repository Files Used
- [`modules/14_powerbi_fabric_cicd_and_production_support/powerbi-production-incidents.md`](../modules/14_powerbi_fabric_cicd_and_production_support/powerbi-production-incidents.md)
- [`modules/13_enterprise_data_platform_production_support/cross-service-incident-simulations.md`](../modules/13_enterprise_data_platform_production_support/cross-service-incident-simulations.md)

## 5. Step-by-Step Tasks
1. Walk through the Power BI Decision Tree for 3 simulated failures: (a) Refresh `Timeout/Memory`, (b) User sees all regions despite RLS, (c) `PROD` report shows `UAT` numbers.
2. Inspect the KQL query for `PowerBIDatasetsWorkspace` slow queries (`DurationMs > 10000`) and REST `/refreshes?$top=5` diagnostic call.
3. Run the local incident triage rubric check below.

## 6. Complete Code Examples
```bash
# Local Triage Rubric Verification (Simulates REST refresh history inspection)
python3 - <<'PY'
import json
mock_refresh_history = [
    {"requestId": "req-991", "status": "Failed", "refreshType": "Scheduled",
     "serviceExceptionJson": '{"errorCode":"DM_GWPipeline_Gateway_DataSourceAccessError"}'}
]
latest = mock_refresh_history[0]
assert latest["status"] == "Failed"
err = json.loads(latest["serviceExceptionJson"])["errorCode"]
print(f"Identified root category: {err} -> Inspect Gateway Cluster & Data Source Credentials")
PY
```

## 7. Expected Results
- Triage script extracts `DM_GWPipeline_Gateway_DataSourceAccessError` and maps directly to Gateway/Credential recovery.

## 8. Common Mistakes
- Blaming Power BI DAX when the root cause is an ADF pipeline that landed 0 rows (`Simulation 2`).
- Scaling up Fabric SKU (`F64 -> F128`) before checking VertiPaq Analyzer for high-cardinality unused GUID columns.

## 9. Troubleshooting
- **Slow report with fast DAX in DAX Studio**: Use Performance Analyzer to isolate `Visual Display` (too many visuals/cards on one canvas).

## 10. Completion Checklist
- [ ] Practiced all 20 Power BI incident playbooks in `powerbi-production-incidents.md`.
- [ ] Mapped Gateway, RLS, XMLA, Capacity, and Refresh error codes to exact fixes.

## 11. Extension Challenge
Design an automated Logic App alert that polls `GET /datasets/{id}/refreshes?$top=1` after ADF completes and pages `#dataops-alerts` on failure.

## 12. Interview Questions
1. How do you distinguish a DAX Formula Engine bottleneck from a Storage Engine or Visual Rendering bottleneck?
2. A Power BI report says "Refresh Succeeded" at 06:00 UTC, yet shows stale data from 2 days ago. What are 3 possible causes?
