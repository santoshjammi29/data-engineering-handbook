# Databricks notebook source
# COMMAND ----------

# MAGIC %md
# MAGIC # 062. Databricks Genie Spaces: Conversational Data Intelligence & Certified SQL Assets
# MAGIC **Module**: Module 06: Databricks SQL (DBSQL), Photon & Semantic Layer
# MAGIC **Mastery Level**: `Intermediate` | **Verification Tier**: `T1 Simulated`
# MAGIC **Target Platform**: Databricks Runtime 15.4+ LTS | Apache Spark 3.5+ | Unity Catalog | Delta Lake 3.2
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### 🏢 Enterprise Business Scenario
# MAGIC Executive leaders want to ask business questions in natural language ('What was our top selling product in EMEA last month?') and receive accurate SQL-backed answers with zero hallucination.
# MAGIC
# MAGIC ### 🎯 Engineering Objective
# MAGIC Configure a Databricks Genie Space, define certified SQL assets, author semantic descriptions, and curate trusted benchmarks to guide LLM query generation.
# MAGIC
# MAGIC ### 🏛️ Architectural Context & Under the Hood Mechanics
# MAGIC Databricks Genie provides a conversational AI interface over Lakehouse data. It combines foundation models with enterprise semantic metadata, Unity Catalog schemas, and certified SQL queries to generate verifiable SQL answers.
# COMMAND ----------

# MAGIC %md
# MAGIC ### 1. Genie Space Semantic Configuration
# MAGIC
# MAGIC Define trusted tables, column descriptions, and certified SQL benchmark queries for Genie.
# COMMAND ----------

genie_space_config = {
    "space_name": "Executive Sales Intelligence",
    "tables": ["prod_lakehouse.gold.fact_sales", "prod_lakehouse.gold.dim_products"],
    "curated_sql_assets": [
        {
            "question": "What is our definition of monthly recurring revenue (MRR)?",
            "sql": "SELECT SUM(plan_price) FROM subscriptions WHERE status = 'ACTIVE' AND billing_cycle = 'MONTHLY'"
        }
    ],
    "semantic_guidelines": [
        "Always exclude test accounts where email ends with @example.com",
        "Total revenue must always use the 'net_revenue' column, not 'gross_revenue'"
    ]
}

print(f"Genie Space: {genie_space_config['space_name']}")
print(f"Curated Benchmarks: {len(genie_space_config['curated_sql_assets'])}")
print(f"Semantic Guardrails: {len(genie_space_config['semantic_guidelines'])}")
assert len(genie_space_config["semantic_guidelines"]) == 2
# COMMAND ----------

# MAGIC %md
# MAGIC ### 2. Genie Ontology Context Hierarchy & Cross-Fact KPI Governance
# MAGIC
# MAGIC Separate inferred schema context (PK/FK + column `COMMENT`s) from modeled context (UC Metric Views attached exclusively to Genie), govern cross-fact KPIs (e.g., Return Rate across sales and returns facts) via UC Discover Pages, and track SQL-automatable vs. UI-only setup steps.
# COMMAND ----------

genie_ontology_governance = {
    "context_hierarchy": {
        "inferred_context": "Table/column COMMENTs + informational PRIMARY KEY / FOREIGN KEY constraints",
        "modeled_context": "Attach ONLY certified Unity Catalog Metric Views to Genie (exclude raw fact tables to avoid formula drift)",
        "cross_fact_kpis": "Govern ratios spanning two fact tables (e.g. return_amount / total_revenue) via a UC Discover Page + Genie custom instructions",
    },
    "automation_matrix": {
        "sql_automatable": [
            "Catalog/schema/table DDL + informational PK/FK constraints",
            "Unity Catalog Metric Views (WITH METRICS LANGUAGE YAML)",
            "Domain tags (SET TAG ON TABLE/VIEW) & Certification (system.certification_status = 'certified')",
        ],
        "ui_only": [
            "Creating Catalog Explorer Domains",
            "Creating/certifying Genie Spaces & authoring UC Discover Pages",
        ],
    },
}

assert len(genie_ontology_governance["automation_matrix"]["sql_automatable"]) == 3
assert "cross_fact_kpis" in genie_ontology_governance["context_hierarchy"]
print("Genie Ontology context hierarchy and automation matrix verified.")
# COMMAND ----------

# MAGIC %md
# MAGIC ### 📌 Production Invariants & Key Takeaways
# MAGIC
# MAGIC - **Grounded in SQL**: Genie always presents the exact SQL query executed, allowing human verification.
# MAGIC - **Certified Assets**: Curate approved SQL templates to train Genie on complex proprietary calculations.
# MAGIC - **Zero Hallucination Guardrails**: Semantic instructions instruct the LLM on business logic rules.
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### 🎓 Architect Interview Questions & Defense
# MAGIC
# MAGIC 1. How does Databricks Genie ensure that natural language queries generate mathematically accurate SQL?
# MAGIC 2. What role do certified benchmark queries play in tuning a Genie Space?
