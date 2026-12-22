# Databricks, Apache Spark, Spark SQL and PySpark

> Track ID: `spark` · Source reference: `Databricks_Spark_SQL_PySpark_200.pdf` · **20 modules** · **200 concepts** · **40 interview drills** · **20 advanced cases**

Return to [Curriculum 1200 Index](../README.md).

## Modules

- [`spark-01` Spark execution](#spark-01-spark-execution)
- [`spark-02` Schemas and ingestion](#spark-02-schemas-and-ingestion)
- [`spark-03` PySpark columns](#spark-03-pyspark-columns)
- [`spark-04` Nulls and validation](#spark-04-nulls-and-validation)
- [`spark-05` Spark SQL foundations](#spark-05-spark-sql-foundations)
- [`spark-06` Aggregation strategies](#spark-06-aggregation-strategies)
- [`spark-07` Joins and cardinality](#spark-07-joins-and-cardinality)
- [`spark-08` Windows and sequencing](#spark-08-windows-and-sequencing)
- [`spark-09` Nested data and functions](#spark-09-nested-data-and-functions)
- [`spark-10` Time and calendars](#spark-10-time-and-calendars)
- [`spark-11` Plans and optimization](#spark-11-plans-and-optimization)
- [`spark-12` Shuffle and adaptive execution](#spark-12-shuffle-and-adaptive-execution)
- [`spark-13` Memory and persistence](#spark-13-memory-and-persistence)
- [`spark-14` Delta transactions](#spark-14-delta-transactions)
- [`spark-15` Delta layout and changes](#spark-15-delta-layout-and-changes)
- [`spark-16` Structured Streaming](#spark-16-structured-streaming)
- [`spark-17` Auto Loader and replay](#spark-17-auto-loader-and-replay)
- [`spark-18` Unity Catalog](#spark-18-unity-catalog)
- [`spark-19` Jobs and delivery](#spark-19-jobs-and-delivery)
- [`spark-20` Reliability and cost](#spark-20-reliability-and-cost)

## spark-01 — Spark execution

### Concepts

#### spark-001 (#1): Driver

Coordinates a session and plans distributed work. *(p. 3)*

```python
spark.sparkContext.appName
```

#### spark-002 (#2): Executor

A worker process runs tasks and caches partitions. *(p. 3)*

```python
spark.sparkContext.getConf().get("spark.executor.memory","default")
```

#### spark-003 (#3): Partition

A logical slice processed by one task per stage. *(p. 3)*

```python
df.repartition(8)
```

#### spark-004 (#4): Lazy transformation

Records an operation without reading all rows. *(p. 3)*

```python
q = df.filter("amt > 0")
```

#### spark-005 (#5): Action

Requests a result and triggers computation. *(p. 3)*

```python
q.count()
```

#### spark-006 (#6): Narrow dependency

Each output partition uses a limited set of parents. *(p. 3)*

```python
df.select("id")
```

#### spark-007 (#7): Wide dependency

Grouping by key can redistribute data across workers. *(p. 3)*

```python
df.groupBy("acct").count()
```

#### spark-008 (#8): Stage boundary

An exchange separates dependent sets of tasks. *(p. 3)*

```python
df.distinct().explain()
```

#### spark-009 (#9): Task retry

A failed partition may run again, so side effects must tolerate repeats. *(p. 3)*

```python
spark.sparkContext.getConf().get("spark.task.maxFailures","default")
```

#### spark-010 (#10): Driver collection

Transfers only a bounded sample when limited first. *(p. 3)*

```python
df.limit(5).collect()
```

### Interview Drills

- **`spark-01-q1` (p. 3):** Why can count succeed while collect fails?
  - **Answer:** Both scan rows, but collect transfers every result to driver memory.
- **`spark-01-q2` (p. 3):** Where does a failed task resume?
  - **Answer:** Spark retries the partition. Lost shuffle blocks can also require upstream stages to rerun.

### Advanced Case: Speculative execution

- **Symptom:** A retried partition duplicates writes to an external service.
- **Diagnostic Check:** Correlate attempt IDs with stable business event IDs in the destination.
- **Decision & Trade-off:** Stage immutable results and merge by event ID. Task attempt IDs identify executions rather than business events.
- **Acceptance Test:** Replay the same partition and compare target key multiplicities and totals.

## spark-02 — Schemas and ingestion

Projects: [`project-10`](../projects-and-labs.md#project-10)

### Concepts

#### spark-011 (#11): Schema contract

Names columns and fixes their types before parsing. *(p. 4)*

```python
ddl="id STRING, amt DECIMAL(18,2)"
```

#### spark-012 (#12): CSV header

Uses the first record as field names. *(p. 4)*

```python
spark.read.option("header",True).csv(path)
```

#### spark-013 (#13): Explicit parsing

Applies declared types instead of inferring them. *(p. 4)*

```python
spark.read.schema(ddl).csv(path)
```

#### spark-014 (#14): Fail-fast ingestion

Aborts when a malformed record is encountered. *(p. 4)*

```python
spark.read.option("mode","FAILFAST").json(p)
```

#### spark-015 (#15): Multiline JSON

Treats a whole file as a JSON document. *(p. 4)*

```python
spark.read.option("multiLine",True).json(p)
```

#### spark-016 (#16): Parquet scan

Reads typed columns from columnar files. *(p. 4)*

```python
spark.read.parquet(path)
```

#### spark-017 (#17): Schema merging

Combines compatible fields across file versions at extra planning cost. *(p. 4)*

```python
spark.read.option("mergeSchema",True).parquet(p)
```

#### spark-018 (#18): Source provenance

Retains file identity for replay and investigation. *(p. 4)*

```python
raw.select("*","_metadata.file_path")
```

#### spark-019 (#19): Binary ingestion

Exposes file content and sizes as rows. *(p. 4)*

```python
spark.read.format("binaryFile").load(p)
```

#### spark-020 (#20): Typed empty frame

Preserves a schema when no records arrive. *(p. 4)*

```python
spark.createDataFrame([],ddl)
```

### Interview Drills

- **`spark-02-q1` (p. 4):** Why supply a schema for CSV?
  - **Answer:** Inference costs another pass and can misinterpret identifiers with leading zeros.
- **`spark-02-q2` (p. 4):** A CSV key becomes 7 instead of 007. Why?
  - **Answer:** Inference treated it as an integer. Parse as string before information is lost.

### Advanced Case: Schema rescue workflow

- **Symptom:** A producer changes a numeric field to mixed text.
- **Diagnostic Check:** Profile the rescued payload by file and producer revision using sample malformed records.
- **Decision & Trade-off:** Keep the original input, quarantine invalid conversions and promote a schema only after validating old and new files.
- **Acceptance Test:** Accepted plus rejected rows equal input rows, and replaying repaired files is idempotent.

## spark-03 — PySpark columns

### Concepts

#### spark-021 (#21): Projection

Keeps only columns needed downstream. *(p. 5)*

```python
df.select("id","amt")
```

#### spark-022 (#22): Column expression

Builds a distributed computation from a named field. *(p. 5)*

```python
F.col("amt") * 100
```

#### spark-023 (#23): Literal

Wraps a constant as a Spark column. *(p. 5)*

```python
df.withColumn("region",F.lit("IN"))
```

#### spark-024 (#24): Derived column

Creates or replaces a named expression. *(p. 5)*

```python
df.withColumn("tax",F.col("amt")*0.1)
```

#### spark-025 (#25): Renaming

Changes a field name without modifying values. *(p. 5)*

```python
df.withColumnRenamed("amt","amount")
```

#### spark-026 (#26): SQL projection

Evaluates SQL expressions inside a DataFrame transformation. *(p. 5)*

```python
df.selectExpr("id","amt*100 AS cents")
```

#### spark-027 (#27): Conditional branch

Maps matching rows to a value with an explicit fallback. *(p. 5)*

```python
F.when(F.col("amt")<0,"refund").otherwise("sale")
```

#### spark-028 (#28): Explicit cast

Converts a column to a declared type. *(p. 5)*

```python
F.col("amt").cast("decimal(19,2)")
```

#### spark-029 (#29): Column removal

Excludes specified attributes from the output. *(p. 5)*

```python
df.drop("raw")
```

#### spark-030 (#30): Column alias

Names an expression in a projection or aggregate. *(p. 5)*

```python
F.sum("amt").alias("gross")
```

### Interview Drills

- **`spark-03-q1` (p. 5):** Why did the original DataFrame retain the old name?
  - **Answer:** Transformations return new DataFrames. Assign the result explicitly.
- **`spark-03-q2` (p. 5):** Why prefer built-in expressions?
  - **Answer:** The optimizer can inspect them and often avoid moving data into a Python process.

### Advanced Case: Expression plan inflation

- **Symptom:** Hundreds of derived fields increase planning latency before tasks start.
- **Diagnostic Check:** Compare plan depth and planning time for chained withColumn calls versus one select.
- **Decision & Trade-off:** Group independent projections together and stage dependent expressions explicitly. Preserve evaluation order for dependent columns.
- **Acceptance Test:** Compare field types, null behavior, output values and planning time.

## spark-04 — Nulls and validation

Projects: [`project-10`](../projects-and-labs.md#project-10)

### Concepts

#### spark-031 (#31): Missing value

SQL null means unknown and requires an explicit predicate. *(p. 6)*

```python
df.filter(F.col("amt").isNull())
```

#### spark-032 (#32): Null-safe equality

Returns true when both operands are null. *(p. 6)*

```python
F.col("x").eqNullSafe(F.col("y"))
```

#### spark-033 (#33): Fallback value

Coalesce chooses the first non-null expression. *(p. 6)*

```python
F.coalesce("amt",F.lit(0))
```

#### spark-034 (#34): Fill policy

Replaces missing values in selected compatible fields. *(p. 6)*

```python
df.fillna({"region":"unknown"})
```

#### spark-035 (#35): Required keys

Drops rows missing an essential identifier. *(p. 6)*

```python
df.dropna(subset=["id"])
```

#### spark-036 (#36): Floating NaN

An invalid floating result differs from SQL null. *(p. 6)*

```python
F.isnan("score")
```

#### spark-037 (#37): Tolerant conversion

Returns null for malformed supported conversions. *(p. 6)*

```python
df.selectExpr("try_cast(raw AS INT)")
```

#### spark-038 (#38): Domain check

Retains values inside an inclusive range. *(p. 6)*

```python
df.filter(F.col("score").between(0,1))
```

#### spark-039 (#39): Completeness

Counts populated values per group. *(p. 6)*

```python
df.groupBy("acct").agg(F.count("amt"))
```

#### spark-040 (#40): Duplicate key

Multiple rows violate an expected uniqueness rule. *(p. 6)*

```python
df.groupBy("id").count().filter("count>1")
```

### Interview Drills

- **`spark-04-q1` (p. 6):** Why do count(*) and count(amt) differ?
  - **Answer:** Only the second ignores rows where amt is null.
- **`spark-04-q2` (p. 6):** How do you count missing amounts?
  - **Answer:** Subtract count(amt) from count(*). A zero amount is still populated.

### Advanced Case: Null join semantics

- **Symptom:** Unknown customer IDs create a massive accidental match group.
- **Diagnostic Check:** Count missing keys on both sides and compute their potential cross product under null-safe equality.
- **Decision & Trade-off:** Separate unknown identities before matching unless unknown-to-unknown is truly meaningful.
- **Acceptance Test:** Two missing left IDs and three missing right IDs produce no unauthorized six-row match.

## spark-05 — Spark SQL foundations

### Concepts

#### spark-041 (#41): Session view

Exposes a DataFrame under a session-local SQL name. *(p. 7)*

```python
df.createOrReplaceTempView("pay")
```

#### spark-042 (#42): SQL execution

Returns a DataFrame from a SQL statement. *(p. 7)*

```python
spark.sql("SELECT id FROM pay")
```

#### spark-043 (#43): Row filter

WHERE restricts source rows before aggregation. *(p. 7)*

```sql
SELECT id FROM pay WHERE amt>0
```

#### spark-044 (#44): Distinct keys

Removes duplicate output tuples. *(p. 7)*

```sql
SELECT DISTINCT acct FROM pay
```

#### spark-045 (#45): Common table expression

Names a query within one statement. *(p. 7)*

```sql
WITH x AS (SELECT * FROM pay) SELECT count(*) FROM x
```

#### spark-046 (#46): Aggregate filter

HAVING tests results after grouping. *(p. 7)*

```sql
SELECT acct FROM pay GROUP BY acct HAVING sum(amt)>100
```

#### spark-047 (#47): Top N

An ordered limit selects a bounded ranked result. *(p. 7)*

```sql
SELECT id FROM pay ORDER BY amt DESC,id LIMIT 3
```

#### spark-048 (#48): Union all

Concatenates rows and preserves duplicates. *(p. 7)*

```sql
SELECT id FROM pay UNION ALL SELECT 1
```

#### spark-049 (#49): Set difference

EXCEPT returns distinct rows absent from the second input. *(p. 7)*

```sql
SELECT id FROM pay EXCEPT SELECT 1
```

#### spark-050 (#50): Intersection

Returns values shared by both inputs. *(p. 7)*

```sql
SELECT id FROM pay INTERSECT SELECT 1
```

### Interview Drills

- **`spark-05-q1` (p. 7):** Why avoid SELECT * in a wide scan?
  - **Answer:** Column pruning can reduce file reads and protects callers from unexpected fields.
- **`spark-05-q2` (p. 7):** What makes TOP results stable?
  - **Answer:** Supply a total ordering including a unique tie-breaker. LIMIT alone has no guaranteed order.

### Advanced Case: Set multiplicity

- **Symptom:** A migration passes an EXCEPT comparison but doubles a payment.
- **Diagnostic Check:** Compare multiset differences in both directions after projecting columns in the same order.
- **Decision & Trade-off:** Use exceptAll or compare per-key multiplicities. Deduplication alone can hide excess copies.
- **Acceptance Test:** An injected duplicate appears exactly once in the excess-row report.

## spark-06 — Aggregation strategies

Verified Labs: [`lab-03`](../projects-and-labs.md#lab-03)

### Concepts

#### spark-051 (#51): Global total

Reduces a column to one result across all partitions. *(p. 8)*

```python
df.agg(F.sum("amt"))
```

#### spark-052 (#52): Grouped reduction

Computes one result per distinct grouping key. *(p. 8)*

```python
df.groupBy("acct").avg("amt")
```

#### spark-053 (#53): Exact cardinality

Counts distinct non-null keys using exact aggregation. *(p. 8)*

```python
F.countDistinct("id")
```

#### spark-054 (#54): Approximate count

Estimates distinct values with bounded relative error. *(p. 8)*

```python
F.approx_count_distinct("id",0.02)
```

#### spark-055 (#55): Percentile sketch

Approximates a quantile without globally sorting all rows. *(p. 8)*

```python
F.percentile_approx("amt",0.95)
```

#### spark-056 (#56): Conditional count

Sums indicators for records meeting a condition. *(p. 8)*

```sql
SELECT sum(IF(amt<0,1,0)) FROM pay
```

#### spark-057 (#57): Pivot

Turns selected category values into aggregate columns. *(p. 8)*

```python
df.groupBy("acct").pivot("kind").sum("amt")
```

#### spark-058 (#58): Rollup

Adds hierarchical subtotals and a grand total. *(p. 8)*

```python
df.rollup("region","acct").sum("amt")
```

#### spark-059 (#59): Cube

Computes every grouping combination, potentially exponential. *(p. 8)*

```python
df.cube("region","kind").count()
```

#### spark-060 (#60): Grouping marker

Distinguishes subtotal nulls from real missing values. *(p. 8)*

```python
df.rollup("acct").agg(F.grouping("acct"))
```

### Interview Drills

- **`spark-06-q1` (p. 8):** Why is the mean of daily means misleading?
  - **Answer:** Days have different counts. Divide the combined sum by the combined count.
- **`spark-06-q2` (p. 8):** When does pivot become risky?
  - **Answer:** Thousands of distinct categories create a very wide schema. Restrict categories or keep long-form rows.

### Advanced Case: Mergeable partial aggregates

- **Symptom:** A dashboard averages store averages and overweights small stores.
- **Diagnostic Check:** Test stores with one order at 100 and nine at 10.
- **Decision & Trade-off:** Carry sum and count through each aggregation layer. Averages alone cannot be combined without weights.
- **Acceptance Test:** Global mean equals 19 rather than 55 for this fixture.

## spark-07 — Joins and cardinality

Projects: [`project-11`](../projects-and-labs.md#project-11)

### Concepts

#### spark-061 (#61): Inner join

Retains matching combinations on both sides. *(p. 9)*

```python
df.join(dim,"acct","inner")
```

#### spark-062 (#62): Left outer

Preserves unmatched left rows with missing attributes. *(p. 9)*

```python
df.join(dim,"acct","left")
```

#### spark-063 (#63): Full outer

Preserves unmatched keys from either input. *(p. 9)*

```python
df.join(dim,"acct","full")
```

#### spark-064 (#64): Semi join

Returns matching left rows without copying right-side values. *(p. 9)*

```python
df.join(dim,"acct","left_semi")
```

#### spark-065 (#65): Anti join

Finds left rows with no match, useful for orphan keys. *(p. 9)*

```python
df.join(dim,"acct","left_anti")
```

#### spark-066 (#66): Cartesian product

Produces every pair and can multiply output dramatically. *(p. 9)*

```python
df.crossJoin(dim.limit(2))
```

#### spark-067 (#67): Compound join

Requires agreement across several key fields. *(p. 9)*

```python
df.join(dim,["acct","region"])
```

#### spark-068 (#68): Broadcast join

Copies a small build side to workers to avoid a large shuffle. *(p. 9)*

```python
df.join(F.broadcast(dim),"acct")
```

#### spark-069 (#69): Merge hint

Requests a sorted merge where compatible. *(p. 9)*

```python
df.hint("merge").join(dim,"acct")
```

#### spark-070 (#70): Range condition

Pairs records meeting an inequality, often requiring extra filtering. *(p. 9)*

```python
df.join(rates,df.amt>=rates.floor)
```

### Interview Drills

- **`spark-07-q1` (p. 9):** Why did a left join inflate revenue?
  - **Answer:** A repeated dimension key produced several matches per payment. Check the right grain first.
- **`spark-07-q2` (p. 9):** How do you find unmatched payments?
  - **Answer:** Use a left anti join against the account keys. Audit null account IDs separately.

### Advanced Case: Broadcast memory amplification

- **Symptom:** A small compressed dimension causes executor memory failures.
- **Diagnostic Check:** Compare serialized file size, broadcast exchange size and overlap with concurrent joins.
- **Decision & Trade-off:** Project only required fields and drop a forced broadcast if the decoded build side exceeds safe memory.
- **Acceptance Test:** The largest realistic dimension runs without executor loss and produces identical key counts.

## spark-08 — Windows and sequencing

### Concepts

#### spark-071 (#71): Window partition

Restarts an analytic operation for each account. *(p. 10)*

```python
w=Window.partitionBy("acct").orderBy("id")
```

#### spark-072 (#72): Row number

Assigns a sequential position within the ordering. *(p. 10)*

```python
F.row_number().over(w)
```

#### spark-073 (#73): Rank

Ties share a position and leave gaps. *(p. 10)*

```python
F.rank().over(w)
```

#### spark-074 (#74): Dense rank

Ties share a position without leaving gaps. *(p. 10)*

```python
F.dense_rank().over(w)
```

#### spark-075 (#75): Lag

Retrieves a previous row without a self-join. *(p. 10)*

```python
F.lag("amt",1).over(w)
```

#### spark-076 (#76): Lead

Looks ahead by an ordered row offset. *(p. 10)*

```python
F.lead("amt").over(w)
```

#### spark-077 (#77): Rolling frame

Measures the current and two preceding rows. *(p. 10)*

```python
F.avg("amt").over(w.rowsBetween(-2,0))
```

#### spark-078 (#78): Value frame

Includes records within a numeric distance from the order key. *(p. 10)*

```python
F.sum("amt").over(w.rangeBetween(-5,0))
```

#### spark-079 (#79): Running balance

Accumulates values from the first row through the current row. *(p. 10)*

```python
F.sum("amt").over(w.rowsBetween(Window.unboundedPreceding,0))
```

#### spark-080 (#80): Quantile buckets

Divides ordered rows into roughly equal-sized groups. *(p. 10)*

```python
F.ntile(4).over(w)
```

### Interview Drills

- **`spark-08-q1` (p. 10):** How do you select one reproducible latest record?
  - **Answer:** Add a unique tie-breaker after descending timestamp and filter row_number to one.
- **`spark-08-q2` (p. 10):** When do ROWS and RANGE differ?
  - **Answer:** With tied order values, RANGE includes all peers. ROWS advances by physical position.

### Advanced Case: Tie-breaking across partitions

- **Symptom:** Latest-state results vary between identical jobs.
- **Diagnostic Check:** Randomly repartition records sharing timestamps and compare winning IDs.
- **Decision & Trade-off:** Order by source revision and immutable event ID. Treat conflicting identical revisions as a contract error.
- **Acceptance Test:** Changing partition counts never changes the winner.

## spark-09 — Nested data and functions

Projects: [`project-11`](../projects-and-labs.md#project-11)

### Concepts

#### spark-081 (#81): Struct construction

Groups named values inside one nested column. *(p. 11)*

```python
F.struct("id","amt")
```

#### spark-082 (#82): JSON decoding

Parses text into typed nested fields. *(p. 11)*

```python
F.from_json("raw","id INT, amt DOUBLE")
```

#### spark-083 (#83): JSON encoding

Serializes a complex value into a string. *(p. 11)*

```python
F.to_json(F.struct("id","amt"))
```

#### spark-084 (#84): Array creation

Packs compatible columns into an ordered collection. *(p. 11)*

```python
F.array("a","b")
```

#### spark-085 (#85): Explode

Expands one array into multiple rows. *(p. 11)*

```python
df.select(F.explode("items"))
```

#### spark-086 (#86): Outer expansion

Preserves parents even when their collection is empty. *(p. 11)*

```python
F.explode_outer("items")
```

#### spark-087 (#87): Array transform

Maps a column expression over every element. *(p. 11)*

```python
F.transform("items",lambda x:x+1)
```

#### spark-088 (#88): Array filter

Keeps selected elements inside each array. *(p. 11)*

```python
F.filter("items",lambda x:x>0)
```

#### spark-089 (#89): Map lookup

Retrieves a value by key from a map column. *(p. 11)*

```python
F.element_at("attrs",F.lit("sku"))
```

#### spark-090 (#90): Python UDF

Executes custom Python logic with serialization overhead. *(p. 11)*

```python
twice = F.udf(lambda x: 2*x if x is not None else None, "long")
```

### Interview Drills

- **`spark-09-q1` (p. 11):** Why did exploding a payload reduce the parent count?
  - **Answer:** Ordinary explode omits null and empty arrays. Use explode_outer to preserve their parents.
- **`spark-09-q2` (p. 11):** Can two arrays multiply an order?
  - **Answer:** Yes. Independent sequential explosions form every pair. Zip parallel arrays before expanding.

### Advanced Case: Nested array alignment

- **Symptom:** Two explosions multiply order quantities.
- **Diagnostic Check:** Compare item and price lengths for each parent and identify whether positions correspond.
- **Decision & Trade-off:** Zip aligned arrays before exploding. Quarantine unequal lengths instead of silently accepting missing prices.
- **Acceptance Test:** An order with two items and two prices produces two rows rather than four.

## spark-10 — Time and calendars

### Concepts

#### spark-091 (#91): Session zone

Controls rendering and timestamp interpretation. *(p. 12)*

```python
spark.conf.set("spark.sql.session.timeZone","UTC")
```

#### spark-092 (#92): Timestamp parse

Converts formatted text into a timestamp. *(p. 12)*

```python
F.to_timestamp("raw","yyyy-MM-dd HH:mm:ss")
```

#### spark-093 (#93): Calendar date

Discards time after conversion to the session zone. *(p. 12)*

```python
F.to_date("ts")
```

#### spark-094 (#94): Month bucket

Truncates timestamps to the start of the month. *(p. 12)*

```python
F.date_trunc("month","ts")
```

#### spark-095 (#95): Day difference

Counts calendar days between dates. *(p. 12)*

```python
F.datediff("end","start")
```

#### spark-096 (#96): Month arithmetic

Moves a date by calendar months. *(p. 12)*

```python
F.add_months("d",-1)
```

#### spark-097 (#97): End of month

Returns the last calendar day of a month. *(p. 12)*

```python
F.last_day("d")
```

#### spark-098 (#98): UTC conversion

Interprets local wall time in a named source zone. *(p. 12)*

```python
F.to_utc_timestamp("ts","Asia/Kolkata")
```

#### spark-099 (#99): Business time

Shifts a UTC value to local wall time for presentation. *(p. 12)*

```python
F.from_utc_timestamp("ts","Asia/Kolkata")
```

#### spark-100 (#100): Time bucket

Groups events into fixed-duration half-open windows. *(p. 12)*

```python
df.groupBy(F.window("ts","5 minutes")).count()
```

### Interview Drills

- **`spark-10-q1` (p. 12):** Why does a report change at midnight across clusters?
  - **Answer:** Set the session zone explicitly and distinguish business dates from UTC instants.
- **`spark-10-q2` (p. 12):** Why prefer half-open time intervals?
  - **Answer:** An event at exactly midnight belongs to only one daily batch.

### Advanced Case: Daylight saving boundaries

- **Symptom:** A regional report loses an hour of records.
- **Diagnostic Check:** Convert adjacent local midnights independently to UTC on transition days.
- **Decision & Trade-off:** Filter on half-open UTC instants computed from the business zone. Avoid assuming every local day lasts 24 hours.
- **Acceptance Test:** Spring and autumn tests cover every instant exactly once.

## spark-11 — Plans and optimization

Projects: [`project-07`](../projects-and-labs.md#project-07)

### Concepts

#### spark-101 (#101): Logical plan

Describes transformations before physical operator choice. *(p. 13)*

```python
df.explain("extended")
```

#### spark-102 (#102): Physical plan

Shows execution operators and scan details. *(p. 13)*

```python
df.explain("formatted")
```

#### spark-103 (#103): Cost estimates

Expose statistics that influence join selection. *(p. 13)*

```python
df.explain("cost")
```

#### spark-104 (#104): Code generation

Combines supported operators into generated JVM code. *(p. 13)*

```python
df.explain("codegen")
```

#### spark-105 (#105): Filter pushdown

Lets a compatible source evaluate a predicate early. *(p. 13)*

```python
spark.read.parquet(p).filter("id>5").explain()
```

#### spark-106 (#106): Projection pruning

Avoids scanning unused fields from columnar storage. *(p. 13)*

```python
spark.read.parquet(p).select("id").explain()
```

#### spark-107 (#107): Partition pruning

Excludes folders outside a partition predicate. *(p. 13)*

```python
df.filter("day='2025-01-01'").explain()
```

#### spark-108 (#108): Table statistics

Collect row and size estimates for optimization. *(p. 13)*

```sql
ANALYZE TABLE sales COMPUTE STATISTICS
```

#### spark-109 (#109): Column statistics

Describe distributions for selected fields. *(p. 13)*

```sql
ANALYZE TABLE sales COMPUTE STATISTICS FOR COLUMNS acct
```

#### spark-110 (#110): Join statistics

Missing estimates can prevent automatic broadcast selection. *(p. 13)*

```sql
DESCRIBE EXTENDED sales
```

### Interview Drills

- **`spark-11-q1` (p. 13):** Why is a filter still expensive after pushdown?
  - **Answer:** A pushed predicate can match every file. Inspect file pruning and bytes read.
- **`spark-11-q2` (p. 13):** How do you prove column pruning?
  - **Answer:** Inspect the scan read schema and compare input bytes for equally filtered queries.

### Advanced Case: Predicate placement

- **Symptom:** A date filter still opens every input directory.
- **Diagnostic Check:** Compare partition filters, pushed filters and actual files read for derived and direct predicates.
- **Decision & Trade-off:** Filter on the physical partition key plus exact event-time bounds. Account for records stored by ingestion day.
- **Acceptance Test:** The filtered count matches a full scan and fewer files open.

## spark-12 — Shuffle and adaptive execution

Projects: [`project-03`](../projects-and-labs.md#project-03)

### Concepts

#### spark-111 (#111): Shuffle width

Sets the starting number of SQL shuffle partitions. *(p. 14)*

```python
spark.conf.get("spark.sql.shuffle.partitions")
```

#### spark-112 (#112): Key repartition

Places equivalent keys together through a shuffle. *(p. 14)*

```python
df.repartition(32,"acct")
```

#### spark-113 (#113): Range repartition

Uses sampled bounds to group adjacent values. *(p. 14)*

```python
df.repartitionByRange(8,"amt")
```

#### spark-114 (#114): Narrow coalesce

Reduces partitions without fully redistributing data. *(p. 14)*

```python
df.coalesce(4)
```

#### spark-115 (#115): Local ordering

Sorts within each partition only. *(p. 14)*

```python
df.sortWithinPartitions("id")
```

#### spark-116 (#116): Adaptive execution

Revises physical decisions using runtime statistics. *(p. 14)*

```python
spark.conf.get("spark.sql.adaptive.enabled")
```

#### spark-117 (#117): Adaptive coalescing

Combines small shuffle partitions at runtime. *(p. 14)*

```python
spark.conf.get("spark.sql.adaptive.coalescePartitions.enabled")
```

#### spark-118 (#118): Skew join handling

Splits eligible oversized join partitions. *(p. 14)*

```python
spark.conf.get("spark.sql.adaptive.skewJoin.enabled")
```

#### spark-119 (#119): Salting

Distributes hot keys over deterministic subkeys before a second reduction. *(p. 14)*

```python
df.withColumn("salt",F.pmod(F.hash("id"), F.lit(8)))
```

#### spark-120 (#120): Partition census

Reveals imbalanced row counts by current partition. *(p. 14)*

```python
df.groupBy(F.spark_partition_id()).count()
```

### Interview Drills

- **`spark-12-q1` (p. 14):** What distinguishes skew from too few partitions?
  - **Answer:** Compare maximum task bytes with median bytes. A few extreme outliers suggest skew.
- **`spark-12-q2` (p. 14):** Can salting change the result?
  - **Answer:** Combine partial sums and counts before averaging. A plain average of partial averages misweights buckets.

### Advanced Case: Two-stage salted reduction

- **Symptom:** One hot customer dominates the final stage.
- **Diagnostic Check:** Compare maximum and median task input and identify the hottest key's share.
- **Decision & Trade-off:** Salt only hot keys with a stable event hash, aggregate partial sums and counts, then merge by key. Extra shuffle costs matter.
- **Acceptance Test:** The hottest task shrinks and totals remain identical across salt widths.

## spark-13 — Memory and persistence

### Concepts

#### spark-121 (#121): Cache registration

Marks intermediate results for reuse after an action. *(p. 15)*

```python
q=df.cache()
```

#### spark-122 (#122): Materialization

A full action populates cached partitions. *(p. 15)*

```python
q.count()
```

#### spark-123 (#123): Storage level

Describes memory, disk and serialization choices. *(p. 15)*

```python
q.storageLevel
```

#### spark-124 (#124): Disk persistence

Trades local disk traffic for less memory use. *(p. 15)*

```python
df.persist(StorageLevel.DISK_ONLY)
```

#### spark-125 (#125): Unpersist

Releases cached blocks when reuse ends. *(p. 15)*

```python
q.unpersist(blocking=True)
```

#### spark-126 (#126): Lineage checkpoint

Cuts long plans by writing a durable snapshot to a configured location. *(p. 15)*

```python
df.checkpoint(eager=True)
```

#### spark-127 (#127): Local checkpoint

Truncates lineage using executor storage with weaker recovery. *(p. 15)*

```python
df.localCheckpoint()
```

#### spark-128 (#128): Iterator consumption

Streams partitions to the driver rather than collecting everything. *(p. 15)*

```python
df.toLocalIterator()
```

#### spark-129 (#129): Grouped memory risk

Collecting every value in a hot group can exhaust memory. *(p. 15)*

```python
df.groupBy("acct").agg(F.collect_list("id"))
```

#### spark-130 (#130): Approximate quantiles

Trade rank accuracy for lower computation cost. *(p. 15)*

```python
df.approxQuantile("amt",[0.5,0.99],0.01)
```

### Interview Drills

- **`spark-13-q1` (p. 15):** Why did caching slow the job?
  - **Answer:** Materialization and eviction cost more than one recomputation. Cache only reused work.
- **`spark-13-q2` (p. 15):** Would more executor memory fix driver OOM?
  - **Answer:** No. Bound the returned rows and move aggregation or writing to executors.

### Advanced Case: Unbounded per-key state

- **Symptom:** One aggregation fails after a single customer's history grows.
- **Diagnostic Check:** Measure the largest group and inspect collect_list or grouped Python operations.
- **Decision & Trade-off:** Use a bounded top-k or incremental aggregate if the business requirement allows. Persist detailed history outside the grouped result.
- **Acceptance Test:** Peak memory stays bounded as one key grows tenfold.

## spark-14 — Delta transactions

Projects: [`project-12`](../projects-and-labs.md#project-12)

### Concepts

#### spark-131 (#131): Delta table

A transaction log tracks committed sets of data files. *(p. 16)*

```sql
CREATE TABLE t(id BIGINT,v INT) USING DELTA
```

#### spark-132 (#132): Append

Adds records in a new committed version. *(p. 16)*

```sql
INSERT INTO t VALUES (1,4)
```

#### spark-133 (#133): Snapshot read

Reads a consistent table state for one query. *(p. 16)*

```sql
SELECT * FROM t
```

#### spark-134 (#134): Version travel

Reads a specific historical commit while retained. *(p. 16)*

```sql
SELECT * FROM t VERSION AS OF 1
```

#### spark-135 (#135): Commit history

Lists operations and their versions. *(p. 16)*

```sql
DESCRIBE HISTORY t
```

#### spark-136 (#136): Physical detail

Exposes file counts, size and partition columns. *(p. 16)*

```sql
DESCRIBE DETAIL t
```

#### spark-137 (#137): Row update

Changes selected rows as a transactional operation. *(p. 16)*

```sql
UPDATE t SET v=v+1 WHERE id=1
```

#### spark-138 (#138): Predicate deletion

Removes matching rows from the current snapshot. *(p. 16)*

```sql
DELETE FROM t WHERE v<0
```

#### spark-139 (#139): Restore

Creates a new commit representing a previous snapshot. *(p. 16)*

```sql
RESTORE TABLE t TO VERSION AS OF 1
```

#### spark-140 (#140): Vacuum preview

Lists obsolete files eligible for removal without deleting them. *(p. 16)*

```sql
VACUUM t DRY RUN
```

### Interview Drills

- **`spark-14-q1` (p. 16):** Why can an old version become unreadable?
  - **Answer:** A remaining log entry cannot restore data files already removed by retention cleanup.
- **`spark-14-q2` (p. 16):** Can you treat time travel as backup?
  - **Answer:** No. Cleanup and loss of the underlying storage can remove old versions.

### Advanced Case: Concurrent Delta updates

- **Symptom:** Two jobs repeatedly conflict while editing different business dates.
- **Diagnostic Check:** Capture read predicates and overlapping file sets for both transactions.
- **Decision & Trade-off:** Constrain target scope to valid date ranges and retry only after rereading current state. Do not assume file boundaries follow keys.
- **Acceptance Test:** Parallel jobs yield the same final table as a valid serial ordering.

## spark-15 — Delta layout and changes

Projects: [`project-01`](../projects-and-labs.md#project-01), [`project-06`](../projects-and-labs.md#project-06) · Verified Labs: [`lab-04`](../projects-and-labs.md#lab-04)

### Concepts

#### spark-141 (#141): Merge key

Defines target identity for an upsert. *(p. 17)*

```sql
MERGE INTO t a USING src b ON a.id=b.id WHEN MATCHED THEN UPDATE SET *
```

#### spark-142 (#142): Insert branch

Adds source keys absent from the target. *(p. 17)*

```sql
WHEN NOT MATCHED THEN INSERT *
```

#### spark-143 (#143): Source deduplication

Selects the newest change per key before merging. *(p. 17)*

```sql
QUALIFY row_number() OVER(PARTITION BY id ORDER BY rev DESC,eid DESC)=1
```

#### spark-144 (#144): Schema evolution

Allows additional fields during an approved append. *(p. 17)*

```python
df.write.option("mergeSchema","true").mode("append").saveAsTable("t")
```

#### spark-145 (#145): Change feed

Records change events after enablement. *(p. 17)*

```sql
ALTER TABLE t SET TBLPROPERTIES ('delta.enableChangeDataFeed'='true')
```

#### spark-146 (#146): Change reader

Reads insert, delete and update images from a retained start version. *(p. 17)*

```sql
SELECT * FROM table_changes('t',5)
```

#### spark-147 (#147): File compaction

Rewrites small files into larger units. *(p. 17)*

```sql
OPTIMIZE t
```

#### spark-148 (#148): Z-order

Co-locates related values to improve selective file skipping. *(p. 17)*

```sql
OPTIMIZE t ZORDER BY (id)
```

#### spark-149 (#149): Liquid clustering

Organizes a compatible table by evolving clustering keys. *(p. 17)*

```sql
CREATE TABLE lc(id BIGINT) USING DELTA CLUSTER BY (id)
```

#### spark-150 (#150): Check constraint

Rejects writes that violate a row-level condition. *(p. 17)*

```sql
ALTER TABLE t ADD CONSTRAINT pos CHECK(v>=0)
```

### Interview Drills

- **`spark-15-q1` (p. 17):** Why does MERGE fail with duplicate updates?
  - **Answer:** Several source records target the same row. Rank by revision and stable event ID first.
- **`spark-15-q2` (p. 17):** Is compaction enough to improve selective reads?
  - **Answer:** It reduces file overhead. Clustering and selective predicates determine how much data a query skips.

### Advanced Case: Delete resurrection

- **Symptom:** An older insert arrives after a newer delete and recreates a record.
- **Diagnostic Check:** Replay delete revision 8 followed by update revision 7 against an empty current table.
- **Decision & Trade-off:** Retain the latest tombstone revision through the lateness horizon. Apply only newer versions.
- **Acceptance Test:** Revision 7 stays deleted and a legitimate revision 9 can restore the entity.

## spark-16 — Structured Streaming

Projects: [`project-02`](../projects-and-labs.md#project-02)

### Concepts

#### spark-151 (#151): Streaming source

Represents continuously arriving Delta rows. *(p. 18)*

```python
s=spark.readStream.table("events")
```

#### spark-152 (#152): Stream flag

Indicates a streaming logical source. *(p. 18)*

```python
s.isStreaming
```

#### spark-153 (#153): Watermark

Bounds late state using observed event-time progress. *(p. 18)*

```python
s.withWatermark("ts","15 minutes")
```

#### spark-154 (#154): Windowed state

Maintains aggregates by event-time interval. *(p. 18)*

```python
s.groupBy(F.window("ts","1 hour")).count()
```

#### spark-155 (#155): Stream writer

Configures an incremental sink. *(p. 18)*

```python
w=s.writeStream.format("delta")
```

#### spark-156 (#156): Checkpoint path

Persists offsets, commits and applicable state. *(p. 18)*

```python
w.option("checkpointLocation",cp)
```

#### spark-157 (#157): Append mode

Publishes new final rows where supported. *(p. 18)*

```python
w.outputMode("append")
```

#### spark-158 (#158): Available now

Processes available backlog in batches then terminates. *(p. 18)*

```python
w.trigger(availableNow=True)
```

#### spark-159 (#159): Microbatch callback

Runs custom sink logic that must tolerate batch retries. *(p. 18)*

```python
w.foreachBatch(lambda frame,i: save(frame,i))
```

#### spark-160 (#160): Progress report

Exposes throughput, lag indicators and state metrics. *(p. 18)*

```python
query.lastProgress
```

### Interview Drills

- **`spark-16-q1` (p. 18):** Can a checkpoint be shared by independent streams?
  - **Answer:** No. Each query needs its own progress and state directory.
- **`spark-16-q2` (p. 18):** Does foreachBatch guarantee one external effect?
  - **Answer:** A retry can repeat the callback. Persist a batch or event identity with the external write.

### Advanced Case: Stream-stream state growth

- **Symptom:** An event join retains old keys indefinitely.
- **Diagnostic Check:** Track state rows and event-time progress on both inputs, including the slower source.
- **Decision & Trade-off:** Add meaningful time bounds to the join and watermarks to both streams. Explicitly budget for late-event loss.
- **Acceptance Test:** State stops growing with historical age after both inputs progress, and boundary fixtures match policy.

## spark-17 — Auto Loader and replay

Projects: [`project-02`](../projects-and-labs.md#project-02), [`project-06`](../projects-and-labs.md#project-06)

### Concepts

#### spark-161 (#161): File discovery

Auto Loader incrementally tracks arriving objects. *(p. 19)*

```python
r=spark.readStream.format("cloudFiles")
```

#### spark-162 (#162): Input encoding

Specifies the parser used for discovered files. *(p. 19)*

```python
r.option("cloudFiles.format","json")
```

#### spark-163 (#163): Schema history

Persists inferred and evolving source schemas. *(p. 19)*

```python
r.option("cloudFiles.schemaLocation", schemas)
```

#### spark-164 (#164): Type hint

Guides inference for a known column. *(p. 19)*

```python
r.option("cloudFiles.schemaHints","id STRING")
```

#### spark-165 (#165): Rescue mode

Routes new fields into rescued payload instead of expanding schema. *(p. 19)*

```python
r.option("cloudFiles.schemaEvolutionMode","rescue")
```

#### spark-166 (#166): Rescue column

Names the field holding unexpected input. *(p. 19)*

```python
r.option("rescuedDataColumn","_bad")
```

#### spark-167 (#167): Batch file cap

Bounds files processed per microbatch. *(p. 19)*

```python
r.option("cloudFiles.maxFilesPerTrigger", 100)
```

#### spark-168 (#168): Initial backlog

Controls whether existing objects enter a fresh stream. *(p. 19)*

```python
r.option("cloudFiles.includeExistingFiles",True)
```

#### spark-169 (#169): Landing source

Creates the streaming DataFrame for a directory. *(p. 19)*

```python
incoming=r.load(path)
```

#### spark-170 (#170): Quarantine

Isolates rows needing schema review. *(p. 19)*

```python
incoming.filter("_bad IS NOT NULL")
```

### Interview Drills

- **`spark-17-q1` (p. 19):** How do you handle an unexpected source column?
  - **Answer:** Inspect rescued data, apply the contract policy and replay retained records with stable keys.
- **`spark-17-q2` (p. 19):** What if a source changes data type?
  - **Answer:** Inspect the rescue column, version the contract and test replay on a retained sample.

### Advanced Case: Backfill versus live discovery

- **Symptom:** A historical replay and the live feed write overlapping rows.
- **Diagnostic Check:** Compare source version and event IDs across feed manifests.
- **Decision & Trade-off:** Use isolated checkpoints and a shared idempotent reconciliation rule. Preserve the live checkpoint during backfill.
- **Acceptance Test:** Replaying the overlap changes no final business totals.

## spark-18 — Unity Catalog

Projects: [`project-05`](../projects-and-labs.md#project-05)

### Concepts

#### spark-171 (#171): Catalog context

Top-level namespace for governed assets. *(p. 20)*

```sql
SELECT current_catalog()
```

#### spark-172 (#172): Schema context

Groups objects inside the catalog. *(p. 20)*

```sql
SELECT current_schema()
```

#### spark-173 (#173): Active principal

Identifies the effective querying identity. *(p. 20)*

```sql
SELECT current_user()
```

#### spark-174 (#174): Three-part name

Resolves a table explicitly across namespaces. *(p. 20)*

```sql
SELECT * FROM main.lab.pay
```

#### spark-175 (#175): Catalog use

Allows traversal of a catalog. *(p. 20)*

```sql
GRANT USE CATALOG ON CATALOG main TO analysts
```

#### spark-176 (#176): Schema use

Permits resolution in a specific schema. *(p. 20)*

```sql
GRANT USE SCHEMA ON SCHEMA main.lab TO analysts
```

#### spark-177 (#177): Read grant

Allows queries against the named object. *(p. 20)*

```sql
GRANT SELECT ON TABLE main.lab.pay TO analysts
```

#### spark-178 (#178): Grant inspection

Lists visible object privileges. *(p. 20)*

```sql
SHOW GRANTS ON TABLE main.lab.pay
```

#### spark-179 (#179): Volume

Governed storage for non-tabular files. *(p. 20)*

```sql
CREATE VOLUME main.lab.docs
```

#### spark-180 (#180): Inventory

Metadata views list objects visible to the caller. *(p. 20)*

```sql
SELECT table_name FROM main.information_schema.tables
```

### Interview Drills

- **`spark-18-q1` (p. 20):** Why can SELECT still fail after a table grant?
  - **Answer:** Verify parent catalog and schema usage rights and the active identity.
- **`spark-18-q2` (p. 20):** Does a volume grant imply table access?
  - **Answer:** Files and registered tables have separate privilege checks. Test each path with the actual caller.

### Advanced Case: Privilege inheritance

- **Symptom:** A reader unexpectedly sees a sensitive schema.
- **Diagnostic Check:** Trace group memberships and grants at catalog, schema, table and view level.
- **Decision & Trade-off:** Narrow broad inherited rights at the granting scope and expose a reviewed projection.
- **Acceptance Test:** Test with an allowed analyst, an unrelated group and the job identity.

## spark-19 — Jobs and delivery

### Concepts

#### spark-181 (#181): Widget input

Defines an external notebook parameter. *(p. 21)*

```python
dbutils.widgets.text("day","2025-01-01")
```

#### spark-182 (#182): Parameter read

Fetches a string supplied at execution. *(p. 21)*

```python
day=dbutils.widgets.get("day")
```

#### spark-183 (#183): Secret reference

Retrieves protected material without hardcoding it. *(p. 21)*

```python
token=dbutils.secrets.get("lab","api")
```

#### spark-184 (#184): Task output

Shares a small JSON-compatible result across job tasks. *(p. 21)*

```python
dbutils.jobs.taskValues.set(key="n", value=3)
```

#### spark-185 (#185): Task input

Reads a value published by an upstream job task. *(p. 21)*

```python
dbutils.jobs.taskValues.get(taskKey="load",key="n")
```

#### spark-186 (#186): Notebook invocation

Calls a child with a timeout and arguments. *(p. 21)*

```python
dbutils.notebook.run("child",300,{"day": day})
```

#### spark-187 (#187): Return value

Ends a notebook with a string result. *(p. 21)*

```python
dbutils.notebook.exit("ok")
```

#### spark-188 (#188): Bundle validation

Checks deployment configuration before publishing. *(p. 21)*

```bash
databricks bundle validate -t dev
```

#### spark-189 (#189): Development release

Deploys resources to an isolated target. *(p. 21)*

```bash
databricks bundle deploy -t dev
```

#### spark-190 (#190): Job invocation

Starts the configured workflow resource. *(p. 21)*

```bash
databricks bundle run -t dev ingest
```

### Interview Drills

- **`spark-19-q1` (p. 21):** A repaired task rewrites a batch. How do you avoid duplication?
  - **Answer:** Use a stable logical batch key and transactional merge instead of an unconditional append.
- **`spark-19-q2` (p. 21):** What should pass between job tasks?
  - **Answer:** Pass a version, location and row count. Keep large results in durable tables or files.

### Advanced Case: Repairing jobs safely

- **Symptom:** A repaired downstream task reads today's table instead of the original batch.
- **Diagnostic Check:** Compare the input table version recorded by each task attempt.
- **Decision & Trade-off:** Pass an immutable manifest with snapshot versions and parameter values. Rebuild upstream if the snapshot has expired.
- **Acceptance Test:** A repair with unchanged inputs produces the same output digest.

## spark-20 — Reliability and cost

### Concepts

#### spark-191 (#191): Quality assertion

Fails a test when required keys are missing. *(p. 22)*

```python
assert not df.filter("id IS NULL").take(1)
```

#### spark-192 (#192): Schema test

Verifies contract field order and names. *(p. 22)*

```python
assert df.columns==["id","acct","amt"]
```

#### spark-193 (#193): Multiset difference

Preserves duplicates when comparing outputs by position. *(p. 22)*

```python
actual.exceptAll(expected)
```

#### spark-194 (#194): Deterministic sample

Uses a stable key hash for repeatable cohorts. *(p. 22)*

```python
df.filter("pmod(hash(id),100)=0")
```

#### spark-195 (#195): Targeted overwrite

Replaces a validated predicate range in Delta. *(p. 22)*

```python
df.write.mode("overwrite").option("replaceWhere",pred).saveAsTable("t")
```

#### spark-196 (#196): Commit metrics

Expose operation-specific counts for reconciliation. *(p. 22)*

```sql
DESCRIBE HISTORY t LIMIT 1
```

#### spark-197 (#197): Usage units

Aggregate metered units by SKU before pricing. *(p. 22)*

```sql
SELECT sku_name,sum(usage_quantity) FROM system.billing.usage GROUP BY sku_name
```

#### spark-198 (#198): Streaming backlog

Progress details reveal source-specific outstanding work. *(p. 22)*

```python
query.lastProgress["sources"]
```

#### spark-199 (#199): Stream failure

Retrieves a recorded query exception after termination. *(p. 22)*

```python
query.exception()
```

#### spark-200 (#200): Controlled shutdown

Stops an active query before compatible restart. *(p. 22)*

```python
query.stop()
```

### Interview Drills

- **`spark-20-q1` (p. 22):** A larger cluster costs more but barely helps. Why?
  - **Answer:** Check the critical stage for serial work, throttled storage, skew and driver-side operations.
- **`spark-20-q2` (p. 22):** How do you compare compute choices fairly?
  - **Answer:** Use the same snapshot, concurrency and cache state. Compare cost per valid batch as well as duration.

### Advanced Case: Cost per accepted event

- **Symptom:** A faster cluster costs more while rejects increase.
- **Diagnostic Check:** Compare compute and infrastructure spend against unique validated events, including retries.
- **Decision & Trade-off:** Tune file layout and skew before resizing. Compare clusters on the same snapshot and quality gates.
- **Acceptance Test:** Choose the lowest cost per accepted event that still meets p95 completion and quality targets.
