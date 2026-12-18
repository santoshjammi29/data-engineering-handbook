# ServiceNow (SNOW) Change Management & ITSM Integration Design

> **Terminology Note on "SM9" vs. ServiceNow (SNOW)**:  
> In enterprise banking delivery environments, **"SM9"** traditionally refers to **Micro Focus / OpenText Service Manager 9 (formerly HP Service Manager)**, whereas **"SNOW"** refers to **ServiceNow ITSM**. Because both systems share ITIL Change Request (`CRQ` / `CHG`) concepts, teams migrating from SM9 to ServiceNow occasionally use "SM9" informally when referring to enterprise Change Management gates.  
> In this handbook, all REST API integrations target **ServiceNow Change Management (`sn_chg_rest/v1/change`)** as the primary ITSM track; the same architectural pattern (pre-PROD approval gate -> deployment metadata recording -> post-deploy closure) applies if your enterprise still runs an SM9 REST/SOAP adapter.

---

## 1. Why Non-Empty Field Checks Are Not Governance

> [!CAUTION]
> **Anti-Pattern**: Checking `if [[ "${{ parameters.changeRequestNumber }}" != "CHG0000000" ]]` in YAML only checks that a string was typed at queue time. A developer could type `CHG1234567` for an unapproved, rejected, or expired change ticket and still deploy to `PROD`!

A real ITSM integration must verify **server-side state** against ServiceNow:
1. **Existence & State**: The Change Request exists and is in **`Scheduled` / `Implement`** (with `approval == 'approved'`).
2. **Risk & Change Type**: Normal / Standard / Emergency classification matches the pipeline stage.
3. **Deployment Window**: Current UTC timestamp is within `start_date` and `end_date` (or `planned_start` / `planned_end`).
4. **Required Plans**: `implementation_plan` and `backout_plan` are populated.
5. **Bidirectional Traceability**: Pipeline records `Build.BuildNumber`, `Build.SourceVersion`, artifact SHA256, and environment status back onto the ServiceNow `work_notes` and `close_notes`.

---

## 2. End-to-End Change Lifecycle Sequence

```mermaid
%%{init: {'sequence': {'actorMargin': 20, 'width': 120}}}%%
sequenceDiagram
    participant ADO as Azure DevOps<br/>Pipeline
    participant Gate as ADO<br/>Environment<br/>Gate<br/>(InvokeRESTAPI@1<br/>/ Check)
    participant SNOW as ServiceNow<br/>(sn_chg_rest<br/>API)
    participant CAB as CAB /<br/>Technical<br/>Approvers

    ADO->>SNOW: 1. POST<br/>/api/sn_chg_rest/v1/change/normal<br/>(Create CRQ or link<br/>existing)
    SNOW-->>ADO: Return sys_id + number<br/>(CHG0042108)
    CAB->>SNOW: 2. Review Risk,<br/>Implementation<br/>Plan, Backout Plan & Approve
    ADO->>Gate: 3. Deploy_PROD stage<br/>requests<br/>ebdp-prod Environment
    Gate->>SNOW: 4. GET<br/>/api/sn_chg_rest/v1/change/<br/>{sys_id}<br/>(Verify state=Implement,<br/>approval=approved, window<br/>active)
    SNOW-->>Gate: 200 OK (Approved & within<br/>window)
    Gate-->>ADO: 5. Gate Passed → Execute<br/>PROD<br/>Deployment
    ADO->>SNOW: 6. PATCH<br/>/api/sn_chg_rest/v1/change/<br/>{sys_id}<br/>(Record BuildId, Commit SHA,<br/>Smoke<br/>Status, Close Code)
```

---

## 3. ServiceNow REST API Interface (`sn_chg_rest/v1/change`)

### 3.1 Authentication & Least-Privilege Role
- Create a dedicated ServiceNow integration user (`svc_ado_cicd`) with **`sn_change_write`** and **`itil`** roles (never global `admin`).
- Store the ServiceNow OAuth client secret or API token in **Azure Key Vault** linked via Variable Group `vg-ebdp-prod`, or inside an Azure DevOps **Generic Service Connection** (`sc-servicenow-prod`) restricted strictly to authorized production pipelines.

### 3.2 Azure DevOps Environment Check (`InvokeRESTAPI@1` Gate)
Configure in **Azure DevOps → Pipelines → Environments → `ebdp-prod` → Approvals and checks → Invoke REST API**:
- **Service Connection**: `sc-servicenow-prod` (`https://<instance>.service-now.com`)
- **Method**: `GET`
- **URL Suffix and Parameters**: `/api/sn_chg_rest/v1/change?number=$(changeRequestNumber)`
- **Success Criteria (Advanced)**:
  ```text
  and(
    eq(root['result'][0]['approval']['value'], 'approved'),
    eq(root['result'][0]['state']['display_value'], 'Implement')
  )
  ```
- **Evaluation Options**: Re-evaluate every 5 minutes, timeout 60 minutes (blocks `PROD` deployment until CAB approves and the deployment window opens).

### 3.3 Safe Python / REST Validation & Post-Deploy Update Script
Used in [`release-promotion-pipeline.yml`](./release-promotion-pipeline.yml) (supports `-DryRun` / `enableLiveServiceNow=false` for local/unlicensed testing):

```bash
# Validate CRQ approval state, window, implementation & backout plans before PROD
python3 - <<'PY'
import json, os, urllib.request
from datetime import datetime, timezone

instance = os.environ["SERVICENOW_INSTANCE_URL"].rstrip("/")
crq = os.environ["CHANGE_REQUEST_NUMBER"]
token = os.environ["SERVICENOW_BEARER_TOKEN"]

req = urllib.request.Request(
    f"{instance}/api/sn_chg_rest/v1/change?number={crq}",
    headers={"Authorization": f"Bearer {token}", "Accept": "application/json"},
)
with urllib.request.urlopen(req, timeout=20) as resp:
    payload = json.loads(resp.read().decode("utf-8"))

records = payload.get("result", [])
assert records, f"ServiceNow CRQ {crq} not found"
rec = records[0]

approval = rec.get("approval", {}).get("value")
state = rec.get("state", {}).get("display_value")
start = datetime.fromisoformat(rec["start_date"]["value"].replace(" ", "T")).replace(tzinfo=timezone.utc)
end = datetime.fromisoformat(rec["end_date"]["value"].replace(" ", "T")).replace(tzinfo=timezone.utc)
now = datetime.now(timezone.utc)

assert approval == "approved", f"CRQ {crq} approval is '{approval}', expected 'approved'"
assert state in {"Scheduled", "Implement"}, f"CRQ {crq} state is '{state}', expected Scheduled/Implement"
assert start <= now <= end, f"Current UTC {now.isoformat()} outside change window {start}..{end}"
assert rec.get("implementation_plan", {}).get("value"), "Missing implementation_plan"
assert rec.get("backout_plan", {}).get("value"), "Missing backout_plan"
print(f"Verified ServiceNow CRQ {crq}: state={state}, approval={approval}")
PY
```

### 3.4 Post-Deployment Metadata Update (`PATCH`)
After `Deploy_PROD` and smoke tests succeed:
```bash
curl -fsS -X PATCH \
  -H "Authorization: Bearer ${SERVICENOW_BEARER_TOKEN}" \
  -H "Content-Type: application/json" \
  -d "{
    \"work_notes\": \"Azure DevOps Build $(Build.BuildNumber) (SHA $(Build.SourceVersion)) deployed cleanly. Smoke tests: PASSED. Pipeline URL: $(System.CollectionUri)$(System.TeamProject)/_build/results?buildId=$(Build.BuildId)\",
    \"state\": \"Review\"
  }" \
  "${SERVICENOW_INSTANCE_URL}/api/sn_chg_rest/v1/change/${CRQ_SYS_ID}"
```

---

## 4. Official Documentation References

- [ServiceNow Docs: Change Management REST API (`sn_chg_rest`)](https://developer.servicenow.com/dev.do#!/reference/api/utah/rest/change-management-api)
- [Microsoft Learn: Azure Pipelines ServiceNow Change Management Integration](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/approvals/servicenow?view=azure-devops)
- [Microsoft Learn: Invoke REST API Check in Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals?view=azure-devops#invoke-rest-api)
