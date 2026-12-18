# Why did a successful settlement job overstate payments by 90%?

**Heavy Spark workloads** · [Create and size a cluster](../heavy-spark/README.md) · [Optimize and maintain production jobs](../heavy-spark/operations.md) · [Sizing calculator](../heavy-spark/size.py)

[PySpark](../../../pyspark/README.md) · [Databricks](../../README.md) · [78 video exercises](sources.md) · [Banking risk project](../banking-risk/README.md)

The processor reports 100,000 payments of 100 cents each. The regional dashboard reports 19,000,000 cents. One reducer runs long. A retry is due before the reporting deadline. **Which problem do you fix first?**

Start with the payment grain. A faster join can return the same wrong number. Work through [grain](#grain), [Spark](#spark), [Delta](#delta), [recovery](#recovery) and [cost](#cost). Each section ends with a decision you can defend in an interview.

## Run the case

From this directory, run `python3 verify.py` for the independent reference model. For distributed execution use a Python environment with Java 17 and the [handbook's Spark dependencies](../../../pyspark/requirements-spark.txt), then run `python3 settlement.py`. Use a fresh process with assertions enabled. The local script creates its own session. For the separate Delta exercise, run [replay.sql](replay.sql) statement by statement in a disposable Databricks schema.

| Check | Expected evidence |
|---|---|
| [Reference model](verify.py) | 19,000,000 becomes 10,000,000 cents. Both conflict cases are rejected. |
| [Spark experiment](settlement.py) | Three equal bucket summaries, formatted plans and two eight-partition histograms |
| [Delta exercise](replay.sql) | One live payment of 125 cents and one retained deletion after replay |

The Delta fixture uses two keys to isolate ordering. Timings from this small local case cannot size a production cluster.

## Grain

A payment is one immutable event here. Region is a property of the merchant **at payment time**. Merchant zero has 90,000 payments and two successive regions. Other merchants deliberately lack history. An equality-only left join emits 90,000 × 2 + 10,000 rows. DISTINCT retains both region labels. Dropping duplicates by payment ID can silently choose the wrong region.

```sql
SELECT p.id, p.cents, h.region
FROM payments p LEFT JOIN history h
  ON p.merchant = h.merchant
 AND p.day_no >= h.valid_from
 AND p.day_no < h.valid_to
```

A day-two payment belongs to B alone. Moving the range test to WHERE discards unmatched facts. In a real timestamp model, normalize time zones and explicitly handle an open end. A half-open interval solves adjacent boundaries. Overlaps still multiply money.

```sql
-- Find nested overlaps too. LAG(valid_to) alone can miss them.
WITH checked AS (
  SELECT *, max(coalesce(valid_to, 2147483647)) OVER (
    PARTITION BY merchant ORDER BY valid_from, valid_to
    ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
  ) AS prior_end FROM history
)
SELECT * FROM checked
WHERE valid_from IS NULL OR valid_to <= valid_from OR valid_from < prior_end
```

This diagnostic uses integer days. Reject null keys separately. Reconcile input and output by currency and settlement date, count matches per payment, and use anti joins in both directions against an independent source manifest. Equal sums can conceal an omitted payment offset by a duplicate. Keep 1,000,000 unknown cents visible and hold regional publication if the contract requires full attribution.

**Decision.** A current-region report would instead join one current record per merchant. Changing that definition requires a metric owner and a restatement policy.

## Spark

[Plan notebook](../../../pyspark/experiments/spark/2_reading_query_plans.ipynb) · [Skew runbook](../../../pyspark/reference/runbooks/03_data_skew_and_two_phase_salting.md) · [Apache Spark tuning](https://spark.apache.org/docs/latest/sql-performance-tuning.html)

Follow the action in the script. Spark resolves expressions against the input schema, optimizes projections and filters, then chooses physical operators. File listing or schema inference can happen before an action. Our range fixture has no file scan, so use an actual table when testing pruning.

```mermaid
flowchart TD
    P[Payments] --> E[Exchange by merchant]
    H[History] --> F[Exchange by merchant]
    E --> J[Sort and merge]
    F --> J
    J --> A[Partial sums by region]
    A --> R[Exchange by region]
    R --> T[Final sums]
```

The diagram predicts the forced merge baseline. Read the actual plan bottom-up. The equality key permits a hash or sort join while the interval is a residual condition. Partial aggregation shrinks the second shuffle. A window retaining every payment would have a different memory profile.

| Trial | Inspect after collect | What could invalidate the choice? |
|---|---|---|
| Merge hint, adaptive off | Exchanges and sorts feeding SortMergeJoin | One merchant concentrates at least 90% of facts in one reducer |
| Broadcast hint | BroadcastExchange on history and BroadcastHashJoin, then the region exchange | The expanded build relation must fit on the driver and each participating executor |
| Adaptive on | Compare initial and final plans for a changed join or coalesced reads | A conversion can occur after shuffle writes. Small test data may trigger no skew splitting |

Adaptive query execution (AQE) uses runtime stage statistics. For eligible skew joins a partition must exceed both a multiple of the median **and** an absolute byte threshold. A 90% row share alone proves neither. Check the final plan and bytes. Compare max and median task duration, shuffle read, records, spill and garbage collection in the same stage. If all tasks spill, investigate partition size and concurrent memory pressure. If only one task stalls with ordinary input, inspect host and fetch delays before changing keys.

The last two histograms isolate partitioning. More hash buckets still send equal keys together. A deterministic salt spreads hot payments, but the histogram alone does no join. For a salted join replicate only the hot merchant's applicable history across salt values, assign each fact exactly one salt, join on both keys and retain the interval condition. Verify one match per covered ID. For aggregations combine sums and counts separately before dividing. Averaging partial averages biases unequal groups.

**Decision.** Broadcast the tiny history in this fixture. Reconsider after growth using measured build size. Never collect the fact table to diagnose executor pressure. See [driver and executor triage](../../../pyspark/reference/runbooks/01_driver_and_executor_oom_triage.md).

## Delta

[MERGE semantics](https://docs.databricks.com/aws/en/delta/merge) · [History and retention](https://docs.databricks.com/aws/en/delta/history) · [Liquid clustering](https://docs.databricks.com/aws/en/delta/clustering)

A reader reconstructs a version from a transaction log checkpoint and subsequent commits, or from the log alone. If version 8 references A and B, and version 9 removes B and adds C, version 9 reads A and C. Listing all three files bypasses snapshot semantics. Deletion vectors can suppress rows inside active files. Historical reads need reconstructible metadata and the referenced data. A history entry alone does not prove recoverability.

Run the SQL fixture. Compare target contents after each step, even if history contains additional operations.

| Input | Required behavior | Failure prevented |
|---|---|---|
| Two identical sequence-2 events | Collapse after checking payload equality | Duplicate insertion on a new key |
| Same sequence, different cents | Stop before MERGE | Arbitrary tie breaking |
| Replay after a successful commit | Update only when incoming sequence is greater | Double application |
| Sequence 1 after a sequence-2 deletion | Keep sequence 2 as a tombstone | Resurrecting a deleted payment |

The sequence must be source-authoritative per key. This example assumes full after-images. For partial patches, folding only the last event may lose earlier fields. The check sees the batch and current target, so auditing conflicts with superseded sequences requires durable event history. Serialize writers for this exercise. A precheck and a later write are separate statements. On a conflict, reread the target and reevaluate invariants before retrying. [Concurrency runbook](../../reference/runbooks/02_delta_concurrent_modification_conflicts.md)

**Layout experiment.** Copy the same representative snapshot into two scratch tables. Keep one baseline and cluster the other by the frequent selective predicate. Materialize the new layout with OPTIMIZE where supported. Compare files and bytes read, rewrite cost and p95 across point lookups, date ranges and full scans. Hold cache conditions constant. Compaction reduces file-open work. Clustering helps when file ranges exclude data. Avoid combining liquid clustering with ZORDER or static partitioning on the same table.

**Decision.** A target date restriction in MERGE can misclassify an older existing payment as new. Add a pruning predicate only if it preserves every possible match, including corrections. Measure target scan bytes separately from rows updated.

## Recovery

[Auto Loader](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/) · [Streaming state](../../../pyspark/reference/runbooks/04_streaming_state_store_and_watermark_drops.md) · [Unity Catalog privileges](https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/)

```mermaid
flowchart TD
    I[Immutable files] --> B[Bronze events]
    B --> V{Valid sequence?}
    V -->|Conflict| Q[Quarantine]
    V -->|Valid| S[Silver payment state]
    S --> G[Gold regional totals]
    M[Source manifest] --> C{Reconciled?}
    G --> C
    C -->|Yes| P[Publish version]
    C -->|No| H[Hold release]
```

1. For modest periodic file loads, evaluate COPY INTO. For growing file discovery and incremental streaming, evaluate Auto Loader. Keep a durable checkpoint per query and record schema evolution separately. File tracking cannot detect the same payment under a new path.
2. A streaming checkpoint stores progress and state needed to resume. A Delta log checkpoint accelerates snapshot reconstruction. An event-time watermark governs late-data handling for supported stateful operators. None replaces a source sequence. AvailableNow processes a bounded backlog, potentially in several batches.
3. Inject a failure after the sink commits but before the callback returns. A retried foreachBatch can see the same input. Apply the sequence guard in the SQL lab. For two sinks, track completion per sink and reconcile both before publishing. Do not assume one transaction spans independent writes.
4. For a parser bug on days 12–14, pin bronze versions, replay into isolation and compare affected IDs. Recompute later states for those IDs and both old and new regional aggregates. Validate totals against the manifest before switching consumers. Keep the prior result accessible until sign-off.
5. Inspect [pipeline definitions](../../resources/dlt_pipelines.yml) for table dependencies and [job definitions](../../resources/jobs.yml) for explicit sequencing. Use a declarative dependency graph for derived tables and job tasks for external checks or conditional recovery. Review target, run identity, resource removals and checkpoint paths in the [bundle](../../databricks.yml) before deployment.

**Decision.** Reproduce a read failure as the job principal. Check USE CATALOG, USE SCHEMA and SELECT on the resolved object, including inherited grants. Distinguish a governed table read from direct storage access. Managed and external tables have different file lifecycle ownership. Record who can restore the files before promising a recovery interval.

## Cost

[Photon execution](https://docs.databricks.com/aws/en/compute/photon) · [Warehouse queueing](../../reference/runbooks/05_serverless_sql_warehouse_queueing_and_spill_tuning.md)

Assume 96 equal tasks lasting 20 seconds, one CPU per task and no overhead. At 32 slots the stage needs three waves or 60 seconds. At 64 it needs two or 40 seconds. If one task instead takes 180 seconds, even 96 slots cannot get below 180 seconds without changing the work. Peak task memory depends on decoded rows, hash tables, sorts, native allocations and Python workers. Dividing node RAM by cores gives only a rough ceiling.

For a controlled experiment, pin input versions and runtime, alternate variants, separate warm and cold runs, and record queue, startup and execution time. Compare SQL and PySpark built-ins using physical plans. Replace one Python UDF with a semantically equivalent built-in, test nulls and rounding, then inspect Photon coverage and conversion boundaries. Check serverless compatibility before assuming access to classic Spark settings.

| Illustrative daily workload | Billed cost including failures | Reconciled deliveries | Cost per delivery |
|---|---:|---:|---:|
| A | 120 | 24 | 5 |
| B | 108 | 18 | 6 |

Use consistent currency and include applicable infrastructure, platform, retry and maintenance costs without double counting bundled charges. Reject B if all 24 deliveries are required. Report missed deadlines separately from mean cost.

**Interview close.** Give the original symptom, the invariant you protected, the plan evidence, the cheaper alternative you rejected and the trigger for rollback. For this case, hold publication on unmatched regions, fix temporal cardinality, test a broadcast, prove retry safety and only then compare compute. Record actual observed figures separately from these teaching examples.
