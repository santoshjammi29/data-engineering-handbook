# Security, IAM, Secrets, Networking & CI/CD Runbooks (`RB-31` – `RB-40`)

> Security-critical triage procedures for expired OIDC/secrets, IAM/UC permission failures, broken rotations, CI/CD security gates, canary rollbacks, leaked secrets, and CVEs.

---

## RB-31: Expired Credentials, Certificates and OIDC Tokens

- **Severity:** SEV-1 | **Domain:** IAM / Zero Trust
- **Symptoms:** Sudden wave of `401 Unauthorized`, `AADSTS7000215` (invalid client secret), or OIDC token exchange failures across services or CI.
- **Detection Signals:** Spike in HTTP `401` across API/jobs; Key Vault near-expiry alert missed; Entra ID sign-in failure logs.
- **Impact:** Pipelines, APIs, or deployments halted until valid identity tokens are restored.
- **Likely Causes:** Legacy Service Principal secret expired; OIDC federated credential subject claim changed (e.g., branch rename); container clock skew breaking JWT `nbf`/`exp`.
- **Safe Diagnostic Commands:**
  ```bash
  az ad app credential list --id <app-id> --query '[].{end:endDateTime,hint:hint}'
date -u  # verify container/host NTP clock sync
  ```
- **Mitigation:** Issue emergency short-lived replacement credential in Key Vault or fix OIDC federated subject claim via Terraform PR.
- **Recovery:** Migrate any remaining static secret to **OIDC Workload Identity Federation / Managed Identity** so expiry incidents cannot recur.
- **Validation:** Confirm token acquisition succeeds and `401` rate drops to `0%`.
- **Escalation Criteria:** Escalate to IAM / Cloud Security Team. **Privileged/Destructive:** Creating or updating Entra ID federated credentials requires privileged IAM approval.
- **Prevention:** Eliminate static secrets via WIF/Managed Identity; alert at 30/14/7 days for any mandatory third-party certs.

---

## RB-32: Misconfigured IAM, RBAC and Unity Catalog Permissions

- **Severity:** SEV-2 | **Domain:** IAM / Governance
- **Symptoms:** `403 Forbidden`, `AuthorizationPermissionMismatch` on ADLS Gen2, or `INSUFFICIENT_PERMISSIONS` on Databricks Unity Catalog tables.
- **Detection Signals:** Elevated `403` responses immediately after a Terraform/UC grant change or new job deployment.
- **Impact:** Blocked pipeline writes, broken analyst sandbox queries, or failed API endpoints.
- **Likely Causes:** Missing `Storage Blob Data Contributor` on Managed Identity; job running under wrong Service Principal; missing `USE CATALOG` / `USE SCHEMA` / `SELECT` grant in Unity Catalog.
- **Safe Diagnostic Commands:**
  ```bash
  databricks grants get table <catalog.schema.table>
az role assignment list --assignee <principal-id> -o table
  ```
- **Mitigation:** Do NOT grant broad `Owner`/`ALL PRIVILEGES` as a quick fix. Identify the exact missing least-privilege permission.
- **Recovery:** Apply minimal required RBAC/UC grant via Infrastructure-as-Code PR and re-run failed workload.
- **Validation:** Verify workload succeeds with least-privilege scope and unauthorized roles still receive `403`.
- **Escalation Criteria:** Escalate to Data Governance / Security Architect for cross-domain or PII table grants.
- **Prevention:** Manage all RBAC and Unity Catalog grants declaratively in Terraform and test permission boundaries in staging.

---

## RB-33: Secret Rotation Failure and Broken Reload

- **Severity:** SEV-1 | **Domain:** Secrets Management
- **Symptoms:** Application fails authentication (`401`/`FATAL: password authentication failed`) immediately after scheduled Key Vault secret rotation.
- **Detection Signals:** Auth error spike aligned to Key Vault rotation timestamp; app still presenting old secret version.
- **Impact:** Service outage for DB or third-party integration until new credential is loaded.
- **Likely Causes:** Single-slot secret overwritten in place before app reloaded; app cached secret at startup without refresh hook.
- **Safe Diagnostic Commands:**
  ```bash
  az keyvault secret list-versions --vault-name <kv> --name <secret> --query '[].{id:id,enabled:attributes.enabled,created:attributes.created}'
  ```
- **Mitigation:** Temporarily re-enable previous secret version (if not compromised) to restore service immediately.
- **Recovery:** Trigger rolling restart or credential-cache refresh so all pods pick up new version, then disable old version.
- **Validation:** Verify 100% of pods authenticate with new secret version and zero auth errors remain.
- **Escalation Criteria:** Escalate to Security Operations if rotation was triggered by a suspected compromise (do NOT re-enable compromised secret).
- **Prevention:** Implement dual-slot secret rotation (Slot A/B overlap) and Key Vault CSI driver / automatic secret reload.

---

## RB-34: CI/CD Build, Test and Security Scan Failure

- **Severity:** SEV-3 | **Domain:** DevSecOps
- **Symptoms:** Pull request or main branch CI pipeline fails on `ruff`, `mypy`, `pytest`, `bandit`, `pip-audit`, `trivy`, or `validate_track.py`.
- **Detection Signals:** Red GitHub Actions / Azure Pipelines status check; SARIF security finding uploaded to GitHub Security tab.
- **Impact:** Deployment blocked until issue is resolved (working as intended to protect production).
- **Likely Causes:** Lint/type regression, flaky/broken unit test, newly disclosed CVE in transitive dependency, or broken Markdown/Mermaid syntax.
- **Safe Diagnostic Commands:**
  ```bash
  uv run ruff check --select E,F,W,B,UP --ignore E501 .
uv run mypy
uv run pytest -q
uv run python scripts/validate_track.py
  ```
- **Mitigation:** Never disable or bypass CI security gates on `main`. Reproduce locally using exact locked `uv` environment.
- **Recovery:** Fix root cause (code bug, upgrade patched wheel in `uv.lock`, or fix broken link/syntax) and re-run full CI suite.
- **Validation:** All CI quality, test, and security gates report green without `--no-verify` overrides.
- **Escalation Criteria:** Escalate to AppSec for time-boxed CVE risk acceptance ONLY when no upstream patch exists and compensating controls are verified.
- **Prevention:** Run pre-commit hooks locally (`ruff`, `gitleaks`) and enable Dependabot/Renovate for weekly dependency hygiene.

---

## RB-35: Failed Deployment and Canary Rollback

- **Severity:** SEV-1 | **Domain:** Release Engineering
- **Symptoms:** Canary replica (5% traffic) exhibits elevated 5xx errors, p99 latency > 2x baseline, or failed readiness probes right after rollout.
- **Detection Signals:** Argo Rollouts / Azure Container Apps canary health check fails; error-budget fast-burn alert fires.
- **Impact:** Partial degradation limited to canary slice if caught early; full outage if promoted blindly.
- **Likely Causes:** Buggy release code, missing environment variable, incompatible config, or bad dependency upgrade.
- **Safe Diagnostic Commands:**
  ```bash
  kubectl rollout status deployment/banking-api -n banking-prod
kubectl rollout history deployment/banking-api -n banking-prod
  ```
- **Mitigation:** Trigger immediate rollback (`kubectl rollout undo` or shift traffic weight back to 100% stable revision).
- **Recovery:** Verify stable revision health, inspect canary logs/traces to isolate bug, add regression test, and redeploy via standard CI.
- **Validation:** Confirm 5xx rate returns `< 0.1%`, p99 latency normalizes, and all pods pass `/health/ready`.
- **Escalation Criteria:** Escalate to Incident Commander if rollback requires database state considerations (expand-and-contract guarantees safe code rollback).
- **Prevention:** Use progressive canary delivery with automated metric-based rollback and backward-compatible migrations (`RB-13`).

---

## RB-36: Leaked Secret or Credential Committed to Git

- **Severity:** SEV-1 | **Domain:** SecOps / Secrets
- **Symptoms:** Gitleaks, GitHub Secret Scanning, or code reviewer detects a private key, API token, SAS token, or password in a commit or PR.
- **Detection Signals:** GitHub Secret Scanning alert; `validate_track.py --security-only` failure.
- **Impact:** Immediate risk of unauthorized cloud or database access if secret is active (especially in public repos).
- **Likely Causes:** Accidental `git add .env` or hardcoded test credential committed without pre-commit scanning.
- **Safe Diagnostic Commands:**
  ```bash
  uv run python scripts/validate_track.py --security-only
gitleaks detect --source . --no-banner
  ```
- **Mitigation:** Assume the secret is compromised immediately. **Revoke and rotate the credential FIRST** before touching git history.
- **Recovery:** Audit cloud/DB access logs for unauthorized usage during exposure window; purge secret from git history (`git filter-repo`) if needed and force-push with Security approval.
- **Validation:** Confirm old credential returns `401`, new credential works via Key Vault, and `gitleaks` reports 0 findings.
- **Escalation Criteria:** Immediate P1 escalation to CISO / SecOps. **Privileged/Destructive:** Rewriting shared git history requires Repo Admin + SecOps coordination.
- **Prevention:** Enable GitHub Push Protection, local Gitleaks pre-commit hooks, `.gitignore` for `.env`, and keyless OIDC.

---

## RB-37: Critical CVE in Python Dependency or Base Image

- **Severity:** SEV-2 | **Domain:** Supply Chain Security
- **Symptoms:** `pip-audit`, Trivy, or Threat Intel reports a `CRITICAL` (CVSS >= 9.0) or actively exploited CVE in a production package or container OS library.
- **Detection Signals:** SBOM vulnerability match across deployed services; Trivy nightly image scan alert.
- **Impact:** Potential Remote Code Execution (RCE), auth bypass, or container escape.
- **Likely Causes:** Newly disclosed zero-day in OpenSSL, FastAPI/Starlette, Cryptography, or base Debian/Alpine image.
- **Safe Diagnostic Commands:**
  ```bash
  uv run pip-audit
trivy image --severity HIGH,CRITICAL <image-uri>
  ```
- **Mitigation:** Apply WAF virtual patch or network isolation immediately if exploit is network-reachable and no patch is yet released.
- **Recovery:** Upgrade patched package (`uv lock --upgrade-package <pkg>`) or rebuild from patched base image, re-sign with Cosign, and roll out via expedited CI.
- **Validation:** Confirm updated CycloneDX SBOM and Trivy scan report `0` critical findings in deployed digest.
- **Escalation Criteria:** Escalate to CISO / Vulnerability Management within SLA (24h for Critical, 7d for High).
- **Prevention:** Maintain minimal distroless/slim images, automated CycloneDX SBOM indexing, and weekly dependency updates.

---

## RB-38: TLS Certificate Expiry and mTLS Handshake Failure

- **Severity:** SEV-1 | **Domain:** Network Security
- **Symptoms:** Clients fail with `SSL: CERTIFICATE_VERIFY_FAILED`, `certificate has expired`, or `tlsv1 alert unknown ca`.
- **Detection Signals:** Synthetic TLS probe expiry alert; spike in TLS handshake failures at ingress or payment gateway.
- **Impact:** Total connectivity outage for affected API or partner integration.
- **Likely Causes:** Broken cert-manager / Key Vault auto-renewal; partner rotated root/intermediate CA without updating trust store.
- **Safe Diagnostic Commands:**
  ```bash
  openssl s_client -connect <host>:443 -servername <host> </dev/null 2>/dev/null | openssl x509 -noout -dates -issuer -subject
  ```
- **Mitigation:** Renew and bind valid certificate in Azure Front Door / Key Vault / K8s TLS Secret immediately.
- **Recovery:** Fix automated ACME/Key Vault renewal pipeline and update mTLS CA bundle via versioned config.
- **Validation:** Verify `openssl s_client` shows valid future `notAfter` date and synthetic probes return HTTP 200.
- **Escalation Criteria:** Escalate to Network Security / PKI Team for internal CA or banking partner mTLS exchanges.
- **Prevention:** Automate TLS renewal via cert-manager/Key Vault and alert at 30, 14, and 7 days before expiry.

---

## RB-39: API DDoS, Rate-Limit Breach and Noisy Neighbor

- **Severity:** SEV-2 | **Domain:** API Resilience
- **Symptoms:** Sudden 20x request surge from a single tenant or external IP block; legitimate users experience `429` or `503` errors.
- **Detection Signals:** WAF request-rate anomaly; Redis per-tenant token bucket rejecting thousands of requests/sec.
- **Impact:** Degraded service for other tenants if bulkheads and rate limits are bypassed.
- **Likely Causes:** External DDoS attack, credential stuffing, or an internal partner's infinite retry loop without backoff.
- **Safe Diagnostic Commands:**
  ```bash
  # Identify top caller IPs / tenant_ids in ingress logs
kubectl logs -l app=banking-api --tail=500 | grep 'status=429'
  ```
- **Mitigation:** Tighten WAF geo/IP block or temporarily throttle/suspend offending tenant API key while preserving healthy tenants.
- **Recovery:** Coordinate with offending internal/partner team to fix retry backoff; review and tune per-tenant burst quotas.
- **Validation:** Confirm healthy tenant p99 latency and availability return to SLO.
- **Escalation Criteria:** Escalate to SecOps / SOC if traffic exhibits malicious attack signatures.
- **Prevention:** Enforce layered WAF + Redis per-tenant token buckets and document mandatory exponential-backoff client guidelines.

---

## RB-40: Broken OpenAPI Contract or Schema Registry Incompatibility

- **Severity:** SEV-2 | **Domain:** API / Event Contracts
- **Symptoms:** Frontend or downstream consumers fail with `422 Unprocessable Entity` or JSON deserialization errors right after an API deploy.
- **Detection Signals:** Spike in client `422` / `400` responses; consumer DLQ growth (`RB-09`).
- **Impact:** Broken UI workflows or halted downstream event processing.
- **Likely Causes:** Unversioned breaking change (field renamed, enum removed, optional field made required) shipped to `/v1/`.
- **Safe Diagnostic Commands:**
  ```bash
  # Diff live OpenAPI schema against previous git tag
git diff HEAD~1 -- flagship-platform/contracts/
  ```
- **Mitigation:** Roll back API deployment immediately (`RB-35`) to restore contract compatibility.
- **Recovery:** Ship breaking changes strictly under `/v2/` or add backward-compatible alias/default fields with a formal deprecation notice.
- **Validation:** Run consumer contract tests (`pytest -k contract`) against both N and N-1 client payloads.
- **Escalation Criteria:** Escalate to API Governance Lead if external banking partners were impacted.
- **Prevention:** Gate every PR with automated OpenAPI breaking-change diffing (`oasdiff`) and Schema Registry compatibility checks.

---
