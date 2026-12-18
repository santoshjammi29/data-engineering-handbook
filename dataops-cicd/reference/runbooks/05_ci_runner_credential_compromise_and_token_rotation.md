# 🚨 Production Runbook 05: CI Runner Credential Compromise & Token Rotation (WIF / PAT)

> **Incident Severity**: `SEV-1`  
> **Domain**: DevSecOps, Identity Governance & Supply Chain Security  
> **Target Systems**: Azure DevOps (PATs, Service Connections, Workload Identity Federation), Microsoft Entra ID, GitHub Actions OIDC, AWS IAM, Key Vault  
> **Objective**: Immediately revoke exposed secrets/PATs, audit blast radius across cloud activity logs, scrub build logs/Git history, and migrate to keyless Workload Identity Federation (WIF).

---

## Emergency Decision Tree

```mermaid
flowchart TD
    Alert["SEV-1 Alert: Secret,<br/>PAT, or SP Client Secret<br/>Exposed in Logs, Repo,<br/>or Compromised Agent"] --> TypeCheck{"Compromised Credential<br/>Type?"}

    TypeCheck -->|"Azure DevOps PAT"| RevokePAT["Step 1: Revoke PAT via<br/>Entra / AzDO Admin or<br/>REST API"]
    TypeCheck -->|"Entra ID Client Secret / Cert"| RevokeSP["Step 1: Delete App<br/>Credential and Disable<br/>Service Principal if<br/>Compromised"]
    TypeCheck -->|"Self-Hosted Runner Host"| IsolateAgent["Step 1: Drain and Delete<br/>Compromised Agent Rotate<br/>All Local Cached Tokens"]

    RevokePAT --> AuditLogs["Step 2: Query Entra<br/>SignInLogs,<br/>AzureActivity, and AzDO<br/>Audit Logs"]
    RevokeSP --> AuditLogs
    IsolateAgent --> AuditLogs

    AuditLogs --> ScrubArtifacts["Step 3: Purge Exposed<br/>Build Logs / Git Commits<br/>and Migrate to Keyless<br/>WIF OIDC"]
```

---

## 1. Incident Description

Long-lived static credentials—such as Azure DevOps **Personal Access Tokens (PATs)**, Microsoft Entra ID **App Registration client secrets**, Storage Account keys, or AWS IAM access keys—can leak via unmasked pipeline echo statements, debug logs (`System.Debug=true`), accidental commits, or compromised self-hosted build agents.

Unlike ephemeral **Workload Identity Federation (WIF / OIDC)** tokens (which expire in minutes and are bound to a specific Azure DevOps organization/project/service connection), leaked static PATs or client secrets grant persistent access until explicitly revoked.

---

## 2. Severity Classification

| Severity | Criteria | Response SLA | Notification Channel |
| :--- | :--- | :--- | :--- |
| **`SEV-1` (Critical)** | Production Service Principal secret, Admin PAT, or Key Vault/Storage key exposed in public repo, shared pipeline logs, or suspicious IP activity detected. | 15 minutes | PagerDuty + SecOps / SOC + `#security-incidents` |
| **`SEV-2` (High)** | Non-production secret or scoped read-only PAT committed to private repository with zero external log hits. | 30 minutes | `#secops-triage` + Platform On-Call |
| **`SEV-3` (Medium)** | Expired or already-revoked credential flagged by retrospective Gitleaks / Defender for DevOps scan. | 4 hours | Security backlog ticket |

---

## 3. Symptoms

- Microsoft Defender for DevOps, GitHub Secret Scanning, or Gitleaks pre-commit/CI scan alerts on exposed credential pattern (`azp_...`, `DefaultEndpointsProtocol=https;AccountKey=...`, client secret).
- Unexpected Azure DevOps pipeline triggers, repository clones, or Entra ID `ServicePrincipalSignInLogs` from unfamiliar IP addresses or ASNs.
- Unmasked `$(Variable)` printed in pipeline stdout because a Variable Group or Key Vault variable was not marked **Secret**.

---

## 4. Immediate Containment

1. **Revoke First, Investigate Second**: Immediately revoke the leaked PAT, delete the Entra App credential key (`az ad app credential delete`), or rotate the storage/Key Vault secret **before** starting deep forensics.
2. **Quarantine Compromised Self-Hosted Agent**: If a self-hosted runner was breached, disable it in Azure DevOps Agent Pools and terminate/re-image the underlying VM/container (`_work` directories may cache `.git-credentials` or `.azure` tokens).
3. **Disable Suspected Service Connection**: Temporarily toggle security/disable the affected Azure DevOps Service Connection until clean WIF authentication is verified.
4. **Delete Compromised Pipeline Build Logs**: Purge the exact Azure DevOps build run containing plaintext secrets via REST API after capturing incident metadata.

---

## 5. Diagnostic Commands

### Azure CLI (Invalidate Leaked Entra Credential & Audit Service Principal)
```bash
# 1. List all existing secrets/certificates on the App Registration
az ad app credential list --id "<APP_CLIENT_ID>" -o table

# 2. Immediately delete the compromised secret by Key ID
az ad app credential delete --id "<APP_CLIENT_ID>" --key-id "<LEAKED_KEY_ID>"

# 3. Inspect Federated Identity Credentials (WIF) attached to the App
az ad app federated-credential list --id "<APP_CLIENT_ID>" -o table

# 4. Rotate Storage Account key if an SAS/AccountKey leaked (rotate key1, then key2)
az storage account keys renew \
  --resource-group "<RG_NAME>" \
  --account-name "<STORAGE_ACCOUNT_NAME>" \
  --key primary
```

### PowerShell (Revoke Azure DevOps PAT & Inspect AzDO Audit)
```powershell
# Revoke a compromised Azure DevOps PAT using Entra ID / AzDO Tokens API
$headers = @{ Authorization = "Bearer $(az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv)" }
$uri = "https://vssps.dev.azure.com/<ORG_NAME>/_apis/tokens/pats?authorizationId=<AUTH_ID>&api-version=7.1-preview.1"
Invoke-RestMethod -Uri $uri -Method Delete -Headers $headers
```

### Bash (Scan Repo History & Verify Keyless OIDC Migration)
```bash
# Scan full Git history locally with gitleaks for any remaining leaked tokens
gitleaks detect --source . --verbose --redact

# AWS Cross-Cloud: Deactivate leaked IAM access key immediately
aws iam update-access-key \
  --user-name "ci-dataops-runner" \
  --access-key-id "<LEAKED_ACCESS_KEY_ID>" \
  --status Inactive
```

---

## 6. Logs and Telemetry to Inspect

- **Microsoft Entra ID `SigninLogs` & `ServicePrincipalSignInLogs` (Log Analytics KQL)**:
  ```kusto
  AADServicePrincipalSignInLogs
  | where TimeGenerated > ago(7d)
  | where AppId == "<APP_CLIENT_ID>"
  | project TimeGenerated, IPAddress, Location, ResourceDisplayName, ResultType, ResultDescription
  | order by TimeGenerated desc
  ```
- **Azure Activity Log (`AzureActivity`)**: Filter by `Caller == "<SP_OBJECT_ID>"` over the exposure window to detect unauthorized RBAC assignments, Key Vault reads, or storage writes.
- **Azure DevOps Organization Auditing (`Organization Settings -> Auditing`)**: Inspect `Token.PatCreated`, `Token.PatRevoked`, `Library.VariableGroupModified`, and `Pipelines.PipelineModified` events.

---

## 7. Root Cause Possibilities

1. **Unmarked Secret Variable**: An engineer passed a secret into a script using plain pipeline variables or interpolated it into a command line printed with `set -x`.
2. **Legacy Secret-Based Service Connection**: An Azure Resource Manager service connection was still using a static Service Principal secret instead of **Workload Identity Federation (WIF)**.
3. **Developer Committed `.env` or `terraform.tfvars`**: Credentials pasted during local debugging were committed and pushed without pre-commit secret scanning.
4. **Over-Privileged Full-Scope PAT**: A personal PAT with `Full access` across all organizations was reused inside a shared CI pipeline.

---

## 8. Recovery Steps

### Step 1: Migrate Azure DevOps Service Connection to Keyless WIF (Zero Secrets)
1. In Azure DevOps **Project Settings -> Service connections**, convert the existing ARM service connection using **Convert to Workload identity federation** (or recreate with `Workload Identity federation (automatic)`).
2. Verify the federated credential subject matches strictly:
   ```text
   Issuer:  https://vstoken.dev.azure.com/<ORG_GUID>
   Subject: sc://<ORG_NAME>/<PROJECT_NAME>/<SERVICE_CONNECTION_NAME>
   Audience: api://AzureADTokenExchange
   ```

### Step 2: Enforce Keyless GitHub Actions OIDC (Cross-Platform Track)
```yaml
permissions:
  id-token: write
  contents: read

steps:
  - uses: actions/checkout@v4
  - name: Azure OIDC Login
    uses: azure/login@v2
    with:
      client-id: ${{ vars.AZURE_CLIENT_ID }}
      tenant-id: ${{ vars.AZURE_TENANT_ID }}
      subscription-id: ${{ vars.AZURE_SUBSCRIPTION_ID }}
```

### Step 3: Scrub Git History (If Committed to Repo)
```bash
# Rewrite history only in coordination with repo admins, then force-push protected branches safely
git filter-repo --invert-paths --path config/leaked_secrets.env
```

---

## 9. Validation Steps

- [ ] Confirm deleted secret `keyId` and revoked PAT return `401 Unauthorized` / `AADSTS7000215`.
- [ ] Verify new WIF-backed Azure DevOps pipeline runs `AzureCLI@2` cleanly without any client secret stored in Azure DevOps or Key Vault.
- [ ] Confirm Entra `AADServicePrincipalSignInLogs` shows sign-ins strictly from expected Azure DevOps / GitHub OIDC issuers and authorized agent IPs.
- [ ] Confirm purged build log returns `404` and Gitleaks returns zero findings.

---

## 10. Prevention Measures

- **Ban Static ARM Secrets via Policy**: Enforce Azure DevOps organization policy restricting PAT max lifespan (`<= 30 days`) and prohibiting `Full access` PATs; audit monthly for non-WIF service connections.
- **Key Vault Task Integration**: Retrieve unavoidable third-party API tokens dynamically via `AzureKeyVault@2` (automatically masked by Azure Pipelines) rather than static Variable Groups.
- **Shift-Left Secret Scanning**: Enable **Microsoft Defender for DevOps** + **Push Protection** + local `.pre-commit-config.yaml` (`gitleaks` / `detect-secrets`).
- **Disable `set -x` Around Token Handling**: Never enable shell debug tracing in scripts handling credentials or headers.

---

## 11. Escalation Criteria

- Escalate to **SOC / CISO Incident Response (`SEV-1`)** immediately if:
  - Logs confirm unauthorized external IP authentication using the leaked credential.
  - Unauthorized resources, IAM/RBAC role assignments, or storage downloads occurred during the exposure window.
  - A production Key Vault master key or subscription Owner credential was exposed.

---

## 12. Post-Incident Review Template

```markdown
## Post-Incident Review: CI Credential Compromise & Rotation
- **Incident ID**: INC-YYYY-XXXX
- **Credential Type**: [AzDO PAT / Entra Client Secret / Storage Key / Third-Party Token]
- **Time to Revoke**: `XX minutes` from detection
- **Unauthorized Access Found**: [Yes (details) / No (verified via Entra & Activity Logs)]
- **Action Items**:
  1. [ ] Convert remaining secret-based service connections to WIF OIDC.
  2. [ ] Enable Defender for DevOps / Gitleaks push protection on repo.
  3. [ ] Purge compromised build logs and rotate downstream dependent keys.
```
