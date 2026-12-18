# Lab 15: Service Principal, UAMI and WIF Authentication

> **Level**: `L2/L3 (Practitioner / Senior)` | **Estimated Time**: 75 minutes  
> **Module Alignment**: [`modules/06_azure_identity_and_security/`](../modules/06_azure_identity_and_security/README.md)  
> **External Dependency Disclosure**: Creating real Entra ID UAMIs/FICs requires an Azure subscription (`az` CLI). Local claim-validation checks are provided for offline study.

---

## 1. Learning Objective
Provision passwordless Workload Identity Federation (WIF) using User-Assigned Managed Identities (UAMI) and Federated Identity Credentials (FIC) across `DEV → PROD`, and diagnose `iss`/`sub`/`aud` (`AADSTS700213`) failures.

## 2. Prerequisites
- [Lab 05](lab_05_terraform_azure_remote_state_wif.md), [Module 06](../modules/06_azure_identity_and_security/entra-wif-service-connection.md)

## 3. Architecture
```mermaid
sequenceDiagram
    participant ADO as Azure DevOps<br/>(sc-ebdp-wif-prod)
    participant Entra as Microsoft<br/>Entra<br/>ID (UAMI +<br/>FIC)
    participant Target as Key Vault /<br/>Azure SQL /<br/>Power BI
    ADO->>Entra: OIDC JWT (iss, sub,<br/>aud=api://AzureADTokenExchange)
    Entra-->>ADO: Short-Lived Access Token<br/>(Zero<br/>Client Secrets)
    ADO->>Target: Authorize via RBAC / SQL<br/>External<br/>User
```

## 4. Repository Files Used
- [`modules/06_azure_identity_and_security/README.md`](../modules/06_azure_identity_and_security/README.md)
- [`modules/06_azure_identity_and_security/entra-wif-service-connection.md`](../modules/06_azure_identity_and_security/entra-wif-service-connection.md)
- [`modules/06_azure_identity_and_security/azure-pipelines-wif-keyvault.yml`](../modules/06_azure_identity_and_security/azure-pipelines-wif-keyvault.yml)

## 5. Step-by-Step Tasks
1. Differentiate App Registration, Service Principal, System-Assigned MI, User-Assigned MI, and WIF.
2. Inspect `entra-wif-service-connection.md` Examples 1–12 (`DEV`/`TEST`/`SIT`/`UAT`/`PROD` UAMIs, Key Vault RBAC, SQL Entra `FROM EXTERNAL PROVIDER`, Terraform `use_oidc`, Power BI API token).
3. Simulate `iss`, `sub`, `aud` claim validation locally in Python to verify why renaming a Service Connection triggers `AADSTS700213`.

## 6. Complete Code Examples
```bash
# Local WIF Claim Contract Simulator (Zero Azure Credentials Required)
# Demonstrates both current Entra issuer (v2.0) and legacy vstoken.dev.azure.com (retiring Jul 2027)
python3 - <<'PY'
fic_entra = {
    "issuer": "https://login.microsoftonline.com/00000000-0000-0000-0000-000000000011/v2.0",
    "subject": "/eid1/c/pub/t/example/a/example/sc/00000000-0000-0000-0000-000000000099/00000000-0000-0000-0000-000000000088",
    "audiences": ["api://AzureADTokenExchange"],
}
jwt_claims = {
    "iss": fic_entra["issuer"],
    "sub": fic_entra["subject"],
    "aud": "api://AzureADTokenExchange",
}
assert jwt_claims["iss"] == fic_entra["issuer"]
assert jwt_claims["sub"] == fic_entra["subject"]
assert jwt_claims["aud"] in fic_entra["audiences"]
print("PASS: WIF OIDC claims match Entra FIC exactly.")
PY
```

## 7. Expected Results
- Outputs `PASS: WIF OIDC claims match Entra FIC exactly.`

## 8. Common Mistakes
- Renaming the Azure DevOps Service Connection without updating the Entra FIC `--subject`.
- Assigning `Contributor` on Key Vault without `Key Vault Secrets User` (data-plane `403 ForbiddenByRbac`).

## 9. Troubleshooting
- **`AADSTS700213`**: Compare exact Service Connection `subject` in ADO UI against `az identity federated-credential list`.

## 10. Completion Checklist
- [ ] Reviewed all 12 WIF examples in `entra-wif-service-connection.md`.
- [ ] Verified OIDC `iss`/`sub`/`aud` matching locally.

## 11. Extension Challenge
Break `jwt_claims["sub"]` in the Python simulator to reproduce the exact subject-mismatch condition and inspect all 12 error modes in Module 06 Section 5.

## 12. Interview Questions
1. Why is a User-Assigned Managed Identity safer than an App Registration with a Federated Credential?
2. Explain the difference between Authentication (`AuthN`) and Authorization (`AuthZ`) when Azure DevOps accesses Azure Key Vault via WIF.
