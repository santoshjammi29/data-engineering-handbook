# 🔑 Module 04: Secrets Management & Encryption Architecture

[Previous module](../03_cloud_networking_and_perimeter_defense/README.md) · [Handbook](../../README.md) · [Roadmap](../../docs/ROADMAP.md) · [Next module](../05_devsecops_cicd_and_supply_chain/README.md)

## 1. Secrets Management Hierarchy & Lifecycle

Hardcoded database connection strings, plain-text API tokens, and static passwords in pipeline scripts are catastrophic vulnerabilities. A production secrets management architecture adheres to a strict 5-stage lifecycle:

```mermaid
flowchart TD
    Gen["1. Generation (High-Entropy,<br/>Cryptographically Secure)"] --> Store["2. Storage (HSM-Backed KMS: Azure<br/>Key Vault / AWS Secrets Manager)"]
    Store --> Access["3. Access (RBAC, JIT Resolution,<br/>In-Memory Ephemeral Injection)"]
    Access --> Rotate["4. Automated Rotation (Dual-Secret<br/>Protocol, Event-Driven)"]
    Rotate --> Revoke["5. Revocation (Instant<br/>Invalidation, Zero-Downtime<br/>Rollover)"]
```

---

## 2. Envelope Encryption Architecture (DEK + KEK)

Encrypting large multi-terabyte lakehouse files directly with asymmetric KMS keys introduces prohibitive network latency and cost. Enterprise data platforms utilize **Envelope Encryption**:

```mermaid
flowchart TD
    subgraph LocalCompute["Client / Lakehouse<br/>Compute Node"]
        Plaintext["Plaintext Data (Delta<br/>Parquet / CSV)"]
        GenDEK["1. Request DEK from KMS"]
        AES["3. Fast Local<br/>AES-256-GCM<br/>Encryption"]
        Ciphertext["Encrypted Ciphertext<br/>Data"]
        EncDEK["Encrypted DEK (Stored<br/>alongside<br/>data)"]
    end

    subgraph CloudKMS["Cloud Hardware Security<br/>Module (HSM / KMS)"]
        KEK["Key Encryption Key (KEK<br/>/ Root Key) Never leaves<br/>the HSM boundary"]
    end

    GenDEK -->|GenerateDataKey Call| KEK
    KEK -->|"Return Plaintext DEK +<br/>Encrypted DEK"| LocalCompute
    Plaintext --> AES
    AES --> Ciphertext
    EncDEK -.->|"Appended to Parquet<br/>Header"| Ciphertext
```

### Encryption Key Classification:
1. **Data Encryption Key (DEK)**: A symmetric key (AES-256) generated locally for a specific file or batch of rows. Encrypts and decrypts data at high throughput.
2. **Key Encryption Key (KEK)**: An asymmetric or symmetric root master key stored inside a FIPS 140-2 Level 3 Hardware Security Module (HSM). The KEK is used exclusively to encrypt and decrypt the DEK. The KEK never leaves the HSM.

---

## 3. Dual-Secret Zero-Downtime Rotation Protocol

Rotating database credentials or API secrets without downtime requires supporting two valid secrets concurrently during the rollover window:

```mermaid
%%{init: {'sequence': {'actorMargin': 20, 'width': 120}}}%%
sequenceDiagram
    autonumber
    participant App as App / ETL<br/>Pipeline
    participant Vault as Secret Vault
    participant DB as Target<br/>Database<br/>/ API
    participant Rotator as Automated<br/>Rotation<br/>Worker

    Note over Vault,DB: Normal State: Secret-v1 is<br/>active<br/>in App and DB
    Rotator->>DB: 1. Generate & Add Secret-v2<br/>as<br/>valid credential in DB
    Rotator->>Vault: 2. Store Secret-v2 as<br/>pending/secondary version
    Rotator->>Vault: 3. Promote Secret-v2 to<br/>active,<br/>mark Secret-v1 deprecated
    App->>Vault: 4. Periodic secret refresh<br/>fetches<br/>Secret-v2
    App->>DB: 5. App connects successfully<br/>using<br/>Secret-v2
    Rotator->>DB: 6. After 24-hour<br/>verification<br/>window, purge Secret-v1 from<br/>DB
```

---

## 4. Databricks Secret Scopes: AKV-Backed vs. Databricks-Managed

- **Azure Key Vault-Backed Secret Scope**:
  - The secret scope acts as a real-time pointer to an Azure Key Vault instance.
  - Secrets are never stored or cached inside Databricks control plane storage.
  - Access is governed by Azure Key Vault access policies and Entra ID RBAC.
  - In code: `dbutils.secrets.get(scope = "akv-prod-scope", key = "postgres-connection-string")`
- **Security Rule**: Never print or serialize secret values to driver logs, console output, or table metadata. Databricks automatically redacts values retrieved via `dbutils.secrets.get` in notebook cell outputs with `[REDACTED]`.
