# 🚨 Production Runbook 14: Azure Key Vault Access Failures (RBAC, Access Policy & Private Link)

> **Incident Severity**: `SEV-1`  
> **Domain**: Secrets Management, Zero Trust & Private Networking  
> **Target Systems**: Azure Key Vault (`Microsoft.KeyVault/vaults`), Azure Pipelines `AzureKeyVault@2`, Variable Groups, Private Endpoints, Azure DNS  
> **Objective**: Diagnose and fix Key Vault `403 Forbidden` (`AccessDenied`, `ForbiddenByFirewall`, `Caller is not authorized`) and Private Link DNS resolution issues blocking pipelines, ADF, Logic Apps, and Databricks.

---

## Emergency Decision Tree

```mermaid
flowchart TD
    Alert["SEV-1 Alert:<br/>Pipeline or<br/>Data Workload Fails<br/>Fetching Key Vault<br/>Secret / Key / Cert"] --> ErrorType{"HTTP / Error<br/>Signature?"}

    ErrorType -->|"PublicNetworkAccessIsDisabled<br/>or Client IP not<br/>authorized (403)"| CheckFirewall["Step 1: Verify Private<br/>Endpoint DNS Resolution<br/>and Agent / Service VNet<br/>Integration"]
    ErrorType -->|"Caller is not<br/>authorized to<br/>perform action<br/>(RBAC<br/>403)"| CheckRBAC["Step 1: Check<br/>enableRbacAuthorization<br/>and Assign Key Vault<br/>Secrets User"]
    ErrorType -->|"Access policy is not set<br/>for user/app<br/>(AccessPolicy 403)"| CheckPolicy["Step 1: Check Legacy<br/>Access Policy Object ID<br/>vs Application ID"]
    ErrorType -->|"SecretNotFound<br/>(404)<br/>or Disabled"| CheckSecret["Step 1: Inspect<br/>Secret<br/>Enabled Status,<br/>Version, and<br/>Expiration"]

    CheckFirewall --> FixDNS["Ensure<br/>privatelink.vaultcore.azure.net<br/>Resolves<br/>to Private IP from<br/>Agent<br/>/ ADF / Logic App"]
    CheckRBAC --> GrantKVUser["Grant Key Vault<br/>Secrets<br/>User at Vault or<br/>Single-Secret Scope"]
    CheckPolicy --> MigrateRBAC["Add Policy<br/>Temporarily<br/>and Plan RBAC<br/>Migration"]
    CheckSecret --> RestoreOrEnable["Enable Secret<br/>Version or<br/>Update Reference"]
```

---

## 1. Incident Description

Azure Key Vault serves as the central cryptographic root of trust for connection strings, signing certificates, CMK encryption keys, and third-party API secrets consumed by Azure DevOps (`AzureKeyVault@2`, linked Variable Groups), ADF Linked Services, Logic Apps Standard references, and Databricks Secret Scopes.

Because production Key Vaults enforce **Azure RBAC authorization** (`enableRbacAuthorization: true`) AND **Private Link network isolation** (`publicNetworkAccess: Disabled`), a failure in either the **identity plane** (missing `Key Vault Secrets User`) or the **network/DNS plane** (`vault.azure.net` resolving to a public IP instead of `10.x.x.x`) halts deployments and runtime jobs across the entire data platform.

---

## 2. Severity Classification

| Severity | Criteria | Response SLA | Notification Channel |
| :--- | :--- | :--- | :--- |
| **`SEV-1` (Critical)** | Production Key Vault rejecting runtime Managed Identities (ADF, Logic Apps, AKS, Databricks) or blocking emergency CI/CD secret resolution. | 15 minutes | PagerDuty + Security & Platform On-Call |
| **`SEV-2` (High)** | Staging/Pre-Prod Key Vault denying new pipeline WIF Service Principal or newly rotated secret version expired. | 30 minutes | `#secops-triage` + Vault Owner |
| **`SEV-3` (Medium)** | Dev/Sandbox Key Vault permission gap for a newly onboarded engineer or test pipeline. | 4 hours | Team MS Teams / Slack channel |

---

## 3. Symptoms

- `AzureKeyVault@2` or Linked Variable Group fails in Azure Pipelines:
  - `Client address is not authorized and caller is not a trusted service.` (`ForbiddenByFirewall`)
  - `The user, group or application 'appid=...;oid=...' does not have secrets get permission on key vault '...'.` (`AccessDenied`)
  - `Caller is not authorized to perform action on resource. Action: 'Microsoft.KeyVault/vaults/secrets/getSecret/action'` (RBAC mode `403`)
- ADF / Logic Apps fails with `Public network access is disabled and request was sent over public internet` or `KeyVaultSecretNotFound`.

---

## 4. Immediate Containment

1. **Do NOT Disable Key Vault Firewall (`publicNetworkAccess: Enabled`) in Production**: Opening a private Key Vault to `All networks` violates Zero Trust perimeter controls. Route traffic through the VNet-injected self-hosted agent pool or Managed Private Endpoint instead.
2. **Do NOT Assign `Key Vault Administrator` Broadly**: Grant strictly `Key Vault Secrets User` (data-plane read) or `Key Vault Secrets Officer`, scoped to the specific vault or single secret path (`/secrets/<secret-name>`).
3. **Check `Bypass: AzureServices` Flag Carefully**: Remember `AzureServices` bypass helps trusted first-party Azure control-plane services (like Variable Group/ARM template parameter fetch or ADF when not using Managed VNet), **not** Microsoft-hosted Azure DevOps build agents running arbitrary scripts.

---

## 5. Diagnostic Commands

### Azure CLI (Inspect Auth Mode, RBAC, Network ACLs, Private Endpoints & Secrets)
```bash
# 1. Check whether Key Vault uses RBAC vs Legacy Access Policy and inspect network rules
az keyvault show \
  --name "<KV_NAME>" \
  --resource-group "<RG_NAME>" \
  --query "{name:name, enableRbac:properties.enableRbacAuthorization, publicAccess:properties.publicNetworkAccess, defaultAction:properties.networkAcls.defaultAction, bypass:properties.networkAcls.bypass}" \
  -o json

# 2. List Azure RBAC assignments on the Key Vault
az role assignment list \
  --scope "/subscriptions/<SUBSCRIPTION_ID>/resourceGroups/<RG_NAME>/providers/Microsoft.KeyVault/vaults/<KV_NAME>" \
  --query "[].{Principal:principalName, PrincipalId:principalId, Role:roleDefinitionName, Scope:scope}" \
  -o table

# 3. Inspect Private Endpoint connections on the Key Vault
az network private-endpoint-connection list \
  --id "/subscriptions/<SUBSCRIPTION_ID>/resourceGroups/<RG_NAME>/providers/Microsoft.KeyVault/vaults/<KV_NAME>" \
  --query "[].{Name:name, Status:properties.privateLinkServiceConnectionState.status}" \
  -o table

# 4. Verify secret exists, is enabled, and check expiration date
az keyvault secret show \
  --vault-name "<KV_NAME>" \
  --name "<SECRET_NAME>" \
  --query "{name:name, enabled:attributes.enabled, expires:attributes.exp, updated:attributes.updated}" \
  -o json
```

### Bash (Verify Private Link DNS Resolution & Connectivity from Agent)
```bash
# Confirm FQDN resolves via CNAME to privatelink.vaultcore.azure.net -> 10.x.x.x
nslookup <KV_NAME>.vault.azure.net
dig +short <KV_NAME>.vault.azure.net
curl -sI --connect-timeout 5 "https://<KV_NAME>.vault.azure.net/secrets?api-version=7.4" | head -n 5
```

### PowerShell (Test Secret Fetch Using Current Identity)
```powershell
Get-AzKeyVaultSecret -VaultName "<KV_NAME>" -Name "<SECRET_NAME>" |
  Select-Object Name, Enabled, Expires, Updated
```

---

## 6. Logs and Telemetry to Inspect

- **Key Vault Diagnostic Logs (`AzureDiagnostics` where `Category == "AuditEvent"`)** in Log Analytics:
  ```kusto
  AzureDiagnostics
  | where ResourceProvider == "MICROSOFT.KEYVAULT"
  | where TimeGenerated > ago(2h)
  | where ResultType != "Success" or httpStatusCode_d in (401, 403, 404)
  | project TimeGenerated, OperationName, ResultType, httpStatusCode_d, ResultDescription, CallerIPAddress, identity_claim_oid_g, requestUri_s
  | order by TimeGenerated desc
  ```
- **Private DNS Zone Links**: Inspect `privatelink.vaultcore.azure.net` Virtual Network Links to verify the agent VNet, AKS VNet, and hub DNS resolver are linked.

---

## 7. Root Cause Possibilities

1. **RBAC vs Access Policy Confusion**: Vault has `enableRbacAuthorization: true`, so adding an old Access Policy does nothing—or vice versa, someone assigned `Key Vault Secrets User` RBAC on a vault still running in legacy Access Policy mode.
2. **Microsoft-Hosted Agent Calling Private Key Vault**: A pipeline switched from a VNet self-hosted pool to `ubuntu-latest` (Microsoft-hosted), which has a dynamic public IP blocked by `defaultAction: Deny`.
3. **Missing Private DNS Link**: Self-hosted agent or Logic App VNet resolves `<KV_NAME>.vault.azure.net` to a public Azure IP (`20.x.x.x`) instead of the Private Endpoint IP (`10.x.x.x`), hitting `PublicNetworkAccessIsDisabled`.
4. **Secret Version / Expiration**: A rotated secret left an older pinned `SecretUri` with a hardcoded version GUID pointing to a disabled/expired version, or the new secret hasn't been enabled.

---

## 8. Recovery Steps

### Fix A: Grant Scoped Key Vault RBAC Role (Recommended Standard)
```bash
# Assign Key Vault Secrets User at single-secret scope (strictest least privilege)
az role assignment create \
  --assignee-object-id "<IDENTITY_OBJECT_ID>" \
  --assignee-principal-type "ServicePrincipal" \
  --role "Key Vault Secrets User" \
  --scope "/subscriptions/<SUBSCRIPTION_ID>/resourceGroups/<RG_NAME>/providers/Microsoft.KeyVault/vaults/<KV_NAME>/secrets/<SECRET_NAME>"
```
*(Wait 1–3 minutes for Entra RBAC token cache propagation, or re-run the pipeline.)*

### Fix B: Route Pipeline Through Private VNet Self-Hosted Pool
Ensure any stage running `AzureKeyVault@2` or Terraform reading Key Vault secrets targets your VNet-integrated pool:
```yaml
pool:
  name: 'private-prod-pool'   # Resides inside VNet peered to privatelink.vaultcore.azure.net
```

### Fix C: Remove Hardcoded Version GUIDs in Key Vault References
Use versionless secret URIs (`https://<KV_NAME>.vault.azure.net/secrets/<SECRET_NAME>`) in Logic Apps/ADF/App Service so automatic rotation picks up the newest enabled version seamlessly.

---

## 9. Validation Steps

- [ ] `nslookup <KV_NAME>.vault.azure.net` from the self-hosted agent / VNet workload returns a private `10.x.x.x` IP.
- [ ] `AzureKeyVault@2` or runtime service retrieves `<SECRET_NAME>` with `HTTP 200` in Key Vault `AuditEvent` logs.
- [ ] Confirm `publicNetworkAccess` remains `Disabled` (or `defaultAction: Deny`) and RBAC remains scoped strictly to required principals.

---

## 10. Prevention Measures

- **Enforce `enable_rbac_authorization = true` in Terraform**: Standardize all Key Vaults on Azure RBAC (retiring legacy Access Policies) so permissions support secret-level scoping and Entra PIM.
- **Automated Secret Expiry Alerts**: Configure Azure Event Grid -> Logic App / Monitor alerts firing 30 days and 7 days before `SecretNearExpiry` / `CertificateNearExpiry`.
- **Private Link DNS Hub**: Manage `privatelink.vaultcore.azure.net` centrally in the Connectivity Landing Zone subscription with automated VNet linking for all spoke data/CI VNets.

---

## 11. Escalation Criteria

- Escalate to **Cloud Security & Core Networking Lead (`SEV-1`)** if:
  - Soft-deleted Key Vault or purged secret requires recovery (`az keyvault recover` / `az keyvault secret recover`).
  - Hub DNS Private Resolver is returning public IPs across multiple spokes.

---

## 12. Post-Incident Review Template

```markdown
## Post-Incident Review: Key Vault Access Failure
- **Incident ID**: INC-YYYY-XXXX
- **Key Vault / Secret**: `<kv_name> / <secret_name>`
- **Error Type**: [RBAC 403 / Firewall 403 / Private DNS / Expired Secret]
- **Root Cause**: [Wrong agent pool / Missing RBAC / Versioned URI / DNS link missing]
- **Action Items**:
  1. [ ] Migrate secret references to versionless URIs.
  2. [ ] Enable Event Grid `SecretNearExpiry` alerts.
```
