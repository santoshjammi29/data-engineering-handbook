# 02. Spark Performance Tuning, Data Skew, Memory & Joins

> **Navigation:** [← 01. Execution & Sizing](01_spark_execution_and_cluster_sizing.md) · [Knowledge Base Home](README.md) · [Next: Delta, MERGE & Layout →](03_delta_lake_merge_and_layout_optimization.md)

![Spark Symptom-to-Fix Triage Map](../../assets/whiteboards/spark_symptom_to_fix_triage_map.webp)

---

## 1. The 5 Levels of Fixing a Slow Spark Job

Never tune by guesswork or copy-pasting legacy Spark configs. Read the Spark UI tell first and fix at the highest-leverage level:

| Level | Spark UI Tell | Root Action |
| :---: | :--- | :--- |
| **Level 5: Compute Less** | Rebuilding 365 days of history to add 1 new day | Switch to incremental ingestion (`Auto Loader` + watermark/merge); `365 days → 1 day` of work. |
| **Level 4: Read Less** | One customer lookup opens `12/12` files; 40 columns read when 3 are needed | Prune columns early, push filters into scan, compact tiny files, Liquid Cluster by selective filter key (`12 → 1 file`). |
| **Level 3: Fix the Shuffle** | Massive `Shuffle Write/Read` bytes, or `Max` task `40×` larger than `Median` | Broadcast safe small tables, remove redundant `.repartition()`/`.distinct()`, enable AQE skew join or 2-phase salt hot keys. |
| **Level 2: Fix Memory & Partitions** | Balanced tasks all spilling to disk (`4 GB/task` across 200 reducers) | Increase shuffle partitions (trial `250 MB/task`), or move to memory-optimized VMs (`8 GB/core`). |
| **Level 1: Add Workers** | Balanced tasks, zero spill, all slots `100%` busy, multiple waves queuing | Only now add workers to cut wave count. |

**Row-width payload math:** At 100M rows, projecting away unused columns to cut row width from `240 B → 80 B` removes **16 GB of logical payload** *before* the shuffle exchange even starts.

---

## 2. Data Skew: Why One Task Never Finishes

**Mechanism:** A hash exchange routes identical keys to the same shuffle partition. If one hot key (`NULL`, `"unknown"`, `"default"`, or a mega-merchant) holds `80%` of rows, **adding more workers or raising `shuffle.partitions` does nothing** — that key still hashes to a single partition and stalls the entire stage.

### How to Prove Skew (Don't Trust Completed Summaries Alone)
- During execution, inspect **running tasks** — completed-task medians hide the active straggler.
- Compare **Max vs. Median** on *both* **Duration** and **Shuffle Read Size** for the *same* task:
  - Example: `13 GB` max vs. `1 GB` median (`13×`), or `80 GB` vs. `0.4 GB` (`200×`).
  - If duration is extreme *without* extreme read bytes, suspect GC pauses, fetch waits, or a degraded VM host rather than data skew.

### Skew Remedies That Preserve Semantics
1. **AQE Skew Join (`spark.sql.adaptive.skewJoin.enabled=true`):** Automatically splits oversized join partitions into sub-partitions for eligible sort-merge joins. Always verify in the final physical plan that AQE actually split the skewed side.
2. **Broadcast Hash Join:** Eliminates the shuffle on the large skewed fact table entirely when the dimension fits safely in executor memory.
3. **Isolate Nulls / Placeholders:** Ordinary SQL `=` does not match `NULL`s, yet `GROUP BY` or placeholder IDs (`0`, `"UNKNOWN"`) collapse millions of unrelated rows into one reducer. Split unknown rows out, process separately, and `unionByName` back.
4. **Two-Phase Selective Salting (for aggregations/joins AQE can't split):**
   - Append a random salt (`0..K-1`) to the hot key, aggregate partially per `(key, salt)`, then drop the salt and combine.
   - **Average trap:** Never average partition averages (`avg(avg)` is mathematically wrong unless counts are equal!). For 2 rows averaging `10` and 8 rows averaging `20`, combine `sum(partial_sum) / sum(partial_count) = 180 / 10 = 18`, **not** `(10 + 20) / 2 = 15`.
   - **Window rank trap:** **Never salt an ordered window (`ROW_NUMBER()`, `RANK()`).** Independent salted subgroups restart ranking at `1` and silently corrupt business results.

---

## 3. Memory, Spill & OOM: Follow One Partition

**Core Mental Model:** Spark processes a **1 TB table on a 64 GB cluster** because memory only needs to hold what the **currently active tasks** retain in flight (`16 cores × 128 MB ≈ 2 GB` streaming), *not* the whole table.

### Where Memory Runs Out (3 Distinct Boundaries)

| Failure Mode | Symptom | Root Mechanism | Fix |
| :--- | :--- | :--- | :--- |
| **Broad Spill** | Every reducer spills to disk; slow sort times; cluster has free cores | Each task's working set (sort/hash agg/join buffer) exceeds its per-task share (`24 GiB / 8 tasks = 3 GiB`; a `5 GiB` sort spills) | Filter/project early, increase shuffle partitions (trial `250 MB/task`), or use memory-optimized VMs. |
| **Driver OOM** | Distributed stages finish, then notebook disconnects on `.collect()` or `.toPandas()` | All rows converge onto **one machine** (`40M rows × 250 B = 10 GB` + Python object overhead) | Aggregate in Spark (`40M rows → 20 bank totals = 5 KB`), use `.limit(n)` for previews, or write to Delta. Never raise `maxResultSize` as a first reflex. |
| **Executor OOM** | Workers restart repeatedly during a join while driver stays alive | (a) Forced `broadcast()` of a large table (`2 GiB` in-memory × 12 executors = `24 GiB` replicated + per-executor headroom); (b) single skewed partition; (c) explosive `explode()` or many-to-many join | Inspect executor exit reason; remove unsafe `broadcast()` hint; check key skew and join output cardinality before raising executor RAM. |

---

## 4. Joins, Join Fan-Out & The `DISTINCT` Trap

![Join Fan-Out & Idempotent Replay](../../assets/whiteboards/spark_join_fanout_and_idempotence.webp)

### Broadcast Hash Join vs. Sort-Merge Join
- **Sort-Merge Join (default above `10 MB`):** Shuffles and sorts *both* tables by join key. Joining a `1 TB` orders table to a `100 MB` stores table moves **1 TB across disk and network** just to meet `100 MB`.
- **Broadcast Hash Join:** Copies the `100 MB` stores table to each executor (`8 × 100 MB`) as an in-memory hash table; **0 bytes of the 1 TB orders table move**.
- **Rule:** Spark's auto-broadcast threshold is `10 MB` (conservative). If the build side after filtering/projection safely fits in executor memory (e.g., `20–100 MB`), verify `BroadcastHashJoin` in `.explain("formatted")` or wrap the small side in `F.broadcast(small_df)`.

### Join Fan-Out (Why a Green Job Doubles Revenue)
A `LEFT JOIN` retains unmatched left rows and emits **one output row per matching right row**. Joining `100,000` payments (`\$100` each = `\$10M`) to an SCD Type 2 merchant history table on `merchant_id` alone where `90,000` payments match 2 historical versions and `10,000` have no match produces:
- `90,000 × 2 + 10,000 = 190,000 rows` → **`\$19M` (+90% revenue overstatement)** with zero Spark errors!

**Why `DISTINCT` Fails (The `DISTINCT` Trap):**
1. Adding `.distinct()` triggers a massive full-row shuffle **and still fails** when the two matched SCD2 rows have different attributes (e.g., `West` vs. `East` region) — both rows remain distinct!
2. Even when duplicates *are* identical, `.distinct()` hides the upstream root cause (source duplicates, bronze replay, missing dedupe key, or broken join predicate) until scale breaks the job.

**The Correct As-Of Join Pattern + Grain Proof:**
```sql
WITH matched AS (
  SELECT p.id, p.cents, h.region
  FROM payments p
  LEFT JOIN merchant_history h
    ON p.merchant_id = h.merchant_id
   AND p.event_time >= h.valid_from
   AND (p.event_time < h.valid_to OR h.valid_to IS NULL)
)
-- Proof: must return 0 rows (catches fan-out across regions that per-region COUNT(DISTINCT) misses)
SELECT id FROM matched GROUP BY id HAVING COUNT(*) <> 1;
```
> **Important:** Put validity-interval predicates inside `ON` (not `WHERE`) for a `LEFT JOIN`, or unmatched payments (`10,000` rows / `\$1M`) will be silently dropped!
