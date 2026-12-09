# 🚨 Production Runbook 09: Azure DevOps Service Connection Authentication Failures (WIF / Entra ID / RBAC)

> **Incident Severity**: `SEV-1`  
> **Domain**: Identity Federation, RBAC & Azure DevOps Control Plane  
> **Target Systems**: Azure DevOps ARM Service Connections, Microsoft Entra ID Workload Identity Federation (WIF), Azure RBAC, Managed Identities  
> **Objective**: Diagnose and resolve OIDC federated token exchange failures (`AADSTS70021`), expired legacy secrets (`AADSTS7000222`), and missing Azure RBAC permissions (`AuthorizationFailed`) without weakening least-privilege boundaries.

---

## Emergency Decision Tree

```mermaid
flowchart TD
    Alert["SEV-1 Alert: AzureCLI /<br/>Terraform / ARM Task<br/>Fails Auth or<br/>Authorization"] --> ErrType{"Error Code Pattern?"}

    ErrType -->|"AADSTS70021: No<br/>matching federated<br/>identity"| CheckFIC["Step 1: Compare Entra<br/>App FIC Issuer / Subject<br/>Against AzDO Service<br/>Connection"]
    ErrType -->|"AADSTS7000222 /<br/>7000215: Expired<br/>Secret"| RotateOrWIF["Step 1: Convert Service<br/>Connection to<br/>Workload Identity<br/>Federation"]
    ErrType -->|"AuthorizationFailed<br/>(HTTP 403)"| CheckRBAC["Step 1: Audit<br/>Subscription / RG RBAC<br/>and Key Vault / Storage<br/>Roles"]
    ErrType -->|"Conditional Access /<br/>CAE / IP Block"| CheckCA["Step 1: Inspect Entra<br/>Workload ID<br/>Conditional Access<br/>Policies"]

    CheckFIC --> FixSubject["Update Federated<br/>Credential Subject to<br/>sc://Org/Project/<br/>ServiceConnection"]
    RotateOrWIF --> VerifySC["Verify Service<br/>Connection in AzDO UI"]
    CheckRBAC --> AssignLeastPriv["Assign Scoped RBAC Role<br/>via IaC PR"]
    CheckCA --> WhitelistWIF["Adjust Workload ID<br/>Policy or Agent NAT IP"]
```

---

## 1. Incident Description

Azure DevOps interacts with Azure subscriptions via **ARM Service Connections** backed by Microsoft Entra ID App Registrations or User-Assigned Managed Identities. Modern deployments use **Workload Identity Federation (WIF / OIDC)** so Azure DevOps exchanges a short-lived signed JWT (`api://AzureADTokenExchange`) for an Entra access token with zero stored client secrets.

Authentication and authorization breakages commonly arise when:
- A service connection or project is renamed, breaking the exact WIF `subject` match (`sc://<org>/<project>/<connection>`).
- A legacy secret-based service connection expires silently (`AADSTS7000222`).
- The backing Service Principal lacks least-privilege RBAC (`Contributor`, `Storage Blob Data Contributor`, or `User Access Administrator` with conditions) at the target Resource Group or Subscription scope.

---

## 2. Severity Classification

| Severity | Criteria | Response SLA | Notification Channel |
| :--- | :--- | :--- | :--- |
| **`SEV-1` (Critical)** | Production deployment service connection failing `AADSTS*` or `403 AuthorizationFailed` during active incident remediation or release window. | 15 minutes | PagerDuty + Platform IAM On-Call |
| **`SEV-2` (High)** | Staging/Pre-Prod service connection broken after Entra ID or RBAC refactoring, halting promotion gates. | 30 minutes | `#devops-support` + Identity Owner |
| **`SEV-3` (Medium)** | Dev/Sandbox service connection missing permission for newly introduced Azure resource type. | 4 hours | Team MS Teams / Slack channel |

---

## 3. Symptoms

- `AzureCLI@2`, `AzureResourceManagerTemplateDeployment@3`, or `TerraformCLI@1` fails with:
  - `AADSTS700213: No matching federated identity record found for presented assertion subject 'sc://<ORG>/<PROJECT>/<SC_NAME>'.`
  - `AADSTS7000222: The provided client secret keys for app '<APP_ID>' are expired.`
  - `ERROR: (AuthorizationFailed) The client '<OBJECT_ID>' with object id '<OBJECT_ID>' does not have authorization to perform action 'Microsoft.Resources/deployments/write' over scope '/subscriptions/<SUB_ID>/resourceGroups/<RG_NAME>'.`
  - `TF400898` or `Pipeline does not have permissions to use Service Connection`.

---

## 4. Immediate Containment

1. **Do NOT Grant `Owner` Subscription-Wide as a Quick Fix**: Never assign `Owner` or broad `Contributor` at Management Group/Subscription root just to clear a `403`; scope the exact missing RBAC role to the target Resource Group.
2. **Do NOT Revert WIF to Static Secrets**: If WIF fails with `AADSTS700213`, fix the Federated Identity Credential `subject` or `issuer` rather than creating a long-lived client secret.
3. **Verify Pipeline Authorization**: Ensure the failing pipeline is authorized in **Project Settings -> Service connections -> Security**.

---

## 5. Diagnostic Commands

### Azure CLI (Inspect App Registration, Federated Credentials & RBAC Assignments)
```bash
# 1. Inspect Federated Identity Credentials (issuer, subject, audiences) on the App
az ad app federated-credential list --id "<APP_CLIENT_ID>" -o table

# 2. Check existing non-federated client secrets (check endDateTime for expiry)
az ad app credential list --id "<APP_CLIENT_ID>" \
  --query "[].{KeyId:keyId, DisplayName:displayName, EndDate:endDateTime}" -o table

# 3. Verify the Service Principal object ID and enabled status
az ad sp show --id "<APP_CLIENT_ID>" \
  --query "{DisplayName:displayName, ObjectId:id, AccountEnabled:accountEnabled}" -o json

# 4. List all RBAC role assignments for this Service Principal on the target RG
az role assignment list \
  --assignee "<APP_CLIENT_ID>" \
  --scope "/subscriptions/<SUBSCRIPTION_ID>/resourceGroups/<RG_NAME>" \
  --query "[].{Role:roleDefinitionName, Scope:scope, Condition:condition}" \
  -o table
```

### PowerShell (Inspect AzDO Service Connection Metadata via REST API)
```powershell
$token = az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv
$headers = @{ Authorization = "Bearer $token" }
$uri = "https://dev.azure.com/<ORG_NAME>/<PROJECT_NAME>/_apis/serviceendpoint/endpoints?endpointNames=<SC_NAME>&api-version=7.1"
$sc = (Invoke-RestMethod -Uri $uri -Headers $headers).value[0]
$sc | Select-Object id, name, type, isReady, @{n="AuthScheme";e={$_.authorization.scheme}}, @{n="Issuer";e={$_.authorization.parameters.workloadIdentityFederationIssuer}}, @{n="Subject";e={$_.authorization.parameters.workloadIdentityFederationSubject}}
```

### Bash (Simulate Exact RBAC Check for Failing ARM Action)
```bash
# Verify whether the Service Principal holds a specific ARM action via role definition
az role definition list --name "Contributor" --query "[0].permissions[0].notActions" -o json
```

---

## 6. Logs and Telemetry to Inspect

- **Microsoft Entra ID `AADServicePrincipalSignInLogs` (Log Analytics KQL)**:
  ```kusto
  AADServicePrincipalSignInLogs
  | where TimeGenerated > ago(2h)
  | where AppId == "<APP_CLIENT_ID>"
  | where ResultType != "0"
  | project TimeGenerated, ResultType, ResultDescription, IPAddress, ResourceDisplayName, ConditionalAccessStatus
  | order by TimeGenerated desc
  ```
- **Azure Activity Log (`AzureActivity`)**: Filter `AuthorizationStatus == "Failed"` or `HTTP 403` to capture the exact ARM action (`Microsoft.KeyVault/vaults/write`, `Microsoft.Authorization/roleAssignments/write`) that failed.
- **Azure DevOps Service Connection Audit**: Check `Organization Settings -> Auditing` for `ServiceEndpoint` modifications or renames.

---

## 7. Root Cause Possibilities

1. **Service Connection or Project Renamed After WIF Setup**: WIF binds the Entra Federated Identity Credential `subject` to `sc://<ORG>/<PROJECT>/<SC_NAME>`. Renaming the service connection in AzDO breaks the OIDC match unless the Entra FIC is updated to match.
2. **AzDO Organization Moved to New Entra Tenant**: Changes the OIDC `issuer` GUID (`https://vstoken.dev.azure.com/<ORG_GUID>`), breaking all federated assertions.
3. **Missing `User Access Administrator` (Constrained) for Terraform**: Terraform tries to create an RBAC assignment (`azurerm_role_assignment`) for a Managed Identity, which requires `Role Based Access Control Administrator` or `User Access Administrator` in addition to `Contributor`.
4. **Expired Legacy Secret**: Service connection still using `ServicePrincipal` (secret) instead of `WorkloadIdentityFederation` hit its 1-year/2-year expiration.

---

## 8. Recovery Steps

### Fix A: Repair Federated Identity Credential Subject Mismatch
```bash
# Update or recreate the Federated Identity Credential on the Entra App / Managed Identity
az ad app federated-credential create \
  --id "<APP_CLIENT_ID>" \
  --parameters '{
    "name": "azdo-prod-data-platform",
    "issuer": "https://vstoken.dev.azure.com/<AZDO_ORG_GUID>",
    "subject": "sc://<ORG_NAME>/<PROJECT_NAME>/<SERVICE_CONNECTION_NAME>",
    "description": "Azure DevOps WIF for prod-data-platform",
    "audiences": ["api://AzureADTokenExchange"]
  }'
```
Then click **Verify** on the Service Connection in Azure DevOps UI.

### Fix B: Convert Legacy Secret Service Connection to WIF
In **Project Settings -> Service connections -> `<SC_NAME>` -> Edit -> Convert to Workload identity federation**.

### Fix C: Grant Minimal Missing RBAC Role (e.g., Terraform RBAC Assignment Capability)
```bash
# Grant constrained RBAC Administrator role ONLY at target Resource Group scope
az role assignment create \
  --assignee-object-id "<SP_OBJECT_ID>" \
  --assignee-principal-type "ServicePrincipal" \
  --role "Role Based Access Control Administrator" \
  --scope "/subscriptions/<SUBSCRIPTION_ID>/resourceGroups/<RG_NAME>"
```

---

## 9. Validation Steps

- [ ] Click **Verify** in Azure DevOps Service Connection settings and observe `Verification Succeeded`.
- [ ] Run a canary `AzureCLI@2` step (`az account show --query "{sub:id, user:user.name}"`) using the service connection and confirm success.
- [ ] Confirm `AADServicePrincipalSignInLogs` records `ResultType == 0` with `FederatedToken` authentication.

---

## 10. Prevention Measures

- **Standardize on WIF + User-Assigned Managed Identity (UAMI)**: Eliminate 100% of Entra App client secrets from Azure DevOps service connections.
- **Terraform-Managed Service Connections & FICs**: Provision Entra UAMIs, RBAC assignments, and `azurerm_federated_identity_credential` via Landing Zone IaC so names and subjects cannot drift.
- **Separate Plan vs Deploy Identities**: Use a read-only `Reader` + `Storage Blob Data Reader` identity for PR `terraform plan` and a scoped deployment identity gated by Production Environment approvals for `apply`.

---

## 11. Escalation Criteria

- Escalate to **Entra ID / Cloud Security Lead (`SEV-1`)** if:
  - Conditional Access for Workload Identities is blocking Azure DevOps OIDC token exchanges across multiple projects.
  - Service Principal shows `AccountEnabled: false` due to security suspension.

---

## 12. Post-Incident Review Template

```markdown
## Post-Incident Review: Service Connection Authentication Failure
- **Incident ID**: INC-YYYY-XXXX
- **Service Connection / App ID**: `<sc_name> (<app_id>)`
- **Error Code**: [AADSTS700213 / AADSTS7000222 / AuthorizationFailed]
- **Root Cause**: [Renamed SC breaking WIF subject / Expired secret / Missing scoped RBAC]
- **Action Items**:
  1. [ ] Manage FIC and RBAC via Landing Zone Terraform module.
  2. [ ] Audit all remaining secret-based service connections for WIF migration.
```
