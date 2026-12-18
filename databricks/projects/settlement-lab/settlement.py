"""Synthetic settlement experiments. Only the small aggregate results reach Python."""
from pyspark.sql import SparkSession, functions as F


def investigate(spark):
    # Keep AQE off for a reproducible diagnostic baseline, then change one factor.
    spark.conf.set("spark.sql.shuffle.partitions", "8")
    spark.conf.set("spark.sql.adaptive.enabled", "false")
    spark.conf.set("spark.sql.autoBroadcastJoinThreshold", "-1")
    payments = spark.range(100000, numPartitions=4).selectExpr(
        "id", "IF(id < 90000, 0, 1 + id % 100) AS merchant",
        "100L AS cents", "IF(id % 2 = 0, 1, 2) AS day_no")
    history = spark.sql("""
        SELECT * FROM VALUES (0,1,2,'A'), (0,2,3,'B')
        AS h(merchant, valid_from, valid_to, region)
    """)
    # Control: two versions match every payment for merchant zero.
    wrong = payments.join(history, "merchant", "left")
    assert tuple(wrong.agg(F.count("*"), F.sum("cents")).first()) == (190000, 19000000)

    def summary(dim):
        match = ((payments.merchant == dim.merchant)
                 & (payments.day_no >= dim.valid_from)
                 & (payments.day_no < dim.valid_to))
        return (payments.join(dim, match, "left")
                .groupBy(F.coalesce("region", F.lit("unknown")).alias("bucket"))
                .agg(F.count("*").alias("n"), F.sum("cents").alias("total")))

    expected = {"A": (45000, 4500000), "B": (45000, 4500000), "unknown": (10000, 1000000)}
    for label, dim in [("sort", history.hint("merge")), ("broadcast", F.broadcast(history)),
                       ("adaptive", history)]:
        if label == "adaptive":
            spark.conf.set("spark.sql.adaptive.enabled", "true")
            spark.conf.set("spark.sql.adaptive.autoBroadcastJoinThreshold", "1048576")
        query = summary(dim)
        actual = {r.bucket: (r.n, r.total) for r in query.collect()}
        assert actual == expected, actual
        print(label, actual)
        query.explain("formatted")

    spark.conf.set("spark.sql.adaptive.enabled", "false")
    for keys in [("merchant",), ("merchant", "salt")]:
        # Force the diagnostic exchange before counting. Include empty partitions.
        rows = (payments.withColumn("salt", F.pmod(F.xxhash64("id"), F.lit(16)))
                .repartition(8, *keys).select(F.spark_partition_id().alias("pid")))
        counts = {r.pid: r["count"] for r in rows.groupBy("pid").count().collect()}
        sizes = [counts.get(i, 0) for i in range(8)]
        print(keys, sizes)
        assert sum(sizes) == 100000
        if len(keys) == 1:
            assert max(sizes) >= 90000
        else:
            assert max(sizes) < 90000


if __name__ == "__main__":
    session = (SparkSession.builder.master("local[2]").appName("Settlement lab")
               .config("spark.ui.enabled", "false").getOrCreate())
    try:
        investigate(session.newSession())
    finally:
        session.stop()
