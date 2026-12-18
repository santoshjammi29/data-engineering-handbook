# 06. Symptom-to-Fix Diagnostic Field Guide & Worked Labs

> **Navigation:** [← 05. 57 Shorts Compendium](05_shorts_mental_models_and_traps.md) · [Knowledge Base Home](README.md)

![Spark Symptom-to-Fix Triage Map](../../assets/whiteboards/spark_symptom_to_fix_triage_map.webp)

---

## 1. The 16 Production Symptoms (Evidence → Fix → Math → Verify)

Always follow the incident note template: **Symptom → Affected Run → Last Good Run → Slow Stage → Evidence → One Change → Result → Reconciliation → Rollback Decision**.

| # | Symptom You See | 1. Confirm Cause (Evidence) | 2. Targeted Fix | 3. Back-of-Envelope Math | 4. Verify Result |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **01** | **Cluster takes ages to start** (`18m` wait, `4m` Spark) | Compare run submission vs. Stage 1 timestamp; check concurrency limits, regional VM capacity, init scripts. | Stagger schedules, switch VM family, or move to Serverless. | Halving `4m` Spark saves `2m`; cutting `10m` startup saves `5×` as much. | Track submission-to-first-task separately over cold runs + warm pool cost. |
| **02** | **1 task runs while workers sit idle** | Open scan stage; compare task count vs. slots; check codec (`.gzip`) and source file count. | Deliver splittable Parquet/split files upstream; `repartition()` only speeds *later* stages. | `1 / 16` slots = **`6.25%`** utilization. | Check scan tasks vs. downstream tasks + reconcile total record counts. |
| **03** | **1 task never seems to finish** | Sort running + finished tasks by duration **and** shuffle read; inspect frequent/null keys. | Enable AQE skew join, broadcast small side, isolate nulls, or 2-phase salt (never salt ordered windows!). | `13 GB` vs. `1 GB` median = **`13×`** skew. | Compare max/median read, tail duration, and business totals. |
| **04** | **Every reducer spills to disk** | Inspect shuffle read, spill bytes, and local disk pressure across *all* tasks (not one outlier). | Filter/project early; raise shuffle partitions (trial `250 MB/task`); compare more RAM/core. | `800 GB / 200 = 4 GB`; `800 GB / 3,200 = 250 MB` (`16` waves on `200` slots). | Compare spill bytes, scheduler overhead, and wall time. |
| **05** | **Driver crashes on `collect()` / `toPandas()`** | Check driver logs, `maxResultSize` guard vs. actual heap OOM, and confirm executors finished. | Aggregate in Spark; `.limit(n)` for previews; write distributed tables for exports. | `40M rows × 250 B = 10 GB` (+ Python overhead) vs. `20` summary rows = `5 KB`. | Track driver peak RAM and confirm full dataset stays in storage. |
| **06** | **Executor disappears during a join** | Read executor exit reason (OOM vs. lost VM vs. disk); inspect join type, broadcast size, output expansion. | Remove unsafe `broadcast()` hint; project unused columns; test shuffle join; check fan-out. | `2 GiB` in-memory × `12` executors = `24 GiB` replicated (+ per-executor headroom). | Confirm final join operator, worker peak RAM, zero retries, matching totals. |
| **07** | **A join moves too much data** | Inspect physical join and `Exchange` operators; check filtered build-side size and stats. | Prune lookup columns/inactive rows; verify `BroadcastHashJoin` or hint `broadcast()` safely. | `20 MB × 16 = 320 MB` broadcast replicas vs. shuffling `500 GB` facts. | Verify smaller exchange, lower wall time, and matches-per-key = `1`. |
| **08** | **Too many tiny files slow the scan** | Inspect `DESCRIBE DETAIL` file count, bytes read, scan duration, and writer batch size/partitioning. | Run `OPTIMIZE`; enable `optimizeWrite`/`autoCompact` or UC Managed Predictive Optimization. | `40,000 × 1 MB` vs. `400 × 100 MB` = same `40 GB`, **`-99%`** file opens. | Compare scan time & file count on identical predicates + compaction cost. |
| **09** | **1 lookup reads the whole table** | Check predicate type, stats coverage, and files read vs. total files (`low row count ≠ pruning`). | Use direct typed predicates; test Liquid Clustering + `OPTIMIZE FULL` on 1–2 selective keys. | Reading `2` of `12` equal files skips `10/12 =` **`83.3%`** of bytes. | Benchmark point lookups, date ranges, and full scans together. |
| **10** | **Job succeeds but totals double** | Count rows per `payment_id` before/after join; check overlapping SCD2 intervals. | Join on `merchant_id` + `valid_from <= event_time < valid_to` inside `ON` (for `LEFT JOIN`). | `90k × 2 + 10k = 190k` rows → `\$19M` vs. `\$10M` (**`+90%`** error). | Assert `GROUP BY id HAVING COUNT(*) <> 1` returns `0` rows; keep unmatched visible. |
| **11** | **Retry inserts the same rows again** | Inspect `DESCRIBE HISTORY`, batch IDs, business keys, and source sequences. | Dedupe source to 1 authoritative row/key; use `replaceWhere` or sequence-guarded `MERGE` + tombstones. | `1,000` events appended twice = `2,000` rows vs. `MERGE` = `1,000` keys. | Replay identical, reversed, and stale-after-delete batches; check external APIs separately. |
| **12** | **Small `MERGE` takes too long** | Inspect `DESCRIBE HISTORY` `scanTimeMs`, `rewriteTimeMs`, `numTargetRowsCopied`, files touched. | Cluster target by merge key; enable Deletion Vectors; restrict target dates *only* if 100% safe. | `1,000 → 40` files (`-96%` files); CoW `2` updates copying `1,998` rows = `999×` copy ratio. | Test a late update outside the usual date window to ensure it updates (not inserts). |
| **13** | **New source column stops ingestion** | Inspect exception, `schemaEvolutionMode`, schema location, `_rescued_data`, and target schema. | Review contract; resume with **original checkpoint**; quarantine unsafe rows (`_rescued_data`). | `250 / 50,000 = 0.5%` rescued exceeds `0.2%` (`100`-row) limit → hold batch. | Verify processed paths did not reload and event IDs reconcile. |
| **14** | **Streaming lag keeps growing** | Compare arrival vs. processed rate over same wall-clock window; check state rows, commit latency, sink throttling. | Cut unnecessary work, tune sink throughput, add usable capacity, bound state with agreed watermark. | `1,000/s` in − `800/s` out = `+60k` backlog/5m; at `1,200/s` (`200/s` drain) clears `240k` in `20m`. | Track lag to freshness SLA, dropped late events, state size, and sink totals. |
| **15** | **Production cannot read a table** | Capture `current_user()`, 3-part name, workspace bindings, and parent privileges. | Grant `USE CATALOG`, `USE SCHEMA`, and object `SELECT` to the job's account group. | Broad schema grant on 40 tables when job needs 2 exposes `38` extra + future tables. | Rerun minimal read as production `run_as` principal; verify unrelated tables stay blocked. |
| **16** | **More workers cost more but finish late** | Compare stage task counts with active slots; separate queue, startup, transform, and sink time. | Persist to Delta, then run narrow JDBC export (`16` writers) on a separate small cluster. | `16 / 400` slots = **`4%`** busy vs. `16 / 32` = **`50%`** busy (same speed, far cheaper). | Compare total cost per reconciled delivery and DB load. |

---

## 2. Worked Lab 1: Size a Heavy Spark Stage {#lab-1-size-a-heavy-spark-stage}

**Scenario:** A nightly job shuffles **800 GB** across **200 reducers** on **50 workers × 8 slots (400 slots)**. Tasks spill heavily while half the slots sit idle.

1. **Math Proof:**
   - Current: `800,000 MB / 200 tasks = 4,000 MB/task` (spills!) and `400 - 200 = 200` idle slots.
   - Target `250 MB/task` → `800,000 / 250 = 3,200 tasks`.
   - Budget `120 s` at `6 s/wave` → allows `20` waves → ideal minimum = `3,200 / 20 = 160` slots (`20` eight-slot workers); **`25` workers (`200` slots, `16` waves = `96 s`)** gives comfortable headroom at **half the original worker count**.
2. **Controlled Skew Experiment (Proving Why More Partitions Never Fix a Hot Key):**

```python
from pyspark.sql import functions as F

events = spark.range(1_000_000, numPartitions=16)
key = F.when(F.col("id") < 900_000, 0).otherwise(F.col("id") % 10_000)

for n in (8, 64):
    parts = events.withColumn("k", key).repartition(n, "k")
    counts = parts.select(F.spark_partition_id().alias("pid"))
    counts.groupBy("pid").count().orderBy(F.desc("count")).show(5)
# Result: BOTH n=8 and n=64 keep >= 900,010 rows (key=0) inside one single hash bucket!
```

---

## 3. Worked Lab 2: Reconcile a Settlement {#lab-2-reconcile-a-settlement}

**Scenario:** Processor reports `100,000` payments of `100` cents (`10,000,000` cents). Dashboard reports `19,000,000` cents.

1. **Diagnosis:** One merchant owns `90,000` payments and has 2 historical region rows (`A` and `B`); `10,000` payments have no region. Joining on `merchant` alone produces `90,000 × 2 + 10,000 = 190,000` rows (`+90%` overstatement).
2. **As-Of Fix & Proof:**

```sql
WITH matched AS (
  SELECT p.id, p.cents, h.region
  FROM payments p
  LEFT JOIN history h
    ON p.merchant = h.merchant
   AND p.event_time >= h.valid_from
   AND (p.event_time < h.valid_to OR h.valid_to IS NULL)
)
SELECT coalesce(region, 'unknown') AS bucket,
       count(*) AS rows_seen,
       count(DISTINCT id) AS ids,
       sum(cents) AS total_cents
FROM matched
GROUP BY coalesce(region, 'unknown');
-- Expected: A = 45,000 (4.5M), B = 45,000 (4.5M), unknown = 10,000 (1.0M) -> Total = 10.0M cents.

-- Mandatory grain proof (must return 0 rows):
SELECT id FROM matched GROUP BY id HAVING count(*) <> 1;
```

3. **Retry Rehearsal:** Replay sequence `2` after a delete at sequence `3`. Preserve the deletion marker so the stale event is rejected and never resurrects the deleted payment.
