# Databricks notebook source
# COMMAND ----------

# MAGIC %md
# MAGIC # 089. Calculating DBU Consumption & Cloud Costs via system.billing.usage
# MAGIC **Module**: Module 09: FinOps, Observability & System Tables Masterclass
# MAGIC **Mastery Level**: `Intermediate` | **Verification Tier**: `T2 Local-executable`
# MAGIC **Target Platform**: Databricks Runtime 15.4+ LTS | Apache Spark 3.5+ | Unity Catalog | Delta Lake 3.2
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### 🏢 Enterprise Business Scenario
# MAGIC A FinOps analyst needs to produce a daily executive report calculating total DBU spend, converting DBUs to currency based on contract rates, and identifying cost drivers.
# MAGIC
# MAGIC ### 🎯 Engineering Objective
# MAGIC Execute Spark SQL aggregations joining local telemetry modeled after `system.billing.usage`, `system.billing.list_prices` (`price_end_time IS NULL`), and `system.lakeflow.job_run_timeline` to calculate exact SKU and job-run dollar costs.
# MAGIC
# MAGIC ### 🏛️ Architectural Context & Under the Hood Mechanics
# MAGIC `system.billing.usage` records hourly DBU usage (`workspace_id`, `sku_name`, `usage_quantity`, `usage_metadata.job_run_id`). Joining against active list prices (`system.billing.list_prices` where `price_end_time IS NULL`) and `system.lakeflow.job_run_timeline` yields exact run-level USD attribution without hardcoded rate constants.
# COMMAND ----------

# MAGIC %md
# MAGIC ### 1. FinOps DBU-to-USD Attribution (`billing.usage` × `billing.list_prices` × `lakeflow.job_run_timeline`)
# MAGIC
# MAGIC Materialize `billing_usage`, `billing_list_prices`, and `lakeflow_job_run_timeline` temp views in Spark SQL, join active SKU list prices (`price_end_time IS NULL`), and compute exact SKU and job-run USD spend.
# COMMAND ----------

billing_records = [
    ("2026-11-20", "STANDARD_ALL_PURPOSE_COMPUTE", "ws-prod-01", 120.0, None),
    ("2026-11-20", "PREMIUM_JOBS_SERVERLESS_COMPUTE", "ws-prod-01", 410.0, "run-9001"),
    ("2026-11-20", "SERVERLESS_SQL", "ws-bi-02", 85.0, None),
    ("2026-11-21", "STANDARD_ALL_PURPOSE_COMPUTE", "ws-prod-01", 290.0, None),
    ("2026-11-21", "PREMIUM_JOBS_SERVERLESS_COMPUTE", "ws-prod-01", 400.0, "run-9002"),
]
spark.createDataFrame(
    billing_records, ["usage_date", "sku_name", "workspace_id", "usage_quantity", "job_run_id"]
).createOrReplaceTempView("billing_usage")

# Modeled after `system.billing.list_prices` (active row has price_end_time IS NULL)
list_prices = [
    ("STANDARD_ALL_PURPOSE_COMPUTE", 0.55, None),
    ("PREMIUM_JOBS_SERVERLESS_COMPUTE", 0.35, None),
    ("PREMIUM_JOBS_SERVERLESS_COMPUTE", 0.30, "2026-01-01"),  # Historical expired rate
    ("SERVERLESS_SQL", 0.70, None),
]
spark.createDataFrame(
    list_prices, ["sku_name", "effective_list_price", "price_end_time"]
).createOrReplaceTempView("billing_list_prices")

# Modeled after `system.lakeflow.job_run_timeline`
job_runs = [
    ("run-9001", "nightly_medallion_etl", "SUCCEEDED"),
    ("run-9002", "nightly_medallion_etl", "SUCCEEDED"),
]
spark.createDataFrame(
    job_runs, ["job_run_id", "job_name", "result_state"]
).createOrReplaceTempView("lakeflow_job_run_timeline")

# Exact production join pattern across billing.usage, billing.list_prices, and lakeflow timeline
daily_cost_df = spark.sql("""
    WITH active_prices AS (
        SELECT sku_name, effective_list_price AS unit_price_usd
        FROM billing_list_prices
        WHERE price_end_time IS NULL
    )
    SELECT
        u.usage_date,
        u.sku_name,
        u.workspace_id,
        COALESCE(j.job_name, 'INTERACTIVE_OR_SQL') AS workload_name,
        ROUND(SUM(u.usage_quantity), 2) AS dbus,
        ROUND(SUM(u.usage_quantity * p.unit_price_usd), 2) AS estimated_cost_usd
    FROM billing_usage u
    JOIN active_prices p ON u.sku_name = p.sku_name
    LEFT JOIN lakeflow_job_run_timeline j ON u.job_run_id = j.job_run_id
    GROUP BY 1, 2, 3, 4
    ORDER BY estimated_cost_usd DESC
""")

rows = daily_cost_df.collect()
total_usd = round(sum(r["estimated_cost_usd"] for r in rows), 2)
job_run_usd = round(sum(r["estimated_cost_usd"] for r in rows if r["workload_name"] == "nightly_medallion_etl"), 2)
print(f"Top Spend Driver: {rows[0]['sku_name']} (${rows[0]['estimated_cost_usd']}) | Total Spend: ${total_usd} | Job Spend: ${job_run_usd}")
assert rows[0]["sku_name"] == "STANDARD_ALL_PURPOSE_COMPUTE"
assert job_run_usd == round((410.0 + 400.0) * 0.35, 2)
assert total_usd == round(120.0 * 0.55 + 410.0 * 0.35 + 85.0 * 0.70 + 290.0 * 0.55 + 400.0 * 0.35, 2)
# COMMAND ----------

# MAGIC %md
# MAGIC ### 📌 Production Invariants & Key Takeaways
# MAGIC
# MAGIC - **Accurate SKU Tracking**: Distinguish between high-cost Interactive compute and cost-effective Job compute.
# MAGIC - **Contract Normalization**: Multiply DBUs by contracted tier rates to calculate exact monthly cloud spend.
# MAGIC - **Proactive Budgeting**: Monitor daily burn rates to forecast end-of-month budget overages.
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### 🎓 Architect Interview Questions & Defense
# MAGIC
# MAGIC 1. What is the difference between `usage_quantity` in `system.billing.usage` and the underlying cloud VM cost?
# MAGIC 2. How does `system.billing.usage` capture serverless compute versus classic compute consumption?
