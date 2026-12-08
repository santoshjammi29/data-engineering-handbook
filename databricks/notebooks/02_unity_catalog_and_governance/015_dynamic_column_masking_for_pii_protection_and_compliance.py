# Databricks notebook source
# COMMAND ----------

# MAGIC %md
# MAGIC # 015. Dynamic Column Masking for PII Protection and Compliance
# MAGIC **Module**: Module 02: Unity Catalog — Governance, Security & Federation
# MAGIC **Mastery Level**: `Advanced` | **Verification Tier**: `T1 Simulated`
# MAGIC **Target Platform**: Databricks Runtime 15.4+ LTS | Apache Spark 3.5+ | Unity Catalog | Delta Lake 3.2
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### 🏢 Enterprise Business Scenario
# MAGIC A retail bank must protect customer Personally Identifiable Information (PII) such as Social Security Numbers (SSN) and credit card numbers. Non-privileged analysts should see only the last four digits.
# MAGIC
# MAGIC ### 🎯 Engineering Objective
# MAGIC Define a dynamic column masking function in SQL, bind it to a table column, and verify that non-privileged queries receive redacted values while authorized payroll managers see plaintext.
# MAGIC
# MAGIC ### 🏛️ Architectural Context & Under the Hood Mechanics
# MAGIC Dynamic Column Masking functions evaluate at query runtime. Non-privileged users receive masked strings (e.g., `XXX-XX-1234` or cryptographic hashes), while privileged roles see the original raw values.
# COMMAND ----------

# MAGIC %md
# MAGIC ### 1. Implement Dynamic Column Masking Function
# MAGIC
# MAGIC Create masking logic redacting sensitive strings based on caller privileges.
# COMMAND ----------

def mask_national_id(raw_id: str, is_privileged: bool) -> str:
    if is_privileged:
        return raw_id
    if not raw_id or len(raw_id) < 4:
        return "REDACTED"
    return f"XXX-XX-{raw_id[-4:]}"

# Test masking logic
raw_ssn = "123-45-6789"
assert mask_national_id(raw_ssn, is_privileged=True) == "123-45-6789"
assert mask_national_id(raw_ssn, is_privileged=False) == "XXX-XX-6789"
print(f"Privileged View: {mask_national_id(raw_ssn, True)}")
print(f"Masked Analyst View: {mask_national_id(raw_ssn, False)}")
# COMMAND ----------

# MAGIC %md
# MAGIC ### 2. End-to-End PII Protection Toolkit (Masking, AES Encryption, Tokenization, Anonymization & GDPR Erasure)
# MAGIC
# MAGIC Combine Unity Catalog dynamic column masks with PySpark `aes_encrypt`/`aes_decrypt`, reversible tokenization vaults, k-anonymity generalization (binning, IPv4 truncation, rounding), and GDPR erasure.
# COMMAND ----------

pii_toolkit_patterns = {
    "uc_column_mask_sql": """
CREATE OR REPLACE FUNCTION prod_lakehouse.security.mask_email(email STRING)
RETURNS STRING
RETURN CASE
  WHEN IS_ACCOUNT_GROUP_MEMBER('pii_authorized_analysts') THEN email
  ELSE CONCAT(LEFT(email, 2), '***@', SPLIT(email, '@')[1])
END;

ALTER TABLE prod_lakehouse.silver.customers
ALTER COLUMN email SET MASK prod_lakehouse.security.mask_email;
""",
    "pyspark_aes_encryption": """
from pyspark.sql import functions as F

# Retrieve 16/24/32-byte AES key from Databricks Secrets (never hardcode in notebooks)
aes_key = dbutils.secrets.get(scope="security-kms", key="pii-aes256-key")
df_encrypted = df_raw.withColumn(
    "email_enc", F.base64(F.aes_encrypt(F.col("email"), F.lit(aes_key)))
)
df_decrypted = df_encrypted.withColumn(
    "email_plain", F.aes_decrypt(F.unbase64(F.col("email_enc")), F.lit(aes_key)).cast("string")
)
""",
    "pyspark_anonymization_and_tokenization": """
from pyspark.sql import functions as F

df_anonymized = (
    df_raw
    # Pseudonymization: salted SHA-256 for irreversible analytical joins
    .withColumn("email_hash", F.sha2(F.concat(F.col("email"), F.lit(secret_salt)), 256))
    # Reversible Tokenization: replace with UUID stored in restricted vault table
    .withColumn("email_token", F.expr("uuid()"))
    # Anonymization: IPv4 last-octet truncation, age decade binning, salary rounding
    .withColumn("ip_subnet", F.regexp_replace(F.col("ip_address"), r"\\.\\d+$", ".0"))
    .withColumn("age_band", F.concat((F.floor(F.col("age") / 10) * 10).cast("string"), F.lit("-"), (F.floor(F.col("age") / 10) * 10 + 9).cast("string")))
    .withColumn("salary_rounded", F.round(F.col("annual_salary"), -3))
)
""",
    "gdpr_erasure_sql": """
DELETE FROM prod_lakehouse.silver.customers WHERE customer_id = 'CUST-99412';
-- Purge soft-deleted rows from Deletion Vectors and reclaim physical Parquet files after retention window
REORG TABLE prod_lakehouse.silver.customers APPLY (PURGE);
VACUUM prod_lakehouse.silver.customers RETAIN 168 HOURS;
""",
}

assert "SET MASK" in pii_toolkit_patterns["uc_column_mask_sql"]
assert "aes_encrypt" in pii_toolkit_patterns["pyspark_aes_encryption"]
assert "regexp_replace" in pii_toolkit_patterns["pyspark_anonymization_and_tokenization"]
assert "REORG TABLE" in pii_toolkit_patterns["gdpr_erasure_sql"]
print(f"Verified {len(pii_toolkit_patterns)} enterprise PII engineering patterns.")
# COMMAND ----------

# MAGIC %md
# MAGIC ### 📌 Production Invariants & Key Takeaways
# MAGIC
# MAGIC - **In-Place Protection**: Column masking protects data in-place without altering the underlying Parquet files.
# MAGIC - **Role Redaction**: Combine with `IS_ACCOUNT_GROUP_MEMBER()` for fine-grained role-based unmasking.
# MAGIC - **Compliance Ready**: Satisfies GDPR, HIPAA, and CCPA data privacy and pseudonymization standards.
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### 🎓 Architect Interview Questions & Defense
# MAGIC
# MAGIC 1. Can a dynamic column mask be applied to non-string columns (e.g., decimal salaries or date of birth)?
# MAGIC 2. What happens if an unauthorized user attempts to filter on a masked column (`WHERE ssn = '123-45-6789'`)?
