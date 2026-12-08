-- =============================================================================
-- Unity Catalog Zero-Trust PII Governance, Masking, RLS, Tagging & GDPR Toolkit
-- =============================================================================
-- Production Guardrails:
--   1. All masking UDFs are NULL-safe and ANSI-safe (no out-of-bounds SPLIT).
--   2. Never hardcode AES encryption keys inside SQL UDF bodies (they are
--      exposed via `DESCRIBE FUNCTION`). Always resolve keys from Databricks
--      Secrets / Azure Key Vault / AWS KMS at runtime via `secret(scope, key)`.
--   3. Catalog Explorer Domains use key-only tags (`SET TAG ON TABLE/VIEW`);
--      Asset Certification uses key=value (`system.certification_status`).
-- =============================================================================

-- ── 1. Dynamic Column Masking UDFs (NULL-Safe & ANSI-Safe) ───────────────────

-- Email masking: preserves first 2 chars + domain; safe on NULL or malformed strings
CREATE OR REPLACE FUNCTION prod_catalog.security.mask_email(email STRING)
RETURNS STRING
RETURN CASE
  WHEN email IS NULL THEN NULL
  WHEN is_account_group_member('customer_support_leads') THEN email
  WHEN INSTR(email, '@') > 1 THEN
    CONCAT(LEFT(email, 2), '****@', SUBSTRING_INDEX(email, '@', -1))
  ELSE '****'
END;

-- Credit Card PAN masking: exposes only last 4 digits; safe on short/NULL strings
CREATE OR REPLACE FUNCTION prod_catalog.security.mask_pan(pan STRING)
RETURNS STRING
RETURN CASE
  WHEN pan IS NULL THEN NULL
  WHEN is_account_group_member('fraud_investigators') THEN pan
  WHEN LENGTH(REGEXP_REPLACE(pan, '[^0-9]', '')) >= 4 THEN
    CONCAT('XXXX-XXXX-XXXX-', RIGHT(REGEXP_REPLACE(pan, '[^0-9]', ''), 4))
  ELSE 'XXXX-XXXX-XXXX-XXXX'
END;

-- ── 2. Privacy Generalization UDFs (IP Truncation, Age Binning, Salary Band) ─

-- IPv4 last-octet truncation (pseudonymous analytics without individual tracking)
CREATE OR REPLACE FUNCTION prod_catalog.security.truncate_ipv4(ip_addr STRING)
RETURNS STRING
RETURN CASE
  WHEN ip_addr IS NULL THEN NULL
  WHEN is_account_group_member('security_ops') THEN ip_addr
  WHEN SIZE(SPLIT(ip_addr, '\\.')) = 4 THEN
    CONCAT(SPLIT(ip_addr, '\\.')[0], '.', SPLIT(ip_addr, '\\.')[1], '.', SPLIT(ip_addr, '\\.')[2], '.0')
  ELSE '0.0.0.0'
END;

-- Age binning (k-anonymity generalization for analytics)
CREATE OR REPLACE FUNCTION prod_catalog.security.bin_age(age INT)
RETURNS STRING
RETURN CASE
  WHEN age IS NULL OR age < 0 THEN 'UNKNOWN'
  WHEN age < 18 THEN '<18'
  WHEN age BETWEEN 18 AND 24 THEN '18-24'
  WHEN age BETWEEN 25 AND 34 THEN '25-34'
  WHEN age BETWEEN 35 AND 49 THEN '35-49'
  WHEN age BETWEEN 50 AND 64 THEN '50-64'
  ELSE '65+'
END;

-- Salary rounding to nearest $10,000 band
CREATE OR REPLACE FUNCTION prod_catalog.security.round_salary_band(salary DECIMAL(18,2))
RETURNS DECIMAL(18,2)
RETURN CASE
  WHEN salary IS NULL THEN NULL
  WHEN is_account_group_member('hr_compensation_admins') THEN salary
  ELSE ROUND(salary / 10000.0, 0) * 10000
END;

-- ── 3. Envelope Encryption Pattern (Key Vault / Databricks Secrets Backed) ───
-- ✅ Good Practice: Retrieve key from Databricks Secret Scope backed by Cloud KMS.
-- ❌ Anti-Pattern: Hardcoding `'MySecureKey12345'` inside a UDF (visible in DESCRIBE FUNCTION).
CREATE OR REPLACE FUNCTION prod_catalog.security.decrypt_pii_kms(cipher_b64 STRING)
RETURNS STRING
RETURN CASE
  WHEN cipher_b64 IS NULL THEN NULL
  WHEN is_account_group_member('pii_key_custodians') THEN
    CAST(
      aes_decrypt(
        unbase64(cipher_b64),
        secret('kv-prod-security', 'pii-aes-256-gcm-key'),
        'GCM'
      ) AS STRING
    )
  ELSE '[REDACTED_ENCRYPTED_PII]'
END;

-- ── 4. Dynamic Row-Level Security (RLS) for Regional Data Isolation ──────────
CREATE OR REPLACE FUNCTION prod_catalog.security.region_rls(region STRING)
RETURNS BOOLEAN
RETURN is_account_group_member('global_executives')
  OR (
    region IS NOT NULL
    AND is_account_group_member(CONCAT('analyst_region_', LOWER(region)))
  );

-- ── 5. Governed Column Classification, UC Domain Tags & Asset Certification ──
-- Column-level PII classification tags (ABAC)
-- ALTER TABLE prod_catalog.silver.customers
--   ALTER COLUMN email SET TAGS ('pii' = 'direct_identifier', 'classification' = 'restricted');
-- ALTER TABLE prod_catalog.silver.customers
--   ALTER COLUMN email SET MASK prod_catalog.security.mask_email;
-- ALTER TABLE prod_catalog.silver.customers
--   SET ROW FILTER prod_catalog.security.region_rls ON (region);

-- Empirical UC Domain Tagging (key-only tag; tag_value = '' in information_schema.table_tags)
-- SET TAG ON TABLE prod_catalog.gold.fact_sales `Finance`;
-- SET TAG ON VIEW  prod_catalog.gold.mv_retail_sales_performance `Finance`;
-- UNSET TAG ON TABLE prod_catalog.gold.fact_sales `Finance`;

-- Asset Certification Tag (key=value tag for Genie & Catalog Explorer trust badges)
-- ALTER TABLE prod_catalog.gold.fact_sales
--   SET TAGS ('system.certification_status' = 'certified');
-- ALTER VIEW  prod_catalog.gold.mv_retail_sales_performance
--   SET TAGS ('system.certification_status' = 'certified');

-- ── 6. GDPR Article 17 Right-to-Erasure Runbook Sequence ─────────────────────
-- Step 1: Delete subject rows (with Deletion Vectors enabled, marks tombstones)
--   DELETE FROM prod_catalog.silver.customers WHERE customer_id = :subject_id;
-- Step 2: Materialize physical deletion by rewriting files with DVs
--   REORG TABLE prod_catalog.silver.customers APPLY (PURGE);
-- Step 3: Remove obsolete Parquet files past the agreed retention window
--   VACUUM prod_catalog.silver.customers RETAIN 168 HOURS;
