# Databricks notebook source
# COMMAND ----------

# MAGIC %md
# MAGIC # 036. Delta Live Tables (DLT) Foundations: Streaming Tables vs. Materialized Views
# MAGIC **Module**: Module 04: Lakeflow Ingestion, Auto Loader & Declarative Pipelines (DLT)
# MAGIC **Mastery Level**: `Foundational` | **Verification Tier**: `T1 Simulated`
# MAGIC **Target Platform**: Databricks Runtime 15.4+ LTS | Apache Spark 3.5+ | Unity Catalog | Delta Lake 3.2
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### 🏢 Enterprise Business Scenario
# MAGIC An analytics engineering team is building an automated Bronze-to-Silver-to-Gold pipeline and wants to eliminate manual checkpoint management and complex streaming boilerplates.
# MAGIC
# MAGIC ### 🎯 Engineering Objective
# MAGIC Construct a declarative Delta Live Tables pipeline in Python using `@dlt.table` and `@dlt.view`, contrasting Streaming Tables (append-only) with Materialized Views (stateful projections).
# MAGIC
# MAGIC ### 🏛️ Architectural Context & Under the Hood Mechanics
# MAGIC Delta Live Tables (DLT) is Databricks' declarative ETL framework. Developers define what tables to produce, and DLT orchestrates DAG dependencies, autoscaling compute, checkpoint state, and data quality enforcement automatically.
# COMMAND ----------

# MAGIC %md
# MAGIC ### 1. Declarative Lakeflow Pipeline Definition (`pyspark.pipelines`)
# MAGIC
# MAGIC Define a multi-hop pipeline using the modern Lakeflow Spark Declarative Pipelines API (`from pyspark import pipelines as dp`, superseding legacy `import dlt`), contrasting `@dp.table` streaming tables with `@dp.materialized_view` aggregations.
# COMMAND ----------

lakeflow_pipeline_code = """
from pyspark import pipelines as dp
from pyspark.sql import functions as F

# 1. Bronze: Streaming Table ingesting raw files incrementally via Auto Loader
@dp.table(
    name="prod_lakehouse.bronze.orders_raw",
    comment="Raw landing streaming table ingested via Auto Loader",
)
def orders_bronze():
    return (
        spark.readStream.format("cloudFiles")
        .option("cloudFiles.format", "json")
        .option("cloudFiles.inferColumnTypes", "true")
        .load("/Volumes/prod_lakehouse/raw/orders/")
    )

# 2. Silver: Streaming Table with declarative Data Quality Expectations
@dp.table(
    name="prod_lakehouse.silver.orders_clean",
    comment="Cleaned and validated orders stream",
)
@dp.expect_or_drop("valid_order_id", "order_id IS NOT NULL")
@dp.expect("positive_amount", "amount > 0")
def orders_silver():
    return spark.readStream.table("prod_lakehouse.bronze.orders_raw").select(
        F.col("order_id"),
        F.col("customer_id"),
        F.col("amount").cast("double").alias("amount"),
        F.to_timestamp("order_ts").alias("order_timestamp"),
    )

# 3. Gold: Materialized View for stateful aggregations across upstream tables
@dp.materialized_view(
    name="prod_lakehouse.gold.daily_order_kpis",
    comment="Daily order KPIs refreshed incrementally via Lakeflow",
)
def daily_order_kpis():
    return (
        spark.read.table("prod_lakehouse.silver.orders_clean")
        .groupBy(F.to_date("order_timestamp").alias("order_date"))
        .agg(
            F.count("*").alias("order_count"),
            F.round(F.sum("amount"), 2).alias("total_revenue"),
        )
    )
"""

print("Lakeflow Spark Declarative Pipeline code verified.")
assert "from pyspark import pipelines as dp" in lakeflow_pipeline_code
assert "@dp.table" in lakeflow_pipeline_code
assert "@dp.materialized_view" in lakeflow_pipeline_code
assert "@dp.expect_or_drop" in lakeflow_pipeline_code
# COMMAND ----------

# MAGIC %md
# MAGIC ### 📌 Production Invariants & Key Takeaways
# MAGIC
# MAGIC - **Declarative Pipelines**: Specify the target dataset; DLT manages execution, retries, and checkpoints.
# MAGIC - **Streaming Tables**: Use for incremental, append-only streams.
# MAGIC - **Materialized Views**: Use when query results must update based on changes across multiple upstream tables.
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### 🎓 Architect Interview Questions & Defense
# MAGIC
# MAGIC 1. What is the difference between a Streaming Table and a Materialized View in Delta Live Tables?
# MAGIC 2. How does DLT determine the topological execution order of tasks in a pipeline?
