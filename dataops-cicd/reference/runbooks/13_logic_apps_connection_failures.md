# 🚨 Production Runbook 13: Azure Logic Apps Connection Failures (Consumption vs Standard)

> **Incident Severity**: `SEV-2`  
> **Domain**: Enterprise Integration & Workflow Orchestration  
> **Target Systems**: Azure Logic Apps (Consumption `Microsoft.Logic/workflows` & Standard `Microsoft.Web/sites`), Managed API Connections (`Microsoft.Web/connections`), `connections.json`, Key Vault References  
> **Objective**: Diagnose and recover broken Managed API Connections, expired OAuth consent tokens, missing Standard Access Policies (`connectionRuntimeUrl` / `authentication`), and Key Vault reference failures after Logic Apps deployments.

---

## Emergency Decision Tree

```mermaid
flowchart TD
    Alert["SEV-2 Alert: Logic App<br/>Workflow Failing with<br/>401 / 403 / BadRequest<br/>on Connector"] --> Tier{"Logic App Hosting<br/>Model?"}

    Tier -->|"Consumption (ARM<br/>Workflow)"| CheckApiConn["Step 1: Check<br/>Microsoft.Web/connections<br/>statuses and<br/>Parameter<br/>Values"]
    Tier -->|"Standard<br/>(Single-Tenant App<br/>Service)"| CheckStd["Step 1: Inspect<br/>connections.json, App<br/>Settings, and Key<br/>Vault Reference Status"]

    CheckApiConn --> ConnStatus{"API Connection Status?"}
    ConnStatus -->|"Unauthenticated /<br/>Error"| ReauthOAuth["Re-Authorize OAuth<br/>Consent or Switch to<br/>Managed Identity Auth"]
    ConnStatus -->|"Connection Gateway<br/>/ VNet Timeout"| CheckISE["Inspect On-Premises<br/>Data Gateway / Private<br/>Endpoint"]

    CheckStd --> StdErr{"Standard Failure<br/>Cause?"}
    StdErr -->|"Key Vault Ref<br/>Unresolved"| FixKV["Grant Logic App<br/>System/User MI Key Vault<br/>Secrets User Role"]
    StdErr -->|"Managed API Access<br/>Policy Missing"| FixAccessPolicy["Add Logic App<br/>PrincipalId to API<br/>Connection Access<br/>Policy"]
    StdErr -->|"Built-in Connector<br/>Auth Error"| FixBuiltIn["Verify ManagedIdentity<br/>/ VNet Integration in<br/>host.json and Subnet"]
```

---

## 1. Incident Description

Azure Logic Apps power event-driven orchestration across enterprise data platforms (e.g., triggering ADF/Databricks jobs from SharePoint/Service Bus/Event Grid, sending Teams/PagerDuty operational alerts, or ingesting SFTP/API payloads).

Connection failures occur differently depending on the hosting model:
- **Logic Apps Consumption**: Uses external `Microsoft.Web/connections` ARM resources. Deployments often break connections when OAuth user-consent tokens expire, when `parameterValues` are overwritten during ARM updates, or when `accessPolicies` are omitted.
- **Logic Apps Standard (Single-Tenant)**: Stores connector definitions in `connections.json` alongside App Settings (`@Microsoft.KeyVault(...)`) and uses either **Built-in VNet-native connectors** or **Managed API connections** requiring explicit `accessPolicies` linking the Logic App's Managed Identity `principalId` to the `Microsoft.Web/connections` resource and a valid `connectionRuntimeUrl`.

---

## 2. Severity Classification

| Severity | Criteria | Response SLA | Notification Channel |
| :--- | :--- | :--- | :--- |
| **`SEV-1` (Critical)** | Production Logic App ingesting live payment/settlement events or dispatching `SEV-1` incident notifications is failing 100% of triggers/actions. | 15 minutes | PagerDuty + Integration On-Call |
| **`SEV-2` (High)** | Logic App Standard deployment succeeded in CI/CD but connectors show `Unauthenticated` or `Key Vault Reference` error in Staging/Prod. | 30 minutes | `#dataops-alerts` + Integration Engineer |
| **`SEV-3` (Medium)** | Single non-critical notification connector failing in Dev/Test environment. | 4 hours | Team MS Teams / Slack channel |

---

## 3. Symptoms

- Workflow run history fails on connector action with:
  - `401 Unauthorized` / `Unauthenticated: Please check your account info and/or permissions and try again.`
  - `403 Forbidden: The client '<PRINCIPAL_ID>' does not have access to API connection '<CONN_NAME>'` (missing `accessPolicies` on Managed API connection for Logic Apps Standard).
  - `BadRequest: The 'connectionRuntimeUrl' in connections.json is missing or invalid.`
  - Logic App Standard App Settings blade shows a red `X` next to `@Microsoft.KeyVault(SecretUri=...)` (`KeyVaultSecretNotFound` or `AccessDenied`).

---

## 4. Immediate Containment

1. **Prevent Poison-Message Loss**: If a Logic App Standard Service Bus / Event Hub trigger fails downstream actions due to broken connection auth, verify dead-lettering or retry policies (`retryPolicy`) are active before resubmitting failed runs.
2. **Do NOT Replace Managed Identity with Hardcoded Passwords**: When a connector fails auth, repair the Managed Identity RBAC / API Connection Access Policy or Key Vault reference rather than pasting plaintext connection strings into App Settings.
3. **Check Slot Swaps (Standard)**: If failure started right after a deployment slot swap, verify **Slot-Sticky** App Settings (`connections.json` endpoints and Managed Identity IDs) did not revert to staging values.

---

## 5. Diagnostic Commands

### Azure CLI (Inspect API Connections, Logic App Standard Identity & Key Vault Refs)
```bash
# 1. Inspect Managed API Connection status (Consumption or Standard managedApiConnections)
az resource show \
  --resource-group "<RG_NAME>" \
  --resource-type "Microsoft.Web/connections" \
  --name "<API_CONNECTION_NAME>" \
  --query "{name:name, statuses:properties.statuses, runtimeUrl:properties.connectionRuntimeUrl, authType:properties.parameterValueSet.name}" \
  -o json

# 2. Verify Logic App Standard Managed Identity principalId
az logicapp show \
  --resource-group "<RG_NAME>" \
  --name "<LOGICAPP_STANDARD_NAME>" \
  --query "{name:name, state:state, principalId:identity.principalId, userAssigned:identity.userAssignedIdentities}" \
  -o json

# 3. Inspect Logic App Standard App Settings and Key Vault reference health
az rest --method get \
  --uri "https://management.azure.com/subscriptions/<SUBSCRIPTION_ID>/resourceGroups/<RG_NAME>/providers/Microsoft.Web/sites/<LOGICAPP_STANDARD_NAME>/config/configreferences/appsettings?api-version=2023-12-01" \
  --query "value[].{Setting:name, Status:properties.status, Details:properties.details}" \
  -o table
```

### PowerShell (Check API Connection Access Policies & Re-List Connection Keys)
```powershell
# Inspect Access Policies on a Managed API Connection used by Logic App Standard
Get-AzResource `
  -ResourceGroupName "<RG_NAME>" `
  -ResourceType "Microsoft.Web/connections" `
  -ResourceName "<API_CONNECTION_NAME>" `
  -ExpandProperties |
  Select-Object -ExpandProperty Properties |
  Select-Object overallStatus, connectionRuntimeUrl, @{n="AccessPolicies";e={$_.accessPolicies | ConvertTo-Json -Compress}}
```

### Bash (Validate `connections.json` Parameterization in CI Artifact)
```bash
# Verify connections.json uses @appsetting() tokens and never hardcoded secrets or runtime URLs
jq '.managedApiConnections | to_entries[] | {conn: .key, auth: .value.authentication, runtimeUrl: .value.connectionRuntimeUrl}' ./logicapp-standard/connections.json
```

---

## 6. Logs and Telemetry to Inspect

- **Application Insights (`traces`, `dependencies`, `exceptions`)** for Logic Apps Standard:
  ```kusto
  traces
  | where TimeGenerated > ago(2h)
  | where customDimensions.Category has "Workflow" or message has_any ("Unauthorized", "KeyVault", "connectionRuntimeUrl")
  | project TimeGenerated, severityLevel, message, customDimensions.prop__workflowName, customDimensions.prop__actionName
  | order by TimeGenerated desc
  ```
- **Logic Apps Consumption Run History**: Inspect `Outputs` of the failing action and the `Diagnostic Settings -> WorkflowRuntime` logs in Log Analytics.
- **Key Vault Diagnostic Logs**: Check `SecretGet` `403` entries from the Logic App Standard outbound IP or Managed Identity `ObjectId`.

---

## 7. Root Cause Possibilities

1. **Missing API Connection Access Policy (Standard)**: Logic App Standard was re-created or deployed to a new slot with a new `principalId`, which was not registered under `Microsoft.Web/connections/accessPolicies`.
2. **Hardcoded `connectionRuntimeUrl` from Dev**: `connections.json` was exported straight from VS Code with a Dev `connectionRuntimeUrl` instead of `@appsetting('CONN_RUNTIME_URL')`.
3. **Key Vault Reference Resolution Failure**: Logic App Standard's Key Vault reference failed because Key Vault firewall blocked the App Service outbound IPs (missing VNet integration / Private Link) or the Managed Identity lacked `Key Vault Secrets User`.
4. **Expired OAuth User Consent (Consumption)**: An interactive user OAuth connection (Office 365 / SharePoint / Teams) expired after password/MFA policy rotation instead of using a Service Principal / Managed Identity connector.

---

## 8. Recovery Steps

### Fix A: Add Logic App Standard Identity to Managed API Connection Access Policy (Terraform / ARM)
```hcl
resource "azapi_resource" "api_connection_access_policy" {
  type      = "Microsoft.Web/connections/accessPolicies@2016-06-01"
  name      = azurerm_logic_app_standard.main.identity[0].principal_id
  parent_id = azurerm_api_connection.servicebus.id

  body = jsonencode({
    properties = {
      principal = {
        type = "ActiveDirectory"
        identity = {
          tenantId = data.azurerm_client_config.current.tenant_id
          objectId = azurerm_logic_app_standard.main.identity[0].principal_id
        }
      }
    }
  })
}
```

### Fix B: Parameterize `connections.json` Properly for Multi-Environment CI/CD
```json
{
  "managedApiConnections": {
    "servicebus": {
      "api": {
        "id": "/subscriptions/@appsetting('WORKFLOWS_SUBSCRIPTION_ID')/providers/Microsoft.Web/locations/@appsetting('WORKFLOWS_LOCATION_NAME')/managedApis/servicebus"
      },
      "connection": {
        "id": "/subscriptions/@appsetting('WORKFLOWS_SUBSCRIPTION_ID')/resourceGroups/@appsetting('WORKFLOWS_RESOURCE_GROUP_NAME')/providers/Microsoft.Web/connections/conn-sb-prod"
      },
      "connectionRuntimeUrl": "@appsetting('SB_CONNECTION_RUNTIME_URL')",
      "authentication": {
        "type": "ManagedServiceIdentity"
      }
    }
  }
}
```

### Fix C: Fix Key Vault Reference VNet Routing (Standard)
Ensure `vnet_route_all_enabled = true` and `key_vault_reference_identity` (if User-Assigned MI) are configured on `azurerm_logic_app_standard` so Key Vault calls traverse the VNet Private Endpoint.

---

## 9. Validation Steps

- [ ] `configreferences/appsettings` endpoint returns `Status: Resolved` for 100% of `@Microsoft.KeyVault(...)` settings.
- [ ] `Microsoft.Web/connections` resource shows `statuses[0].status == "Connected"`.
- [ ] Trigger a synthetic/canary workflow execution and verify `200 OK` across all connector actions; resubmit any failed production runs from the outage window.

---

## 10. Prevention Measures

- **Manage API Connections in Terraform/Bicep, Workflows in App CI/CD**: Provision `Microsoft.Web/connections` and their `accessPolicies` in IaC, exporting `connectionRuntimeUrl` directly into App Settings.
- **Prefer Managed Identity & Built-in VNet Connectors**: Avoid user-consent OAuth connections in production wherever Managed Identity or Service Principal authentication is supported.
- **CI `connections.json` Linter**: Reject PRs if `connections.json` contains literal subscription GUIDs, `*.logic.azure.com` URLs, or plaintext SAS keys instead of `@appsetting(...)`.

---

## 11. Escalation Criteria

- Escalate to **Azure Integration Architect & Security Lead (`SEV-1`)** if:
  - Multiple workflows fail due to On-Premises Data Gateway cluster outage or hub ExpressRoute disruption.
  - OAuth re-authorization requires an Entra Global/Service Account owner unavailable during on-call.

---

## 12. Post-Incident Review Template

```markdown
## Post-Incident Review: Logic Apps Connection Failure
- **Incident ID**: INC-YYYY-XXXX
- **Logic App / Model**: `<app_name> (Consumption / Standard)`
- **Failing Connector**: `<connector_name>`
- **Root Cause**: [Missing accessPolicy / Unparameterized connections.json / Key Vault ref / Expired OAuth]
- **Action Items**:
  1. [ ] Parameterize `connections.json` with `@appsetting(...)` tokens.
  2. [ ] Automate API Connection `accessPolicies` in Terraform/Bicep.
```
