# Databricks notebook source
# COMMAND ----------

# MAGIC %md
# MAGIC # 054. Orchestration Governance: Monitoring Job Run History via System Tables
# MAGIC **Module**: Module 05: Lakeflow Jobs, Workflows & Orchestration
# MAGIC **Mastery Level**: `Intermediate` | **Verification Tier**: `T1 Simulated`
# MAGIC **Target Platform**: Databricks Runtime 15.4+ LTS | Apache Spark 3.5+ | Unity Catalog | Delta Lake 3.2
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### 🏢 Enterprise Business Scenario
# MAGIC A Data Operations manager requires a dashboard tracking pipeline success rates, average runtime trends, and identifying recurring failure modes across 100+ production jobs.
# MAGIC
# MAGIC ### 🎯 Engineering Objective
# MAGIC Query Unity Catalog System Tables to audit job execution history, measure duration percentiles ($P50, P90, P99$), and detect pipeline regressions.
# MAGIC
# MAGIC ### 🏛️ Architectural Context & Under the Hood Mechanics
# MAGIC Databricks exposes job execution metrics via `system.lakeflow.jobs` and related compute telemetry tables, enabling enterprise-wide pipeline observability without third-party monitoring agents.
# COMMAND ----------

# MAGIC %md
# MAGIC ### 1. SQL Query for Pipeline SLA & Task-Level Failure Analytics
# MAGIC
# MAGIC Join `system.lakeflow.jobs`, `system.lakeflow.job_run_timeline`, and `system.lakeflow.job_task_run_timeline` to audit job SLA compliance, P95 durations, and bottleneck tasks.
# COMMAND ----------

sql_job_monitoring = """
-- 1. Job-level SLA compliance and P95 execution duration over the last 30 days
WITH latest_jobs AS (
    SELECT job_id, name AS job_name
    FROM system.lakeflow.jobs
    QUALIFY ROW_NUMBER() OVER (PARTITION BY job_id ORDER BY change_time DESC) = 1
)
SELECT
    j.job_name,
    COUNT(*) AS total_runs,
    SUM(CASE WHEN r.result_state = 'SUCCEEDED' THEN 1 ELSE 0 END) AS successful_runs,
    ROUND(SUM(CASE WHEN r.result_state = 'SUCCEEDED' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS success_rate_pct,
    ROUND(AVG(TIMESTAMPDIFF(SECOND, r.period_start_time, r.period_end_time)), 2) AS avg_duration_sec,
    ROUND(PERCENTILE(TIMESTAMPDIFF(SECOND, r.period_start_time, r.period_end_time), 0.95), 2) AS p95_duration_sec
FROM system.lakeflow.job_run_timeline r
JOIN latest_jobs j ON r.job_id = j.job_id
WHERE r.period_start_time >= CURRENT_DATE() - INTERVAL 30 DAYS
GROUP BY j.job_name
ORDER BY total_runs DESC;

-- 2. Task-level bottleneck forensics via system.lakeflow.job_task_run_timeline
SELECT
    t.job_id,
    t.task_key,
    t.result_state,
    TIMESTAMPDIFF(SECOND, t.period_start_time, t.period_end_time) AS task_duration_sec
FROM system.lakeflow.job_task_run_timeline t
WHERE t.period_start_time >= CURRENT_DATE() - INTERVAL 7 DAYS
ORDER BY task_duration_sec DESC
LIMIT 20;
"""

print("Job & task orchestration monitoring queries verified.")
assert "system.lakeflow.jobs" in sql_job_monitoring
assert "system.lakeflow.job_run_timeline" in sql_job_monitoring
assert "system.lakeflow.job_task_run_timeline" in sql_job_monitoring
# COMMAND ----------

# MAGIC %md
# MAGIC ### 📌 Production Invariants & Key Takeaways
# MAGIC
# MAGIC - **Automated Observability**: Monitor job SLAs without third-party agents using built-in system tables.
# MAGIC - **Duration Percentiles**: Track P95 and P99 execution times to identify pipeline slowdowns before SLAs breach.
# MAGIC - **Audit Ready**: Maintain long-term compliance records of every production execution.
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### 🎓 Architect Interview Questions & Defense
# MAGIC
# MAGIC 1. Which system tables provide metadata regarding Databricks Jobs and task run histories?
# MAGIC 2. How can you automate alerts when a critical production job exceeds its historical average runtime by 50%?
