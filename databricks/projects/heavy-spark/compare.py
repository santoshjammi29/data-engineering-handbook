# Databricks notebook source
# Run on classic job compute. No files or tables are persisted.
from time import perf_counter

from pyspark.sql import SparkSession, Window, functions as F


def measure(session, partitions, hot):
    # A window keeps all rows until ranking. A simple sum could preaggregate
    # before the exchange and hide the very skew this lab is meant to expose.
    n = 1_000_000
    session.conf.set("spark.sql.shuffle.partitions", str(partitions))
    key = F.col("id") % 10000
    if hot:
        key = F.when(F.col("id") < 900000, F.lit(0)).otherwise(key)
    facts = session.range(n, numPartitions=16).withColumn("merchant", key)
    spec = Window.partitionBy("merchant").orderBy("id")
    result = (facts.withColumn("rn", F.row_number().over(spec))
              .agg(F.count("*").alias("rows_seen"),
                   F.sum("rn").alias("rank_sum"),
                   F.max("rn").alias("largest_group")))
    start = perf_counter()
    actual = tuple(result.first())
    elapsed = perf_counter() - start
    # The final 100k rows contain ten more payments for merchant zero.
    expected = ((n, 900010 * 900011 // 2 + 9999 * 55, 900010)
                if hot else (n, 10000 * 5050, 100))
    assert actual == expected, (actual, expected)
    print("requested partitions, hot key, seconds, result", partitions, hot, elapsed, actual)
    result.explain("formatted")


session = SparkSession.getActiveSession() or SparkSession.builder.getOrCreate()
setting = "spark.sql.shuffle.partitions"
prior = session.conf.get(setting)
try:
    for skew in (False, True):
        for count in (8, 64):
            measure(session, count, skew)
finally:
    session.conf.set(setting, prior)
