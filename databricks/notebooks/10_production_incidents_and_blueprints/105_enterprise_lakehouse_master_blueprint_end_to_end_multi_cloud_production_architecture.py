# Databricks notebook source
# COMMAND ----------

# MAGIC %md
# MAGIC # 105. Enterprise Lakehouse Master Blueprint: End-to-End Multi-Cloud Production Architecture
# MAGIC **Module**: Module 10: Production Incidents, Triage & Architecture Blueprints
# MAGIC **Mastery Level**: `Architect` | **Verification Tier**: `T2 Local-executable`
# MAGIC **Target Platform**: Databricks Runtime 15.4+ LTS | Apache Spark 3.5+ | Unity Catalog | Delta Lake 3.2
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### 🏢 Enterprise Business Scenario
# MAGIC A retail sales team needs to reconcile regional revenue after duplicate deliveries and out-of-order corrections.
# MAGIC
# MAGIC ### 🎯 Engineering Objective
# MAGIC Load a bounded JSON batch, quarantine malformed records, keep the latest order version, and compute regional revenue. Replay the batch and apply a stale correction to verify stable Silver and Gold results.
# MAGIC
# MAGIC ### 🏛️ Architectural Context & Under the Hood Mechanics
# MAGIC JSON file stream -> Bronze Delta -> Quarantine and Silver Delta -> regional Gold. The lesson exercises OSS Delta. For practice, know window ranking and Delta MERGE and budget 35 minutes. Managed ingestion, governance and orchestration require workspace tests.
# COMMAND ----------

import tempfile
from pathlib import Path
from delta.tables import DeltaTable
from pyspark.sql import Window, functions as F
from pyspark.sql.types import DoubleType, LongType, StringType, StructField, StructType
# COMMAND ----------

# MAGIC %md
# MAGIC ### 1. End-to-End Bronze Stream -> Quarantine Split -> Silver Delta MERGE -> Gold KPIs
# MAGIC
# MAGIC Execute the full multi-hop medallion pipeline in local Spark + Delta 3.2 and reconcile counts and revenue across Bronze, Quarantine, Silver, and Gold.
# COMMAND ----------

lab_dir = Path(tempfile.mkdtemp(prefix="hb_105_", dir=globals().get("HANDBOOK_TMP_DIR")))
landing = lab_dir / "raw_orders"
landing.mkdir(parents=True)
bronze_path = str(lab_dir / "bronze_orders")
dlq_path = str(lab_dir / "bronze_dlq")
silver_path = str(lab_dir / "silver_orders")
gold_path = str(lab_dir / "gold_region_kpis")

raw_json = [
    '{"order_id": "O-1", "region": "US", "amount": 100.0, "event_seq": 1}',
    '{"order_id": "O-1", "region": "US", "amount": 150.0, "event_seq": 2}',  # Update for O-1!
    '{"order_id": "O-2", "region": "EU", "amount": 250.0, "event_seq": 1}',
    '{"order_id": "O-2", "region": "EU", "amount": 250.0, "event_seq": 1}',  # Exact replay
    '{"order_id": "O-BAD", "region": "EU", "amount": "CORRUPT"',             # Malformed JSON -> DLQ!
]
(landing / "batch_01.json").write_text("\n".join(raw_json) + "\n", encoding="utf-8")

raw_schema = StructType(
    [
        StructField("order_id", StringType(), True),
        StructField("region", StringType(), True),
        StructField("amount", DoubleType(), True),
        StructField("event_seq", LongType(), True),
        StructField("_corrupt", StringType(), True),
    ]
)

# 1. Bronze streaming ingestion with corrupt payload isolation
q = (
    spark.readStream.format("json")
    .schema(raw_schema)
    .option("columnNameOfCorruptRecord", "_corrupt")
    .load(str(landing))
    .writeStream.format("delta")
    .option("checkpointLocation", str(lab_dir / "ckpt_bronze"))
    .trigger(availableNow=True)
    .start(bronze_path)
)
try:
    if not q.awaitTermination(120):
        raise TimeoutError("Bronze file stream did not drain within 120 seconds")
finally:
    if q.isActive:
        q.stop()

bronze_df = spark.read.format("delta").load(bronze_path)
bronze_df.filter(F.col("_corrupt").isNotNull()).write.format("delta").save(dlq_path)

# 2. Silver governed Delta table (Deletion Vectors + CDF + CHECK constraint)
spark.sql(f"""
    CREATE TABLE t105_silver (order_id STRING, region STRING, amount DOUBLE, event_seq BIGINT) USING DELTA
    LOCATION '{silver_path}'
    TBLPROPERTIES ('delta.enableDeletionVectors' = 'true', 'delta.enableChangeDataFeed' = 'true')
""")
spark.sql("ALTER TABLE t105_silver ADD CONSTRAINT positive_amt CHECK (amount > 0)")

valid_dedup = (
    bronze_df.filter(F.col("_corrupt").isNull())
    # Drop exact duplicates first. Conflicting payloads with the same order and
    # event sequence require a source-side tie-breaker or a quarantine policy.
    .dropDuplicates(["order_id", "region", "amount", "event_seq"])
    .withColumn("_rn", F.row_number().over(Window.partitionBy("order_id").orderBy(F.col("event_seq").desc())))
    .filter(F.col("_rn") == 1)
    .select("order_id", "region", "amount", "event_seq")
)
def merge_order_versions(source):
    # Guard matched updates so late deliveries cannot overwrite a newer order
    # and replaying the same sequence leaves the business rows unchanged.
    (
        DeltaTable.forPath(spark, silver_path).alias("t")
        .merge(source.alias("s"), "t.order_id = s.order_id")
        .whenMatchedUpdateAll(condition="s.event_seq > t.event_seq")
        .whenNotMatchedInsertAll()
        .execute()
    )

merge_order_versions(valid_dedup)
merge_order_versions(valid_dedup)
# Reuse the first version from Bronze as a stale arrival in a later batch.
stale = bronze_df.filter("order_id = 'O-1' AND event_seq = 1").drop("_corrupt")
merge_order_versions(stale)

# 3. Gold Liquid-Clustered BI KPI table
spark.sql(f"""
    CREATE TABLE t105_gold (region STRING, orders BIGINT, net_revenue DOUBLE) USING DELTA
    LOCATION '{gold_path}'
    CLUSTER BY (region)
""")
spark.sql("""
    INSERT OVERWRITE t105_gold
    SELECT region, COUNT(*) AS orders, SUM(amount) AS net_revenue
    FROM t105_silver
    GROUP BY region
""")

# Collect only the small fixture and compare every business row.
# A malformed JSON row can have null parsed fields. Its raw payload is the contract.
quarantined = spark.read.format("delta").load(dlq_path).select("_corrupt").collect()
assert quarantined == [(raw_json[-1],)], quarantined
silver = spark.table("t105_silver").orderBy("order_id").collect()
assert silver == [("O-1", "US", 150.0, 2), ("O-2", "EU", 250.0, 1)], silver
gold = spark.table("t105_gold").orderBy("region").collect()
assert gold == [("EU", 1, 250.0), ("US", 1, 150.0)], gold
# COMMAND ----------

# MAGIC %md
# MAGIC ### 📌 Production Invariants & Key Takeaways
# MAGIC
# MAGIC - **Reconciliation**: Check the quarantined payload plus every Silver order and Gold region. Aggregate totals can conceal swapped rows.
# MAGIC - **Modern Delta Defaults**: Enable Deletion Vectors, Change Data Feed, Liquid Clustering, and storage `CHECK` constraints together.
# MAGIC - **Replay**: Apply newer sequences only. An equal sequence with a conflicting payload needs an explicit resolution policy.
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### 🎓 Architect Interview Questions & Defense
# MAGIC
# MAGIC 1. How do all components of the Databricks Data Intelligence Platform fit together in a modern enterprise architecture?
# MAGIC 2. What are the top three architectural principles that differentiate a successful lakehouse implementation from a failed data swamp?
