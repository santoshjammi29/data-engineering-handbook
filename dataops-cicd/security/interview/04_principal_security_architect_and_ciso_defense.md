# 🎓 Interview Guide 04: Principal Security Architect & CISO Defense

## Core Competency Checklist:
- [ ] Enterprise Threat Modeling using STRIDE & attack trees
- [ ] Multi-Cloud Identity Governance & Cross-Tenant Trust Boundaries
- [ ] Compliance Architecture: SOC 2 Type II, ISO 27001, HIPAA, GDPR Articles 32/33
- [ ] Incident Response Governance & 72-Hour Breach Disclosure Protocols
- [ ] Defense-in-Depth Economics & Risk Quantification (FAIR model)

---

### Question 1: How do you apply the STRIDE threat modeling framework to an enterprise lakehouse ingestion pipeline?
**Answer**:
When threat-modeling an end-to-end ingestion pipeline (e.g. Kafka $\rightarrow$ Spark Structured Streaming $\rightarrow$ Delta Lake $\rightarrow$ Power BI):
1. **Spoofing Identity**: An unauthorized client impersonates an IoT gateway to inject forged telemetry. *Mitigation*: Mutual TLS (mTLS) with client certificate verification and SASL/SCRAM-SHA-512 authentication.
2. **Tampering with Data**: An attacker alters in-transit records to falsify financial metrics. *Mitigation*: Enforce TLS 1.3 in transit and cryptographic HMAC checksum verification across microbatches.
3. **Repudiation**: A rogue employee exports confidential user records and denies doing so. *Mitigation*: Append-only, tamper-evident audit streaming to `system.access.audit` and CloudTrail sent to an immutable, write-locked S3 bucket.
4. **Information Disclosure**: Plaintext PII is exposed in lakehouse storage files. *Mitigation*: Envelope encryption with Customer-Managed Keys (CMK), Unity Catalog dynamic data masking, and Private Link network perimeter isolation.
5. **Denial of Service (DoS)**: Malicious actors flood the ingestion API with malformed packets, exhausting cluster worker memory. *Mitigation*: Token bucket rate-limiting at the API Gateway, autoscaling admission controllers, and message payload size limits.
6. **Elevation of Privilege**: A data analyst elevates permissions to `Account Admin` via legacy cluster credential passthrough. *Mitigation*: Unity Catalog Shared Cluster access mode, deprecation of DBFS mounts, and Azure PIM / AWS IAM JIT approval workflows.

---

### Question 2: In the event of a confirmed lakehouse PII exfiltration, walk through the executive incident response protocol for GDPR Article 33 compliance.
**Answer**:
1. **Hour 0–4 (Containment & Forensic Freezing)**:
   - Sever compromised credentials immediately (revoke OAuth tokens, rotate service principal secrets).
   - Snapshot active cluster memory buffers and isolate cloud storage logs (`system.access.audit`, CloudTrail, VPC Flow Logs).
   - Convene the Incident Response Team (Lead Architect, SecOps, Legal Counsel, Chief Information Security Officer).
2. **Hour 4–24 (Forensic Blast Radius Determination)**:
   - Query system access logs to determine the exact timestamp range and identity of exfiltrated data.
   - Categorize whether exfiltrated records contained special categories of personal data (GDPR Article 9: biometric, health, financial).
   - Evaluate whether encryption was active: if records were encrypted under AES-256-GCM and the master KEK was **not** compromised, the risk to data subjects is categorized as low.
3. **Hour 24–72 (Regulatory Notification)**:
   - If unencrypted PII was exfiltrated, GDPR Article 33 mandates notifying the competent Supervisory Authority (e.g. DPC, ICO, CNIL) **within 72 hours** of becoming aware of the breach.
   - The notification must detail: nature of the breach, approximate number of data subjects affected, contact details of the Data Protection Officer (DPO), likely consequences, and remediation measures implemented.

---

### Question 3: How do you design an automated, zero-trust cross-account and cross-tenant data-sharing architecture between partner enterprises?
**Answer**:
- **The Anti-Pattern**: Sharing raw storage account SAS tokens or creating permanent IAM access keys for external partner organizations.
- **The Modern Zero-Trust Solution (Delta Sharing / Snowflake Secure Data Sharing)**:
  1. **Open Governance Protocol**: Utilize open protocols like **Delta Sharing** where data is shared directly from existing Delta tables without copying physical data.
  2. **Decoupled Verification**:
     - The recipient application authenticates using an ephemeral bearer token issued by the recipient's identity provider.
     - The sharing server verifies the recipient's identity and returns pre-signed, downscoped URLs valid for 15 minutes for the exact Parquet files requested.
  3. **No Direct Storage Access**: The recipient never receives credentials to the provider's underlying cloud storage account, and provider data is never exposed over public endpoints.

---

### Question 4: How do you mathematically quantify and justify the ROI of moving from service-managed keys to an HSM-backed Customer-Managed Key (CMK) architecture?
**Answer**:
- Using the **FAIR (Factor Analysis of Information Risk)** framework:
  $$\text{Annual Loss Expectancy (ALE)} = \text{Single Loss Expectancy (SLE)} \times \text{Annual Rate of Occurrence (ARO)}$$
- **Risk Scenario**: A cloud provider subpoena, insider threat, or co-tenant virtualization breakout exposing sensitive intellectual property or regulated banking data.
- **Single Loss Expectancy (SLE)**: Fines (up to 4% of global turnover under GDPR), regulatory penalties (SEC/OCC enforcement), class-action litigation, and customer churn ($>\$20\text{M}$ for an enterprise).
- **Control Benefit**: With HSM-backed Customer-Managed Keys (FIPS 140-2 Level 3), data is encrypted under an asymmetric root key that the cloud provider cannot decrypt without explicit HSM authorization. If a rogue entity accesses physical storage media, the data is mathematically unreadable.
- *Justification*: The annualized cost of dedicated Cloud HSM / KMS infrastructure ($\approx \$50,000/\text{year}$) is an order of magnitude lower than the reduction in probabilistic exposure ($ALE \Delta > \$500,000/\text{year}$).


---

## Interview & Architecture Talking Points (Cloud, Lakehouse & Supply-Chain Security — Q73–Q80)

### TP-SEC-01: How does Split-Horizon Private DNS prevent data exfiltration over public endpoints in a Zero-Trust Lakehouse?
**Talking Point**: Disabling public access on ADLS/SQL/Key Vault isn't enough if compromised workloads can still resolve and exfiltrate to *attacker-controlled* public storage accounts! Pair **Private Endpoints + Private DNS Zones** (`privatelink.*`) with **egress Azure Firewall / FQDN allowlists** and **ADLS/Storage Network Security Perimeters** so private workloads can resolve *only* approved corporate PaaS endpoints and all other outbound traffic is default-denied.

### TP-SEC-02: Why is Keyless OIDC / Workload Identity Federation mathematically safer than rotated static secrets?
**Talking Point**: Even 30-day rotated secrets exist as bearer strings in memory, Key Vaults, or CI variables that can be copied and replayed from anywhere until revoked. **OIDC / WIF** binds a short-lived (minutes) cryptographically signed JWT to an exact `issuer`, `subject` (e.g., `repo:org/app:ref:refs/heads/main`), and `audience`—so a token stolen from a PR or non-prod branch cannot authenticate to `PROD`, and zero long-lived secrets exist to leak.

### TP-SEC-03: How does Envelope Encryption with HSM-backed Customer-Managed Keys (CMK) work in cloud storage and Key Vault?
**Talking Point**: Cloud storage never encrypts terabytes directly with an HSM key (too slow). Instead, each file/block is encrypted with a fast symmetric **Data Encryption Key (DEK)** (AES-256-GCM), and the DEK is wrapped (encrypted) by a **Key Encryption Key (KEK / CMK)** stored inside a FIPS 140-2 Level 3 HSM (Azure Key Vault Managed HSM / AWS KMS). Rotating the CMK re-wraps DEKs without rewriting petabytes, and revoking CMK access renders storage cryptographically unreadable.

### TP-SEC-04: How do you enforce Unity Catalog Row-Level Security (RLS) and Dynamic Column Masking without duplicating tables?
**Talking Point**: Attach SQL UDF-based **`ROW FILTER`** predicates (checking `is_account_group_member('eu_analysts')`) and **`COLUMN MASK`** functions (returning masked/hashed PII for non-privileged groups and plaintext only for `pii_authorized_group`) directly on the canonical Silver/Gold tables in Unity Catalog. Every compute engine (DBSQL, Spark, BI, Genie) evaluates the exact same policy transparently with zero copy sprawl.

### TP-SEC-05: What is the mandatory < 15-minute incident response when a live credential is pushed to Git?
**Talking Point**: Never start by running `git revert` (the secret stays permanently in `.git/objects`). Execute in strict order: (1) **Revoke & rotate immediately (< 15 min)** at the cloud/SaaS provider, (2) **Purge Git history** via `git filter-repo --replace-text` across all branches/tags and coordinate fresh clones, (3) **Forensic audit** (`AzureActivity`, `SigninLogs`, Key Vault `AuditEvent`) for unauthorized access during the exposure window, and (4) **Prevent recurrence** with Push Protection + Gitleaks/TruffleHog CI gates.

### TP-SEC-06: How do SLSA Provenance, CycloneDX SBOM, and Sigstore Cosign defend against software supply-chain attacks (SolarWinds / XZ-style)?
**Talking Point**: **CycloneDX SBOM** provides an exact machine-readable inventory of every direct and transitive dependency so you can answer *"Are we affected by CVE-X?"* in seconds. **SLSA Provenance** cryptographically attests *which* isolated CI builder built the artifact from *which* Git commit. **Sigstore Cosign** signs images using keyless OIDC certificates logged in Rekor—allowing Kubernetes admission controllers (Kyverno/OPA) to reject any unsigned or tampered image before launch.

### TP-SEC-07: How do you secure Python/PySpark data pipelines against dependency confusion, Pickle RCE, and SQL injection?
**Talking Point**: (1) Pin exact package hashes (`requirements.txt` / lockfiles) pulled exclusively from an internal **Artifactory/Nexus** proxy to block dependency confusion; (2) Ban `pickle.loads()` / `yaml.load()` on untrusted data (use `json`, `parquet`, `yaml.safe_load`, `safetensors`); (3) Use parameterized queries or PySpark Column APIs (never f-string SQL interpolation); and (4) Gate every PR with **Bandit/Semgrep + Fortify/Checkmarx + Snyk/Trivy**.

### TP-SEC-08: How do you prove continuous compliance for ISO 27001, SOC 2, and DORA without manual screenshot audits?
**Talking Point**: Shift from manual quarterly evidence gathering to **Compliance-as-Code**: store immutable CI/CD logs, SARIF security scan artifacts, Fortify/Checkmarx Scan IDs, CycloneDX SBOMs, OPA/Conftest policy evaluation outputs, ServiceNow CAB approval records, and Azure Policy compliance states in WORM/immutable audit storage linked by `Build.BuildId` and Git commit SHA—giving auditors end-to-end cryptographic traceability from PR to `PROD`.
