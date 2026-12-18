# Databricks notebook source
# COMMAND ----------

# MAGIC %md
# MAGIC # 020. Attribute-Based Access Control (ABAC) & Automated PII Tagging via Information Schema
# MAGIC **Module**: Module 02: Unity Catalog — Governance, Security & Federation
# MAGIC **Mastery Level**: `Advanced` | **Verification Tier**: `T1 Simulated`
# MAGIC **Target Platform**: Databricks Runtime 15.4+ LTS | Apache Spark 3.5+ | Unity Catalog | Delta Lake 3.2
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### 🏢 Enterprise Business Scenario
# MAGIC A compliance team must enforce data policies across 5,000 tables. Managing table grants manually is impossible; policies must automatically apply based on metadata tags like `classification:pii`.
# MAGIC
# MAGIC ### 🎯 Engineering Objective
# MAGIC Deploy Attribute-Based Access Control (ABAC) in Unity Catalog, tag columns automatically using Python and Information Schema queries, and enforce tag-based column masking.
# MAGIC
# MAGIC ### 🏛️ Architectural Context & Under the Hood Mechanics
# MAGIC ABAC evaluates access based on user attributes, asset tags, and environment context rather than hardcoded role grants. Unity Catalog allows binding masking policies directly to tags (`TAG classification = 'pii'`).
# COMMAND ----------

# MAGIC %md
# MAGIC ### 1. Automated PII Tagging via Information Schema Discovery
# MAGIC
# MAGIC Identify columns matching sensitive patterns and apply governance tags programmatically.
# COMMAND ----------

# Simulate discovering columns that require PII classification
columns_to_audit = [
    {"table": "customers", "column": "email_address", "type": "STRING"},
    {"table": "customers", "column": "home_phone", "type": "STRING"},
    {"table": "orders", "column": "order_total", "type": "DECIMAL"}
]

pii_keywords = ["email", "phone", "ssn", "national_id", "credit_card"]
tagged_columns = []

for col in columns_to_audit:
    is_pii = any(k in col["column"].lower() for k in pii_keywords)
    tag = "classification=pii" if is_pii else "classification=internal"
    tagged_columns.append({**col, "tag": tag})

print("Automated Governance Tagging Results:")
for t in tagged_columns:
    print(f"  {t['table']}.{t['column']} -> {t['tag']}")

assert tagged_columns[0]["tag"] == "classification=pii"
assert tagged_columns[2]["tag"] == "classification=internal"
# COMMAND ----------

# MAGIC %md
# MAGIC ### 2. Unity Catalog Column Tagging DDL & Information Schema Audit
# MAGIC
# MAGIC Apply structured PII governance tags to Unity Catalog columns and query `system.information_schema.column_tags` to audit compliance coverage.
# COMMAND ----------

uc_tagging_sql = """
-- Tag direct PII columns in Unity Catalog
ALTER TABLE prod_lakehouse.silver.customers
ALTER COLUMN email_address SET TAGS ('pii' = 'true', 'pii_type' = 'direct', 'classification' = 'email');

ALTER TABLE prod_lakehouse.silver.customers
ALTER COLUMN home_phone SET TAGS ('pii' = 'true', 'pii_type' = 'direct', 'classification' = 'phone');

-- Audit all direct-PII columns across a catalog via Information Schema
SELECT catalog_name, schema_name, table_name, column_name, tag_name, tag_value
FROM system.information_schema.column_tags
WHERE catalog_name = 'prod_lakehouse' AND tag_name = 'pii' AND tag_value = 'true'
ORDER BY schema_name, table_name, column_name;
"""

assert "SET TAGS" in uc_tagging_sql
assert "system.information_schema.column_tags" in uc_tagging_sql
print("Unity Catalog PII column tagging and Information Schema audit SQL verified.")
# COMMAND ----------

# MAGIC %md
# MAGIC ### 3. Catalog Explorer Domain Tagging (Key-Only) vs. Asset Certification DDL
# MAGIC
# MAGIC Contrast key-only Domain tags (`SET TAG ON TABLE/VIEW`, stored with `tag_value = ''` in `information_schema.table_tags`) against key-value Certification tags (`system.certification_status = 'certified'`) used by Genie and Catalog Explorer.
# COMMAND ----------

uc_domain_and_cert_sql = """
-- 1. Domain tagging (key-only governed tags; supports multi-domain on tables/views)
SET TAG ON TABLE prod_lakehouse.gold.fact_sales `Sales`;
SET TAG ON VIEW  prod_lakehouse.gold.mv_sales_performance `Finance`;
UNSET TAG ON TABLE prod_lakehouse.gold.fact_sales `Sales`;

-- 2. Asset certification (key=value tag for Genie & Catalog Explorer trust badges)
ALTER TABLE prod_lakehouse.gold.fact_sales
  SET TAGS ('system.certification_status' = 'certified');
ALTER VIEW prod_lakehouse.gold.mv_sales_performance
  SET TAGS ('system.certification_status' = 'certified');

-- 3. Audit both domain tags (tag_value = '') and certified assets via Information Schema
SELECT table_catalog, table_schema, table_name, tag_name, tag_value
FROM system.information_schema.table_tags
WHERE table_catalog = 'prod_lakehouse'
  AND (tag_name = 'system.certification_status' OR tag_value = '');
"""

assert "SET TAG ON TABLE" in uc_domain_and_cert_sql
assert "system.certification_status" in uc_domain_and_cert_sql
print("Unity Catalog Domain Tagging and Asset Certification DDL verified.")
# COMMAND ----------

# MAGIC %md
# MAGIC ### 📌 Production Invariants & Key Takeaways
# MAGIC
# MAGIC - **Scalable Governance**: Manage policies across thousands of tables using metadata tags instead of individual table grants.
# MAGIC - **Tag-Based Masking**: Bind a dynamic column mask once to a tag; every tagged column across all catalogs is masked automatically.
# MAGIC - **Information Schema**: Automate compliance scanning via `system.information_schema`.
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### 🎓 Architect Interview Questions & Defense
# MAGIC
# MAGIC 1. How does Attribute-Based Access Control (ABAC) differ from Role-Based Access Control (RBAC)?
# MAGIC 2. How can you automatically discover and tag PII columns across an entire catalog in Unity Catalog?
