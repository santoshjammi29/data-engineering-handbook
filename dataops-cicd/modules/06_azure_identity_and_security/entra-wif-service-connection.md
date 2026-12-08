# Entra ID Workload Identity Federation (WIF) — 12 Production Examples

> **Target Architecture**: Passwordless Azure DevOps `AzureRM` Service Connections backed by per-environment **User-Assigned Managed Identities (UAMI)** and **Federated Identity Credentials (FIC)** across `DEV`, `TEST`, `SIT`, `UAT`, and `PROD`.  
> **Placeholder Convention**: All tenant IDs, subscription IDs, and org GUIDs below are placeholders (`00000000-...` or `<PLACEHOLDER>`). Never commit real IDs or secrets.
>
> **Microsoft Entra WIF Issuer Migration Notice (2026–2027)**:  
> Microsoft deprecated the legacy Azure DevOps OIDC issuer (`https://vstoken.dev.azure.com/<ADO_ORG_GUID>` with subject `sc://<org>/<project>/<sc>`) on **July 1, 2026**, with retirement scheduled for **July 1, 2027**. New Azure public-cloud WIF service connections default to the **Microsoft Entra issuer** (`https://login.microsoftonline.com/<TENANT_ID>/v2.0` with Entra-managed subject `<entra-prefix>/sc/<org-id>/<service-connection-id>`). Existing connections should use the in-place **Convert / Update** action in Azure DevOps Project Settings (or REST API) so pipeline authorizations and checks stay intact.

---

## 1. Identity Choice Matrix

| Identity | Purpose | Credential Handling | Recommended For |
|---|---|---|---|
| **App Registration** | Application identity definition in Entra ID | Federation, X.509 certificate, or legacy secret | Legacy third-party integrations or Power BI/Graph multi-tenant apps |
| **Service Principal** | Tenant-local principal receiving RBAC | Prefer WIF or certificate; never default to client secret | Target of `az role assignment create` & SQL `FROM EXTERNAL PROVIDER` |
| **System-Assigned Managed Identity** | Tied 1:1 to a single Azure resource | Azure-managed (zero secrets) | ADF, Logic Apps, Functions, AKS accessing Key Vault/Storage |
| **User-Assigned Managed Identity (UAMI)** | Reusable Azure identity resource | Azure-managed + WIF FIC | Azure DevOps Service Connections (`DEV`/`TEST`/`SIT`/`UAT`/`PROD`) |
| **Workload Identity Federation (WIF)** | OIDC JWT exchange (`iss`, `sub`, `aud`) | Short-lived federated tokens | All Azure Pipelines & GitHub Actions CI/CD deployments |

---

## 2. Examples 1–7: Environment-Specific UAMI, FIC & Azure DevOps WIF Setup

### Example 1–3: UAMI Creation, Least-Privilege RBAC & Federated Credential Setup
```bash
#!/usr/bin/env bash
set -euo pipefail

# Example parameter inputs (override per environment: dev, test, sit, uat, prod)
ENV="${1:-dev}"                         # dev | test | sit | uat | prod
LOCATION="uksouth"
SUBSCRIPTION_ID="<SUBSCRIPTION_ID_${ENV^^}>"
RG_IDENTITY="rg-ebdp-identity-${ENV}-${LOCATION}"
RG_TARGET="rg-ebdp-${ENV}-${LOCATION}"
UAMI_NAME="id-ebdp-ado-${ENV}"
ADO_ORG_GUID="<ADO_ORG_GUID>"           # Retrieved from Azure DevOps WIF Service Connection dialog
ADO_ORG_NAME="finbank-dataops-org"
ADO_PROJECT_NAME="EnterpriseBankingDataPlatform"
ADO_SC_NAME="sc-ebdp-wif-${ENV}"

az account set --subscription "${SUBSCRIPTION_ID}"

# 1. Create Identity Resource Group & User-Assigned Managed Identity
az group create --name "${RG_IDENTITY}" --location "${LOCATION}"
UAMI_JSON=$(az identity create --name "${UAMI_NAME}" --resource-group "${RG_IDENTITY}" --location "${LOCATION}" -o json)
UAMI_CLIENT_ID=$(echo "${UAMI_JSON}" | jq -r '.clientId')
UAMI_PRINCIPAL_ID=$(echo "${UAMI_JSON}" | jq -r '.principalId')

# 2. Scope RBAC strictly to target Resource Group (never Subscription Owner)
az role assignment create \
  --assignee-object-id "${UAMI_PRINCIPAL_ID}" \
  --assignee-principal-type "ServicePrincipal" \
  --role "Contributor" \
  --scope "/subscriptions/${SUBSCRIPTION_ID}/resourceGroups/${RG_TARGET}"

# 3. Create Federated Identity Credential linking Azure DevOps Service Connection -> UAMI
az identity federated-credential create \
  --name "fic-ado-${ADO_SC_NAME}" \
  --identity-name "${UAMI_NAME}" \
  --resource-group "${RG_IDENTITY}" \
  --issuer "https://vstoken.dev.azure.com/${ADO_ORG_GUID}" \
  --subject "sc://${ADO_ORG_NAME}/${ADO_PROJECT_NAME}/${ADO_SC_NAME}" \
  --audiences "api://AzureADTokenExchange"

echo "Provisioned ${UAMI_NAME} (ClientId=${UAMI_CLIENT_ID}) for Service Connection ${ADO_SC_NAME}"
```

### Examples 4–7: Per-Environment Identity Isolation Matrix (`DEV`, `TEST`, `SIT`, `UAT`, `PROD`)

| Example | Environment | UAMI Name | ADO Service Connection | FIC Subject Claim | Target Scope |
|---|---|---|---|---|---|
| **Example 4** | `DEV` | `id-ebdp-ado-dev` | `sc-ebdp-wif-dev` | `sc://finbank-dataops-org/EnterpriseBankingDataPlatform/sc-ebdp-wif-dev` | `rg-ebdp-dev-uksouth` |
| **Example 5** | `TEST` | `id-ebdp-ado-test` | `sc-ebdp-wif-test` | `sc://finbank-dataops-org/EnterpriseBankingDataPlatform/sc-ebdp-wif-test` | `rg-ebdp-test-uksouth` |
| **Example 6** | `SIT / UAT` | `id-ebdp-ado-sit` / `id-ebdp-ado-uat` | `sc-ebdp-wif-sit` / `sc-ebdp-wif-uat` | `sc://finbank-dataops-org/EnterpriseBankingDataPlatform/sc-ebdp-wif-{sit\|uat}` | `rg-ebdp-{sit\|uat}-uksouth` |
| **Example 7** | `PROD` | `id-ebdp-ado-prod` | `sc-ebdp-wif-prod` | `sc://finbank-dataops-org/EnterpriseBankingDataPlatform/sc-ebdp-wif-prod` | `rg-ebdp-prod-uksouth` (Restricted to `main` + approvals) |

---

## 3. Examples 8–12: Workload & Platform Authentication Patterns

### Example 8: Azure Key Vault RBAC Access (Zero Vault Access Policies)
```bash
# Grant UAMI read-only secret access on the target environment Key Vault
az role assignment create \
  --assignee-object-id "${UAMI_PRINCIPAL_ID}" \
  --assignee-principal-type "ServicePrincipal" \
  --role "Key Vault Secrets User" \
  --scope "/subscriptions/${SUBSCRIPTION_ID}/resourceGroups/${RG_TARGET}/providers/Microsoft.KeyVault/vaults/kv-ebdp-${ENV}-01"
```

### Example 9: Azure SQL Entra ID Token Authentication (`SqlPackage` / Contained User)
```sql
-- Execute once as Entra Admin Group (grp-ebdp-sql-admins-prod) inside EnterpriseBankingDwh:
CREATE USER [id-ebdp-ado-prod] FROM EXTERNAL PROVIDER;
ALTER ROLE db_ddladmin ADD MEMBER [id-ebdp-ado-prod];
ALTER ROLE db_datawriter ADD MEMBER [id-ebdp-ado-prod];
ALTER ROLE db_datareader ADD MEMBER [id-ebdp-ado-prod];
```
In Azure Pipelines (`AzureCLI@2`), obtain a short-lived SQL access token:
```bash
SQL_TOKEN=$(az account get-access-token --resource https://database.windows.net/ --query accessToken -o tsv)
sqlpackage /Action:Publish /SourceFile:EnterpriseBankingDwh.dacpac \
  /TargetServerName:"sql-ebdp-${ENV}-01.database.windows.net" \
  /TargetDatabaseName:"EnterpriseBankingDwh" \
  /AccessToken:"$SQL_TOKEN"
```

### Example 10: Terraform Authentication Using WIF (`AzureCLI@2` + `use_oidc = true`)
```yaml
- task: AzureCLI@2
  displayName: 'Terraform Init & Plan via WIF'
  inputs:
    azureSubscription: 'sc-ebdp-wif-$(environmentName)'
    scriptType: 'bash'
    scriptLocation: 'inlineScript'
    addSpnToEnvironment: true
    inlineScript: |
      export ARM_USE_OIDC=true
      export ARM_CLIENT_ID="$servicePrincipalId"
      export ARM_TENANT_ID="$tenantId"
      export ARM_OIDC_TOKEN="$idToken"
      export ARM_SUBSCRIPTION_ID="$(az account show --query id -o tsv)"
      terraform init -backend-config="key=ebdp-$(environmentName).tfstate"
      terraform plan -var-file="environments/$(environmentName).tfvars"
```

### Example 11: Azure CLI Authentication Inside a Pipeline
```yaml
- task: AzureCLI@2
  displayName: 'Passwordless Azure CLI Check'
  inputs:
    azureSubscription: 'sc-ebdp-wif-$(environmentName)'
    scriptType: 'bash'
    scriptLocation: 'inlineScript'
    inlineScript: |
      az account show --query "{subscriptionId:id, tenantId:tenantId, user:user}" -o json
```
*(No `az login --service-principal -p <secret>` is ever executed—`AzureCLI@2` handles the OIDC JWT exchange automatically.)*

### Example 12: Power BI & Microsoft Fabric Authentication Model
1. Create an **Entra Security Group** (`grp-ebdp-fabric-pbi-spns`) and add `id-ebdp-ado-<env>` (or dedicated App Registration Service Principal) to it.
2. In **Power BI / Fabric Admin Portal → Tenant settings → Developer settings**, enable *"Service principals can use Fabric APIs"* and *"Service principals can access read-only admin APIs"* scoped **only** to `grp-ebdp-fabric-pbi-spns`.
3. Grant the Service Principal **Admin** on the Deployment Pipeline and **Admin/Member** on `pbi-ebdp-<env>-banking` workspaces.
4. Acquire a short-lived Power BI API token inside `AzureCLI@2`:
   ```bash
   PBI_TOKEN=$(az account get-access-token --resource https://analysis.windows.net/powerbi/api --query accessToken -o tsv)
   ```
   *(For Microsoft Fabric REST APIs such as `updateFromGit` or deployment pipelines, use `--resource https://api.fabric.microsoft.com`.)*
