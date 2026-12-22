# PySpark Security, Governance & Compliance Guide (Zero Trust)

Production security baseline for Apache Spark 3.5+/4.0 and Databricks PySpark workloads operating in regulated environments (SOC 2, ISO 27001, GDPR, BCBS 239).

## 1. Zero Static Credentials
- **Never** embed storage account keys, SAS tokens, PATs, or passwords in PySpark notebooks, `.py` files, or Spark confs.
- Use **Unity Catalog External Locations** / **Managed Identities** (Azure) or **IAM Instance Profiles / OIDC** (AWS) for all `abfss://` and `s3a://` reads and writes.
- Enable **Shared Access Mode** (Unity Catalog isolation) on multi-tenant clusters so user code cannot inspect other users' credentials or bypass table ACLs.

## 2. Transport, Shuffle & Event-Log Hardening
| Spark Configuration | Recommended Value | Purpose |
| :--- | :--- | :--- |
| `spark.authenticate` | `true` | Authenticate RPC connections between driver and executors |
| `spark.io.encryption.enabled` | `true` | Encrypt shuffle blocks, cached blocks, and spill files on local disk |
| `spark.network.crypto.enabled` | `true` | Encrypt RPC transport payloads in transit |
| `spark.ssl.enabled` | `true` | Enforce TLS on Spark UI and internal HTTPS endpoints |
| `spark.redact.regex` | `(?i)secret\|password\|token\|key\|credential\|authorization` | Redact sensitive strings from Spark UI and event logs |

## 3. Fine-Grained Access Control & PII Masking
- Apply **Row-Level Security (RLS)** and **Dynamic Column Masks** centrally in Unity Catalog so PySpark, Spark SQL, and BI tools share one policy plane.
- Never log raw customer rows (`df.show()` / `print(row)`) containing emails, IBANs, SSNs, or card numbers in production job stdout.
- Use deterministic hashing (`F.sha2(F.concat_ws('|', salt, col), 256)`) stored with a Key Vault-managed salt for pseudonymous joins.

## 4. GDPR Right-to-Erasure & Immutable Auditability
- Execute targeted `DELETE FROM catalog.schema.table WHERE customer_id = ?` on Delta tables with Deletion Vectors enabled.
- Run `VACUUM table RETAIN 168 HOURS` (or statutory window) after verifying erasure propagation across Bronze, Silver, and Gold.
- Query `system.access.audit` and `system.access.column_lineage` to prove who accessed or modified regulated datasets.

## 5. Banking Precision & Safe Serialization
- Never use binary `FLOAT`/`DOUBLE` for monetary amounts; enforce `DecimalType(18, 2)` in Spark and `Decimal(..., ROUND_HALF_EVEN)` in Python UDFs.
- Avoid `pickle`-based deserialization of untrusted payloads; prefer Apache Arrow IPC, JSON Schema, or Pydantic v2 validation.
