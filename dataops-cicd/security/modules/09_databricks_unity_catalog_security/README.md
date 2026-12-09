# 🧱 Module 09: Databricks & Lakehouse Security Mastery

[Previous module](../08_adf_and_azure_pipeline_security/README.md) · [Handbook](../../README.md) · [Roadmap](../../docs/ROADMAP.md) · [Next module](../10_incident_triage_auditing_and_compliance/README.md)

## 1. Unity Catalog 3-Tier Namespace & Governance Architecture

Legacy Databricks deployments relied on root DBFS mounts (`/mnt/...`), AWS IAM instance profiles, or Azure storage keys mounted directly into the cluster filesystem. This architecture suffered from severe vulnerabilities: any cluster user with shell access could read all storage keys directly from root disk.

**Databricks Unity Catalog (UC)** enforces centralized, identity-governed access across all workspaces:

```mermaid
flowchart TD
    subgraph UC3Tier["Unity Catalog 3-Tier<br/>Namespace Structure"]
        Catalog["1. Catalog (e.g.<br/>prod_lakehouse)"] --> Schema["2. Schema / Database<br/>(e.g.<br/>finance)"]
        Schema --> Table["3. Table (Delta Lake<br/>Table)"]
        Schema --> View["3. View (Dynamic Masking<br/>View)"]
        Schema --> Volume["3. Volume (Unstructured<br/>/ Parquet<br/>Files)"]
    end

    subgraph SecurityTier["Decoupled Storage &<br/>Credential Tier"]
        ExtLoc["External Location<br/>(s3://... or<br/>abfss://...)"]
        StorageCred["Storage Credential<br/>(Managed<br/>Identity / IAM Role)"]
        ExtLoc --> StorageCred
    end

    Table -.->|Governed by| ExtLoc
```

### The Security Advantages of Unity Catalog:
1. **Centralized Metastore**: One metastore spans multiple Databricks workspaces across regions and cloud subscriptions.
2. **Zero Direct Cloud Storage Credentials**: Compute clusters never hold raw AWS IAM keys or Azure Storage Account Keys. The Unity Catalog control plane acts as the gatekeeper, negotiating short-lived Downscoped Tokens directly with the cloud storage provider on the worker's behalf.
3. **Auditing & Lineage**: Automatically captures column-level and table-level lineage for all SQL and Python DataFrame operations.

---

## 2. Cluster Access Modes & Workload Isolation

To enforce Unity Catalog permissions, compute clusters must be provisioned with the appropriate access mode:

| Cluster Access Mode | Unity Catalog Enforced? | Multiple Concurrent Users? | Languages Supported | Best Use Case |
| :--- | :---: | :---: | :---: | :--- |
| **Shared (Standard)** | ✅ Yes | ✅ Yes (Multi-tenant) | SQL, Python | Collaborative BI, interactive ad-hoc analytics, shared developer clusters. Enforces user isolation. |
| **Single User** | ✅ Yes | ❌ No (Dedicated) | SQL, Python, Scala, R | Machine Learning training, custom native binaries, GPU workloads requiring single-user isolation. |
| **No Isolation Shared (Deprecated)** | ❌ No | ✅ Yes | SQL, Python, Scala, R | Legacy non-UC clusters. Prohibited in enterprise production due to credential leakage risks. |

---

## 3. Personal Access Token (PAT) Lockdown & Service Principal OAuth

Personal Access Tokens (PATs) assigned to individual employees present severe security risks:
- Often generated with unlimited or multi-year lifespans.
- Cannot be rotated automatically without breaking production pipelines.
- Persist in developer configuration files (`~/.databrickscfg`) and local git repositories.

### Enterprise PAT Governance Checklist:
1. **Disable PAT Generation for Regular Users**: Restrict token creation privileges strictly to Workspace Administrators via Workspace Settings.
2. **Enforce Maximum Lifetime**: Restrict token validity to a maximum of **30 days** (`maxTokenLifetimeDays = 30`).
3. **Migrate Production Pipelines to Service Principal OAuth**:
   - Create a dedicated Service Principal in Microsoft Entra ID or AWS IAM Identity Center.
   - Authorize the Service Principal inside Databricks Account Console.
   - Use OAuth 2.0 Machine-to-Machine (M2M) authentication with short-lived tokens in Databricks Asset Bundles (DABs) and CI/CD pipelines.

---

## 4. End-to-End PII Data Protection Toolkit (Unity Catalog & PySpark)

Protecting Personally Identifiable Information (PII) across a Medallion Lakehouse requires defense-in-depth across governance metadata, query-time access control, storage-level cryptography, and physical erasure:

| Technique | Reversible? | Primary Use Case | Implementation Layer |
| :--- | :---: | :--- | :--- |
| **UC Column Tagging (`SET TAGS`)** | N/A | Automated PII discovery & ABAC policy binding | Unity Catalog DDL / `system.information_schema.column_tags` |
| **Dynamic Column Masking & Row Filters** | Yes (role-gated) | In-place redaction without duplicating Parquet files | Unity Catalog SQL UDFs (`IS_ACCOUNT_GROUP_MEMBER()`) |
| **AES-GCM Encryption (`aes_encrypt`)** | Yes (key-gated) | Regulated storage encryption for direct identifiers | PySpark SQL + Databricks Secrets / Cloud KMS |
| **UUID Tokenization Vault** | Yes (vault-gated) | Decoupling operational joins from raw PII | Restricted `security.pii_token_vault` Delta table |
| **Salted SHA-256 Hashing** | No | Irreversible cross-table analytical joins | PySpark `F.sha2(F.concat(col, secret_salt), 256)` |
| **Anonymization (Generalization / Binning / IP Truncation)** | No | ML feature stores & external analytics datasets | PySpark `regexp_replace`, `floor`, `round`, `when` |
| **GDPR Erasure (`DELETE` + `REORG` + `VACUUM`)** | No | Right-to-be-forgotten physical file purge | Delta Lake Deletion Vectors + `REORG APPLY (PURGE)` |

### 4.1 Unity Catalog Classification Tags, Column Masks & Row Filters

```sql
-- 1. Classify direct PII columns for automated ABAC audits
ALTER TABLE prod_lakehouse.silver.customers
ALTER COLUMN email SET TAGS ('pii' = 'true', 'pii_type' = 'direct', 'classification' = 'email');

-- 2. Dynamic column mask evaluated at query runtime
CREATE OR REPLACE FUNCTION prod_lakehouse.security.mask_email(email STRING)
RETURNS STRING
RETURN CASE
  WHEN IS_ACCOUNT_GROUP_MEMBER('pii_authorized_analysts') THEN email
  ELSE CONCAT(LEFT(email, 2), '***@', SPLIT(email, '@')[1])
END;

ALTER TABLE prod_lakehouse.silver.customers
ALTER COLUMN email SET MASK prod_lakehouse.security.mask_email;

-- 3. Dynamic row filter enforcing regional data residency
CREATE OR REPLACE FUNCTION prod_lakehouse.security.region_filter(country_code STRING)
RETURNS BOOLEAN
RETURN IS_ACCOUNT_GROUP_MEMBER('global_compliance') OR country_code = 'UK';

ALTER TABLE prod_lakehouse.silver.customers
SET ROW FILTER prod_lakehouse.security.region_filter ON (country_code);
```

### 4.2 PySpark AES Encryption, Tokenization & Anonymization

```python
from pyspark.sql import functions as F

# Never hardcode cryptographic keys — inject from Databricks Secrets backed by Key Vault / KMS
aes_key = dbutils.secrets.get(scope="security-kms", key="pii-aes256-key")
hmac_salt = dbutils.secrets.get(scope="security-kms", key="pii-hash-salt")

df_protected = (
    df_customers
    # Reversible column-level AES encryption encoded as Base64
    .withColumn("email_enc", F.base64(F.aes_encrypt(F.col("email"), F.lit(aes_key))))
    # Irreversible salted SHA-256 pseudonym for deterministic joins
    .withColumn("customer_pseudo_id", F.sha2(F.concat(F.col("national_id"), F.lit(hmac_salt)), 256))
    # Anonymization: IPv4 last-octet truncation, decade age banding, and salary rounding
    .withColumn("ip_subnet", F.regexp_replace(F.col("client_ip"), r"\.\d+$", ".0"))
    .withColumn(
        "age_band",
        F.concat(
            (F.floor(F.col("age") / 10) * 10).cast("string"),
            F.lit("-"),
            (F.floor(F.col("age") / 10) * 10 + 9).cast("string"),
        ),
    )
    .withColumn("salary_band", F.round(F.col("annual_salary"), -3))
    .drop("email", "national_id", "client_ip", "age", "annual_salary")
)
```

### 4.3 GDPR Right-to-Erasure with Delta Deletion Vectors

```sql
-- 1. Logical delete (creates a Deletion Vector bitmap without rewriting Parquet immediately)
DELETE FROM prod_lakehouse.silver.customers WHERE customer_id = 'CUST-99412';

-- 2. Materialize physical file rewrites to strip soft-deleted rows from Parquet
REORG TABLE prod_lakehouse.silver.customers APPLY (PURGE);

-- 3. Reclaim obsolete Parquet files once retention compliance window elapses
VACUUM prod_lakehouse.silver.customers RETAIN 168 HOURS;
```
