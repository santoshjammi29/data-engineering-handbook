# Module 06 (Module F): Azure Identity, Service Principals, WIF & Zero-Trust Security

> **Mastery Level**: `L3` Senior Engineer | **Domain**: Microsoft Entra ID, App Registrations vs Service Principals vs Managed Identities, Workload Identity Federation (WIF), Key Vault RBAC, Private Endpoints, SQL/Power BI Auth & Pre-Commit Secret Scanning  
> **Primary Track**: Azure DevOps + Microsoft Entra ID + Azure Key Vault | **Secondary Track**: GitHub Actions OIDC & Pre-Commit Static Analysis

![Azure Zero-Trust Identity & Workload Identity Federation Pipeline](../../assets/azure-devops-diagrams/azure_zero_trust_identity_pipeline.webp)

![Lakehouse Fine-Grained Access Control, Dynamic Masking & Entra/ABAC Enforcement](../../../assets/whiteboards/lakehouse_access_masking_lifecycle_architecture.webp)
> *Architectural Blueprint: [Lakehouse Fine-Grained Access Control, Dynamic Masking & Entra/ABAC Enforcement](../../docs/whiteboard_diagrams/README.md#lakehouse-access-masking-lifecycle).*

---

## 1. Identity Concepts & Differentiation

Understanding the exact relationship between **Microsoft Entra ID** objects prevents misconfigured RBAC and `AADSTS` authentication outages:

| Identity | Purpose | Credential Handling |
|---|---|---|
| **App Registration** | Global application identity blueprint in an Entra ID tenant (`clientId` / `appId`). Defines API permissions (e.g., Microsoft Graph), redirect URIs, and token claims. | Depends on credential model: supports **Federated Identity Credentials (preferred)**, X.509 certificates, or legacy client secrets (avoid as default). |
| **Service Principal** | Tenant-local security instance of an App Registration (or Managed Identity) to which **Azure RBAC**, **Key Vault RBAC**, and **Azure SQL database roles** are assigned (`principalId` / `objectId`). | Prefer **Workload Identity Federation (WIF)** or **Certificate auth**; never use permanent client secrets as the default. |
| **Managed Identity (System-Assigned)** | Identity automatically created and tied 1:1 to an Azure resource lifecycle (e.g., ADF `adf-ebdp-prod-01`, Logic App `logic-ebdp-prod-alerts-01`). Deleted when the resource is deleted. | **Azure-managed** (automatic internal rotation, zero secrets). |
| **User-Assigned Managed Identity (UAMI)** | Standalone Azure ARM resource (`Microsoft.ManagedIdentity/userAssignedIdentities`) reusable across multiple resources and Azure DevOps WIF service connections. | **Azure-managed** + **Federated Identity Credentials (FIC)** (cannot hold passwords or client secrets!). |
| **Workload Identity Federation (WIF)** | Passwordless OIDC token exchange protocol allowing external runners (Azure Pipelines / GitHub Actions) to exchange a short-lived signed JWT for an Entra ID OAuth 2.0 access token. | **Short-lived federated tokens** (typically ~10 min OIDC assertion -> ~1 hr Entra access token; zero stored secrets). |

### Authentication vs. Authorization
- **Authentication (`AuthN`)**: *"Who are you?"* — Proved when Azure DevOps presents a signed OIDC JWT and Entra ID validates **`iss` (Issuer)**, **`sub` (Subject)**, and **`aud` (Audience)** to issue an Entra access token.
- **Authorization (`AuthZ`)**: *"What are you allowed to touch?"* — Enforced independently by **Azure RBAC** (Management Group / Subscription / Resource Group), **Key Vault RBAC** (`Key Vault Secrets User`), **Azure SQL Database Users** (`CREATE USER ... FROM EXTERNAL PROVIDER`), **Microsoft Graph Permissions** (least-privilege app roles), and **Power BI / Fabric Workspace Roles**.

### Azure DevOps OIDC Claim Contract (`iss`, `sub`, `aud`)

```mermaid
%%{init: {'sequence': {'actorMargin': 20, 'width': 120}}}%%
sequenceDiagram
    participant ADO as Azure DevOps<br/>Pipeline<br/>(Service<br/>Connection:<br/>sc-ebdp-wif-prod)
    participant VSTS as Azure DevOps<br/>OIDC Issuer
    participant Entra as Microsoft<br/>Entra<br/>ID<br/>(UAMI:<br/>id-ebdp-ado-prod)
    participant Target as Azure Resource<br/>/<br/>Key Vault /<br/>SQL

    ADO->>VSTS: 1. Request Job OIDC Token
    VSTS-->>ADO: 2. Signed JWT<br/>(iss=https://<br/>vstoken.dev.azure.com/<br/>&lt,ORG_GUID&gt,,<br/>sub=sc://&lt,ORG&gt,/<br/>&lt,PROJECT&gt,/&lt,SC_NAME&gt,,<br/>aud=api://AzureADTokenExchange)
    ADO->>Entra: 3. Exchange JWT at<br/>/oauth2/v2.0/token
    Entra->>Entra: 4. Exact-match iss, sub, aud<br/>against Federated Identity<br/>Credential
    Entra-->>ADO: 5. Short-Lived Entra Access<br/>Token
    ADO->>Target: 6. Authorize via Azure RBAC<br/>/ Key<br/>Vault RBAC / SQL Entra Token
```

> [!WARNING]
> **Never recommend permanent client secrets as the default.** If legacy tooling forces non-federated authentication, prefer **X.509 Certificate Authentication** stored in Key Vault with automated rotation over a plaintext client secret.

---

## 2. Anti-Pattern vs Production Standard

| Dimension | ❌ Anti-Pattern / Bad Practice | ✅ Production Standard / Good Practice | Operational Blast Radius |
|---|---|---|---|
| **Service Connection Auth** | App Registration with 24-month Client Secret stored manually in Azure DevOps | **Workload Identity Federation (WIF)** backed by a **User-Assigned Managed Identity (UAMI)** | Eliminates secret rotation outages and static credential exfiltration |
| **Key Vault Authorization** | Legacy **Vault Access Policies** with broad wildcard permissions (`Get, List, Set, Delete`) | **Azure RBAC** (`Key Vault Secrets User` scoped to specific vault/secret) + Soft Delete & Purge Protection | Enforces least-privilege separation of duties |
| **Network Perimeter** | `publicNetworkAccess: Enabled` on Key Vault / SQL / Storage | **Private Endpoint** + Private DNS + Private VNet Self-Hosted / Managed DevOps Pool agents | Prevents token replay from external IPs |
| **Scope Isolation** | Single `Contributor` Service Principal shared across `DEV`, `TEST`, `SIT`, `UAT`, and `PROD` | Dedicated per-environment UAMI (`id-ebdp-ado-dev` … `id-ebdp-ado-prod`) bound to separate subscriptions/RGs & Environment checks | Prevents a `DEV` pipeline from mutating `PROD` state |

---

## 3. Core Architecture Components in This Module

1. **[`entra-wif-service-connection.md`](./entra-wif-service-connection.md)**: Complete 12-example Azure CLI & PowerShell setup covering WIF service connections, UAMI + FIC provisioning, `DEV`/`TEST`/`SIT`/`UAT`/`PROD` environment identities, Key Vault RBAC, SQL Entra authentication, Terraform WIF, Azure CLI WIF, and Power BI / Fabric service principal governance.
2. **[`azure-pipelines-wif-keyvault.yml`](./azure-pipelines-wif-keyvault.yml)**: Multi-stage Azure DevOps YAML pipeline demonstrating `AzureCLI@2` WIF token exchange and `AzureKeyVault@2` runtime secret injection.
3. **[`keyvault-rbac.bicep`](./keyvault-rbac.bicep)**: Production Bicep template deploying an RBAC-enabled, purge-protected Key Vault with Private Endpoint, Private DNS Zone Group, diagnostics, and UAMI role assignment.
4. **[`.pre-commit-config.yaml`](./.pre-commit-config.yaml)**: Pre-commit local static analysis and secret scanning (`sqlfluff`, `ruff`, `trufflehog` / `gitleaks`).

---

## 4. Key Vault RBAC vs. Vault Access Policy

| Capability | Vault Access Policy (Legacy) | Azure RBAC (Recommended) |
|---|---|---|
| **Granularity** | Vault-level only | Management Group, Subscription, Resource Group, Vault, or Individual Secret |
| **Governance** | Separate policy model outside ARM RBAC | Unified Azure RBAC + PIM (Privileged Identity Management) + Azure Policy |
| **Terraform / Bicep Drift** | `azurerm_key_vault_access_policy` lock contention on parallel deploys | Clean `azurerm_role_assignment` / `Microsoft.Authorization/roleAssignments` |
| **Built-in Roles** | Custom checkboxes (`Get`, `List`, `Set`) | `Key Vault Secrets User`, `Key Vault Secrets Officer`, `Key Vault Administrator` |

---

## 5. Comprehensive Identity & Auth Troubleshooting Matrix (12 Failure Modes)

| # | Symptom / Error Code | Root Cause | Diagnostic Check | Resolution |
|---|---|---|---|---|
| 1 | **`AADSTS700213` / No matching federated identity record found** | Service connection name, org, or project changed, causing JWT `sub` or `iss` mismatch against Entra FIC. | Compare ADO Service Connection FIC details with `az identity federated-credential list`. | Update Entra FIC `subject` (`sc://<org>/<project>/<sc-name>`) and `issuer` (`https://vstoken.dev.azure.com/<org-guid>`). |
| 2 | **`AADSTS700027` / Invalid Audience (`aud`)** | FIC `audiences` does not contain `api://AzureADTokenExchange` (or custom app URI mismatch). | Inspect `audiences` on the FIC (`az identity federated-credential show`). | Set `--audiences "api://AzureADTokenExchange"`. |
| 3 | **Issuer Mismatch (`AADSTS700211` / Invalid `iss`)** | Wrong Azure DevOps Organization GUID in FIC `issuer` URL (common after org rename/migration). | Check Service Connection manual WIF issuer vs FIC `issuer`. | Update FIC `--issuer` to exact `https://vstoken.dev.azure.com/<ADO_ORG_GUID>`. |
| 4 | **Subject Mismatch (`sub`)** | FIC expects `sc://org/project/sc-prod`, but pipeline uses `sc-uat`, or GitHub branch/env claim differs. | Inspect failing job's `serviceConnection` input and ADO Service Connection name. | Align FIC `subject` with the exact service connection or create a dedicated FIC per environment. |
| 5 | **Expired Access Token (`401 Unauthorized` mid-long job)** | Token acquired once at start of a >60-minute Terraform/data job expired mid-execution. | Check job duration and `az account get-access-token` `expiresOn` timestamp. | Refresh token inside long-running scripts or use `AzureCLI@2` / Terraform `use_oidc = true` auto-refresh. |
| 6 | **Missing Federated Identity Credential** | UAMI or App Registration was provisioned in Terraform without creating the `azurerm_federated_identity_credential` child resource. | `az identity federated-credential list --identity-name ...` returns `[]`. | Provision FIC with exact `issuer`, `subject`, and `audiences`. |
| 7 | **Wrong Service Connection Used (`AuthorizationFailed` in target sub)** | Stage accidentally passed `sc-ebdp-wif-dev` while targeting `rg-ebdp-prod-uksouth`. | Inspect pipeline run YAML parameters and `variables/environments/<env>.yml`. | Bind `serviceConnection` strictly from `variables/environments/<env>.yml` and restrict SC pipeline permissions. |
| 8 | **Incorrect Tenant or Subscription (`SubscriptionNotFound` / `InvalidAuthenticationTokenTenant`)** | Service connection points to wrong Entra tenant ID or subscription ID, or `az account set` overrides subscription incorrectly. | Run `az account show` inside `AzureCLI@2`. | Recreate/update AzureRM service connection targeting the correct subscription & tenant. |
| 9 | **Insufficient Azure RBAC (`AuthorizationFailed`)** | UAMI authenticated cleanly (`AuthN` passed) but lacks `Contributor` / `Storage Blob Data Contributor` on target RG/storage (`AuthZ` failed). | `az role assignment list --assignee <principalId> --all -o table`. | Grant least-privilege RBAC at target Resource Group / resource scope (not Subscription Owner). |
| 10 | **Key Vault `403 ForbiddenByRbac` / `Caller is not authorized`** | Key Vault uses `enableRbacAuthorization: true`; UAMI has ARM `Contributor` (control plane) but lacks **`Key Vault Secrets User`** (data plane). | `az role assignment list --scope <kv-resource-id>`. | Assign `Key Vault Secrets User` on the Key Vault (and check Private Endpoint / firewall rules). |
| 11 | **Azure SQL Entra Authentication Failure (`Login failed for user '<token-identified principal>'`)** | UAMI/Service Principal lacks an external database user (`CREATE USER [id-ebdp-ado-prod] FROM EXTERNAL PROVIDER`), or SQL logical server lacks Entra admin. | Connect as Entra Admin and query `sys.database_principals`. | Create contained Entra user in target DB + grant `db_owner` (or least-privilege DDL roles). |
| 12 | **Power BI / Fabric API `401` / `403` Permission Failure** | Service Principal is not in the Entra Security Group allowed in **Power BI Admin Portal → Tenant Settings**, or lacks Workspace `Admin`/`Member` role. | Check Power BI Tenant Settings ("Service principals can use Fabric APIs") + Workspace Access. | Add SP to allowed Entra group, grant Workspace Admin/Member, and request token for `https://analysis.windows.net/powerbi/api`. |

---

## 6. Official Documentation References

- [Microsoft Learn: Workload Identity Federation in Azure Pipelines](https://learn.microsoft.com/azure/devops/pipelines/library/connect-to-azure?view=azure-devops)
- [Microsoft Learn: Configure Federated Identity Credentials on a UAMI](https://learn.microsoft.com/entra/workload-id/workload-identity-federation-create-trust-user-assigned-managed-identity)
- [Microsoft Learn: Azure Key Vault RBAC Guide](https://learn.microsoft.com/azure/key-vault/general/rbac-guide)
- [Microsoft Learn: Microsoft Entra Authentication with Azure SQL](https://learn.microsoft.com/azure/azure-sql/database/authentication-aad-service-principal)
- [Microsoft Learn: Embed & Automate Power BI with Service Principals](https://learn.microsoft.com/power-bi/developer/embedded/embed-service-principal)
