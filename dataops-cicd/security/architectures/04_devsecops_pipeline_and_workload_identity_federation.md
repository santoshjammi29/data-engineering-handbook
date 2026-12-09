# 🏛️ Architecture Deep Dive 04: DevSecOps Pipelines & Workload Identity Federation

![Lakehouse ACID Concurrency & Write Conflict Resolution Matrix](../../../assets/whiteboards/lakehouse_acid_concurrency.webp)
> *Architectural Blueprint: [Lakehouse ACID Concurrency & Write Conflict Resolution Matrix](../docs/whiteboard_diagrams/README.md#lakehouse-acid-concurrency). View full multi-persona breakdown and engine mechanisms in the master index.*

---

## 1. The Threat Model of CI/CD Data Pipelines

Continuous Integration and Continuous Deployment (CI/CD) pipelines represent the most privileged and targeted infrastructure in modern software engineering:
- CI/CD runners have direct write access to production cloud environments to deploy infrastructure, execute database migrations, and publish data transformation jobs.
- Historically, pipelines relied on **long-lived static secrets** (`AWS_ACCESS_KEY_ID`, `ARM_CLIENT_SECRET`) stored in repository secret stores.
- A single compromised developer account, rogue dependency in the build graph, or leaked log output exposes permanent master credentials to attackers.

```mermaid
flowchart TD
    subgraph LegacyAttackVector["Legacy Threat Vector<br/>(Static Secrets)"]
        direction TB
        Repo["Git Repository Secrets"] --> Leak["Leaked in Pull Request<br/>Logs / Rogue PR"]
        Leak --> Attacker["Attacker Obtains<br/>Permanent Cloud<br/>Master Credential"]
        Attacker --> Exfil["Exfiltrates Entire<br/>Lakehouse Dataset"]
    end

    subgraph OIDCModernSecurity["Modern Zero-Static-Secret<br/>Pipeline (OIDC Federation)"]
        direction TB
        Runner["Ephemeral GitHub<br/>Actions Runner"] --> OIDC["GitHub OIDC Token<br/>Service"]
        OIDC --> STS["Cloud STS (Azure Entra<br/>ID / AWS STS)"]
        STS --> Downscoped["15-Minute Ephemeral<br/>Token (Bound to repo,<br/>branch, & job)"]
        Downscoped --> Deploy["Deploy Infrastructure<br/>& Exit (Zero Residual<br/>Secrets)"]
    end
    LegacyAttackVector ~~~ OIDCModernSecurity
```

---

## 2. OIDC Workload Identity Federation Deep Dive

OpenID Connect (OIDC) federation establishes mutual cryptographic trust between an Identity Provider (e.g. GitHub Actions) and a Cloud Security Token Service (STS) without sharing passwords or keys.

### 2.1 The Cryptographic Handshake:
1. When a workflow job starts, the runner contacts the GitHub Actions Token Service to request an OpenID Connect (OIDC) ID token.
2. The GitHub Token Service signs a JSON Web Token (JWT) using its private asymmetric key. The JWT contains strict claims:
   - `iss`: `https://token.actions.githubusercontent.com`
   - `aud`: `api://AzureADTokenExchange` or `https://sts.amazonaws.com`
   - `sub`: `repo:santoshjammi29/data-pipelines:ref:refs/heads/main`
   - `job_workflow_ref`: The exact workflow file and git commit SHA.
3. The runner passes this JWT to Microsoft Entra ID or AWS STS.
4. The cloud provider downloads the public JSON Web Key Set (JWKS) from `https://token.actions.githubusercontent.com/.well-known/jwks` and cryptographically verifies the token signature.
5. The cloud provider evaluates federated credential trust rules:
   - Does `sub` match `repo:santoshjammi29/data-pipelines:ref:refs/heads/main`?
   - Does `aud` match the configured application registration?
6. If claims match, the cloud provider issues a short-lived (15–60 minute) temporary cloud access token.

```mermaid
%%{init: {'sequence': {'actorMargin': 20, 'width': 120}}}%%
sequenceDiagram
    autonumber
    participant Runner as Ephemeral<br/>CI/CD<br/>Runner
    participant GH_OIDC as GitHub OIDC<br/>Token Service
    participant Entra as Microsoft<br/>Entra<br/>ID / AWS STS
    participant Cloud as Cloud Provider<br/>Resource<br/>Manager

    Runner->>GH_OIDC: Request ID Token (claims:<br/>repo,<br/>branch, commit)
    GH_OIDC-->>Runner: Return signed RS256 JWT
    Runner->>Entra: Exchange JWT for Cloud<br/>Access<br/>Token
    Entra->>GH_OIDC: Fetch JWKS & verify<br/>signature
    Entra->>Entra: Verify subject claim matches<br/>federated trust rule
    Entra-->>Runner: Return 15-Minute Ephemeral<br/>Access<br/>Token
    Runner->>Cloud: Execute Terraform / Deploy<br/>Pipeline Job
```

---

## 3. Supply Chain Security: Cosign Keyless Artifact Signing

Building and deploying Docker containers for PySpark jobs or Airflow worker images requires verifying that the deployed image was built by your authorized CI/CD pipeline and has not been tampered with in the container registry.

### Keyless Signing with Sigstore Cosign:
- **No Long-Lived Private Keys**: Traditional signing required managing private GPG keys. Keyless signing uses **ephemeral certificates** issued by the Sigstore Fulcio certificate authority based on the runner's OIDC identity.
- **Transparency Log (Rekor)**: A tamper-evident, append-only cryptographic ledger records all signatures, allowing real-time detection of rogue builds.

```bash
# In CI Workflow: Sign the built container image keylessly
cosign sign --yes \
  ghcr.io/org/pyspark-job:sha-83a9f02 \
  --oidc-issuer https://token.actions.githubusercontent.com

# In Kubernetes Admission Controller / CD Gate: Enforce signature verification
cosign verify \
  --certificate-identity "https://github.com/org/pyspark-job/.github/workflows/deploy.yml@refs/heads/main" \
  --certificate-oidc-issuer "https://token.actions.githubusercontent.com" \
  ghcr.io/org/pyspark-job:sha-83a9f02
```

---

## 4. Policy-as-Code Quality & Security Gates

Before applying Infrastructure-as-Code (IaC) templates (Terraform, Bicep) to cloud environments, automated static analysis tools enforce mandatory compliance rules:

```bash
# Scan Terraform templates for compliance violations
checkov -d ./infrastructure/terraform \
  --framework terraform \
  --check CKV_AZURE_35,CKV_AZURE_41 \
  --hard-fail-on HIGH,CRITICAL
```
### Enforced Baseline Rules:
- `CKV_AZURE_35`: Ensure public network access is disabled for storage accounts.
- `CKV_AZURE_41`: Ensure storage accounts enforce minimum TLS version 1.3.
- `CKV_AZURE_109`: Ensure storage accounts enforce customer-managed keys (CMK).
