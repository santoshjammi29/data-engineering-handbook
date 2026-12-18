# Step 05 (`L3–L4` Senior → Security Architect): DevSecOps, Supply-Chain & Lakehouse Security

> **Mastery Level**: `L3–L4` Senior DataOps / Cloud Security Architect | **Estimated Time**: 120 mins  
> **Prerequisites**: [Step 04: Production Deployments & Incident Triage](04-production-deployments-and-incident-triage.md)  
> **Navigation**: [← Step 04](04-production-deployments-and-incident-triage.md) · [Guide Index](README.md) · [Full Security Handbook](../../security/README.md)

---

## 1. Mental Model: Zero Trust Across Code, Supply Chain & Data

In a cloud lakehouse, **perimeter firewalls alone are not enough**. A single leaked Service Principal token, a poisoned PyPI package, or an unmasked PII column in a BI dashboard can cause a regulatory breach (GDPR, SOC2, HIPAA, PCI-DSS).

**Zero Trust (NIST SP 800-207)** enforces three rules everywhere:
1. **Verify Explicitly**: Authenticate every pipeline, container, and query with short-lived federated identity (OIDC / Managed Identity).
2. **Use Least Privilege**: Scope permissions down to the exact catalog, schema, table, and column—with Just-In-Time (JIT/PIM) elevation for humans.
3. **Assume Breach**: Encrypt with envelope encryption (CMK), isolate via Private Link, and log every read/write to tamper-evident audit tables.

---

## 2. End-to-End DevSecOps Pipeline & Supply-Chain Controls

```mermaid
flowchart TD
    L1["Layer 1: Local Pre-Commit<br/>(Gitleaks + detect-secrets + Ruff)"] --> L2["Layer 2: Server Push Protection<br/>(GHAS / AzDO Pre-Receive Block)"]
    L2 --> L3["Layer 3: PR Security Fan-Out<br/>(SAST: SonarQube/Semgrep +<br/>SCA: Snyk/Trivy + IaC: Checkov)"]
    L3 --> L4["Layer 4: Supply-Chain Attestation<br/>(CycloneDX SBOM + Cosign Keyless Sign)"]
    L4 --> L5["Layer 5: Runtime Zero-Trust<br/>(Private Link + Key Vault RBAC +<br/>Unity Catalog RLS & Masking)"]
```

### The 5 Mandatory DevSecOps Gates

| Gate | Open-Source Tools | Enterprise Tools | What It Blocks Before `PROD` |
| :--- | :--- | :--- | :--- |
| **Secret Scanning** | `Gitleaks`, `TruffleHog` (`--only-verified`) | GHAS / AzDO Push Protection | API keys, PATs, connection strings, private keys entering Git |
| **SAST (Code Security)** | `Semgrep`, `Bandit` | SonarQube, Checkmarx One, Fortify | SQL injection, SSRF (`169.254.169.254`), insecure `pickle`/YAML loads |
| **SCA (Dependencies)** | `Trivy fs`, `pip-audit` | Snyk Open Source, JFrog Xray | Vulnerable transitive packages in `requirements.txt` / wheels |
| **IaC & Container Policy** | `Checkov`, `Trivy image`, `OPA/Conftest` | Snyk IaC/Container | Public S3/ADLS buckets, `root` containers, missing TLS 1.2 |
| **Provenance & Signing** | `Syft` (SBOM), `Cosign` (Sigstore) | SLSA Level 3 Attestations | Tampered container images or unverified build artifacts |

> **Critical Invariant**: Security gates must **never fake a green pass**. If a scanner is disabled in a local dry-run, emit an explicit `Skipped` status rather than `Success`. See [Module 11: Enterprise DevSecOps Quality Gates](../../modules/11_enterprise_devsecops_and_security_gates/README.md).

---

## 3. Secrets Management & Envelope Encryption

### Why Static Secrets Fail
Static passwords and PATs expire unexpectedly (causing `SEV-1` outages) or leak into logs, shell history, and Git commits.

### Production Standards
1. **Keyless Workload Identity (Primary)**: GitHub Actions OIDC, Azure DevOps Entra WIF, AKS Workload Identity, and ADF Managed Identities eliminate static credentials completely.
2. **Centralized Secret Vaults (When Third-Party API Keys Exist)**: Store external SaaS/partner keys in **Azure Key Vault (RBAC mode, Purge Protection ON)** or **AWS Secrets Manager**, fetched at runtime and rotated using **dual-secret overlapping rollover** (zero downtime).
3. **Envelope Encryption (DEK + KEK)**:
   - A locally generated **Data Encryption Key (DEK)** encrypts large data payloads via **AES-256-GCM**.
   - The DEK itself is wrapped by a **Customer-Managed Key (KEK / CMK)** stored inside a FIPS 140-2 Level 3 HSM (Key Vault / AWS KMS).
   - Revoking the KEK achieves instant cryptographic erasure without rewriting petabytes of Parquet files.

> **Repo Deep Dive**: See [Security Module 04: Secrets Management & Encryption](../../security/modules/04_secrets_management_and_encryption/README.md) and [Security Runbook 06: Zero-Downtime Secret Rotation](../../security/runbooks/06_zero_downtime_certificate_and_secret_rotation.md).

---

## 4. Lakehouse Data Security: Unity Catalog Masking, RLS & Auditing

In Databricks Unity Catalog (and equivalent governance layers), enforce fine-grained security **at the data layer**, not inside individual dashboards:

### 4.1 Dynamic Column Masking (PII Protection)
```sql
CREATE OR REPLACE FUNCTION prod_catalog.security.mask_ssn(ssn STRING)
RETURN CASE
  WHEN is_account_group_member('pii_compliance_officers') THEN ssn
  ELSE concat('***-**-', right(ssn, 4))
END;

ALTER TABLE prod_catalog.gold.dim_customer
ALTER COLUMN ssn SET MASK prod_catalog.security.mask_ssn;
```

### 4.2 Dynamic Row-Level Security (Multi-Region / Multi-Tenant Isolation)
```sql
CREATE OR REPLACE FUNCTION prod_catalog.security.filter_region(region_code STRING)
RETURN
  is_account_group_member('global_exec_analysts')
  OR (region_code = 'EU' AND is_account_group_member('eu_data_analysts'))
  OR (region_code = 'US' AND is_account_group_member('us_data_analysts'));

ALTER TABLE prod_catalog.gold.fct_transactions
SET ROW FILTER prod_catalog.security.filter_region ON (region_code);
```

### 4.3 Secure Python Coding in Data Pipelines (Bad vs. Good)

#### ❌ Bad Practice (SQL Injection + SSRF Risk)
```python
# NEVER interpolate untrusted input into SQL strings
cursor.execute(f"SELECT * FROM accounts WHERE account_id = '{user_input}'")
```

#### ✅ Good Practice (Parameterized Query + Strict Input Validation)
```python
# Always bind parameters via driver placeholders
cursor.execute(
    "SELECT account_id, status FROM accounts WHERE account_id = %s",
    (validated_account_id,),
)
```

> **Repo Deep Dive**: See [Security Module 06: Python Secure Coding](../../security/modules/06_python_secure_coding_and_cryptography/README.md) and [Security Module 09: Databricks Unity Catalog Security](../../security/modules/09_databricks_unity_catalog_security/README.md).

---

## 5. Emergency Security Playbook: If a Secret Leaks to Git (< 15-Minute SLA)

> [!WARNING]
> **Deleting a secret in a follow-up Git commit does NOT fix a leak.** Anyone with read access can still extract the secret from `.git/objects` history.

Execute these 4 steps immediately:
1. **`[MUTATING]` Revoke & Rotate First (< 5 min)**: Immediately invalidate the leaked Service Principal secret, PAT, SAS token, or API key at the identity/cloud provider. Treat any pushed secret as permanently compromised.
2. **`[READ-ONLY]` Blast-Radius Audit (< 15 min)**: Query `AzureActivity`, CloudTrail, or `system.access.audit` for every action executed by that identity over the past 72 hours.
3. **`[MUTATING]` Purge Git History (Defense-in-Depth)**: Rewrite history with `git filter-repo` (or BFG), force-push protected branches with admin sign-off, and request remote cache garbage collection.
4. **Prevent Recurrence**: Add a custom rule to `.gitleaks.toml`, verify `.pre-commit-config.yaml` is enforced, and migrate the workflow to **keyless OIDC**.

> **Repo Deep Dive**: Execute full step-by-step containment using [Security Runbook 01: Compromised Credential & Secret Revocation](../../security/runbooks/01_compromised_credential_and_secret_revocation_triage.md) and [Runbook 05: CI Runner Credential Compromise](../../reference/runbooks/05_ci_runner_credential_compromise_and_token_rotation.md).

---

## 6. Step-by-Step Security Verification Commands (`[READ-ONLY]`)

```bash
# 1. Scan repository history for leaked secrets (redacted output)
gitleaks detect --source . --redact --verbose

# 2. Scan Python dependencies & filesystem for HIGH/CRITICAL CVEs
trivy fs --severity HIGH,CRITICAL --exit-code 1 .

# 3. Generate CycloneDX Software Bill of Materials (SBOM) for release audit
syft dir:. -o cyclonedx-json=sbom.cdx.json

# 4. Verify container signature with Cosign before PROD deploy
cosign verify \
  --certificate-identity-regexp "https://github.com/<ORG>/<REPO>/.*" \
  --certificate-oidc-issuer "https://token.actions.githubusercontent.com" \
  ghcr.io/<ORG>/dataops-worker@sha256:<DIGEST>
```

---

## 7. Next Steps Across the Handbook

- **Full 10-Module Security Track**: [`security/README.md`](../../security/README.md)
- **6 Security Incident Runbooks**: [`security/runbooks/`](../../security/README.md)
- **20 DevSecOps & Production Support Interview Scenarios**: [`interview/05_devsecops_and_production_support_scenarios.md`](../../interview/05_devsecops_and_production_support_scenarios.md)
- **Return to Guide Index**: [`README.md`](README.md)
