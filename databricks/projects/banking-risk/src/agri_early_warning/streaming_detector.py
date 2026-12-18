"""
Real-Time Credit Early Warning System (EWS)
Tracks 30-day sliding account anomalies, unauthorized overdraft events,
and liquidity stress using Structured Streaming with off-heap RocksDB state store.
"""
from pyspark.sql import functions as F

def start_ews_streaming(spark, event_hub_options, checkpoint_path, target_table):
    # Enable off-heap RocksDB State Store provider
    spark.conf.set(
        "spark.sql.streaming.stateStore.providerClass",
        "com.databricks.sql.streaming.state.RocksDBStateStoreProvider"
    )
    spark.conf.set("spark.sql.streaming.stateStore.rocksdb.changelogCheckpointing.enabled", "true")

    raw_stream = (
        spark.readStream.format("azureEventHubs")
        .options(**event_hub_options)
        .load()
    )

    parsed_stream = (
        raw_stream.select(F.from_json(F.col("body").cast("string"), "borrower_id STRING, account_id STRING, transaction_amount DOUBLE, balance DOUBLE, event_time TIMESTAMP").alias("data"))
        .select("data.*")
        .withWatermark("event_time", "2 hours")
    )

    # 30-day sliding window aggregation for persistent overdraft and liquidity distress
    ews_signals = (
        parsed_stream.groupBy(
            F.window(F.col("event_time"), "30 days", "1 day"),
            F.col("borrower_id")
        )
        .agg(
            F.count(F.when(F.col("balance") < 0, 1)).alias("days_in_overdraft"),
            F.min("balance").alias("peak_unauthorized_draw"),
            F.count("transaction_amount").alias("transaction_velocity")
        )
        .filter(F.col("days_in_overdraft") >= 5)
    )

    query = (
        ews_signals.writeStream
        .format("delta")
        .outputMode("update")
        .option("checkpointLocation", checkpoint_path)
        .toTable(target_table)
    )
    return query
