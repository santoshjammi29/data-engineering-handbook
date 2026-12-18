# 05. 57 Shorts Compendium: Mental Models & Senior Interview Traps

> **Navigation:** [← 04. Pipelines & Governance](04_production_pipelines_streaming_and_governance.md) · [Knowledge Base Home](README.md) · [Next: Diagnostic Field Guide →](06_symptom_to_fix_diagnostic_field_guide.md)

Every one of the **57 `@DataEngineerWiki` Shorts** distilled into its exact **Trap → Mechanism → Senior Answer**. *(Note: Shorts #25 and #46 are duplicate uploads of the same Photon episode; both IDs are retained for index completeness.)*

---

## A. Spark Execution, Lazy Eval, Partitions & PySpark Internals (11 Shorts)

| # | Short Title | Core Mental Model / Senior Rule | Link |
| :---: | :--- | :--- | :--- |
| 03 | Spark read to write: why 'lazy' is an incomplete answer | "Builds a DAG" is half the answer. Trace the full chain: filter pushed into scan → Delta skips `9/12` files unopened → `groupBy` shuffles (cuts stage) → AQE coalesces tiny shuffle partitions → 1 task/partition/core → 1 atomic Delta commit. | [Watch](https://www.youtube.com/shorts/ZhsG6ysg4oo) |
| 07 | Spark partitions on Databricks, in plain English | Never confuse `PARTITIONED BY` disk folders with runtime Spark partitions (`128 MB` chunks). 4 unsplittable `.gzip` files = 4 tasks even on 64 cores. Aim for `2–3` tasks/core; check stage task count before adding workers. | [Watch](https://www.youtube.com/shorts/z9zt3EoIHog) |
| 10 | PySpark: the line called read reads zero rows | Classify every line by what it changes: **columns** (`select`/`withColumn`), **rows** (`filter`), or **grain** (`groupBy`/`join`, which moves rows). Nothing runs until the **action** (`write`). | [Watch](https://www.youtube.com/shorts/B1y3KGQqZf4) |
| 18 | PySpark is not pandas on a bigger machine (5 things) | (1) Multiple actions recompute lineage; (2) SQL = PySpark plan speed; (3) Wide ops shuffle; (4) UDFs ship rows to Python; (5) `collect()`/`toPandas()` dumps all rows onto the single driver. | [Watch](https://www.youtube.com/shorts/Srmjo9srCo4) |
| 21 | Databricks cluster: driver, workers and cores | Plain pandas runs 100% on the **driver** while all 64 worker cores sit idle. Add workers only when every worker core is already busy. | [Watch](https://www.youtube.com/shorts/a2y0zNkXGJU) |
| 22 | Spark SQL or PySpark: which is faster? | Exact tie via Catalyst. The race is **built-ins vs. Python UDFs**. Run `.explain()` — `EvalPython` shows where rows exit the engine. | [Watch](https://www.youtube.com/shorts/flAhV25iqlA) |
| 26 | Spark on Databricks: 1 TB through 64 GB of memory | Memory only holds active in-flight tasks (`16 cores × 128 MB ≈ 2 GB`), not the whole table. Spill handles overflow; one skewed hot-key task is what OOMs. | [Watch](https://www.youtube.com/shorts/oduEVBLhCjU) |
| 30 | Spark is lazy on purpose ("To build a DAG" is only half) | Waiting lets Catalyst see the whole chain (`30 files / 40 cols` eager → `1 file / 3 cols` lazy). Cost: multiple actions re-read source unless cached (classic) or saved to a table (serverless). | [Watch](https://www.youtube.com/shorts/G8NWHzbTwYs) |
| 33 | Spark in 8 concepts: from code to slowest task | Tell it as **one chain**: Driver → Lazy plan → Action → Partitions → Tasks/Cores → Shuffle/Stages → Broadcast vs. Sort-Merge → Skew straggler. | [Watch](https://www.youtube.com/shorts/pFLFcpkP5i8) |
| 36 | PySpark interview questions: every answer is where rows are | 5 classic Qs (transform vs. action, narrow vs. wide, repartition vs. coalesce, `collect()`, SQL vs. DataFrame) all reduce to: **where are the rows and what moves them?** | [Watch](https://www.youtube.com/shorts/CNXo0jzRUzU) |
| 50 | Spark repartition or coalesce? The senior answer | `coalesce(1)` is narrow (no stage boundary) and drags the **entire upstream stage down to 1 task**. `repartition(1)` pays for a shuffle to preserve upstream parallelism. | [Watch](https://www.youtube.com/shorts/hqacdOwluWk) |

---

## B. Joins, Shuffles, Skew, Tuning & The `DISTINCT` Trap (7 Shorts)

| # | Short Title | Core Mental Model / Senior Rule | Link |
| :---: | :--- | :--- | :--- |
| 04 | SCD Type 2: why one customer has 5 rows | Don't dedupe SCD2 history! Join on `customer_id` **and** `order_date BETWEEN valid_from AND valid_to` (or `is_current = true` for today's state). | [Watch](https://www.youtube.com/shorts/yPWlnSgpQ3A) |
| 12 | Spark Broadcast Join: Why 100 MB Moves and 1 TB Doesn't | Auto-broadcast threshold is only `10 MB`. A `100 MB` dimension shuffles a `1 TB` fact unless hinted with `broadcast(small_df)`. Verify `BroadcastHashJoin` in the plan. | [Watch](https://www.youtube.com/shorts/YUlUyDiEsyY) |
| 40 | Spark job too slow? The 5 levels of fixing it | Match fix to tell: **L5** Compute less (incremental) → **L4** Read less (cluster/prune) → **L3** Fix shuffle (broadcast/salt) → **L2** Check Spark UI max/median → **L1** Add workers only when tasks queue. | [Watch](https://www.youtube.com/shorts/YARA8WJoXyo) |
| 41 | Is SQL enough on Databricks, or do you need PySpark? | SQL gives up zero engine speed. PySpark earns its place *around* the query: parameterizing tables, reusing transforms, and running unit tests on fake DataFrames. | [Watch](https://www.youtube.com/shorts/H3-9X53bJQ0) |
| 48 | Spark shuffle on Databricks, explained | Before tuning a shuffle, ask if it needs to exist. Sort Spark UI stages by `Shuffle Read` descending: broadcast, remove redundant `.repartition()`/`.distinct()`, then tune what remains. | [Watch](https://www.youtube.com/shorts/HQ_R2OmhZKA) |
| 49 | Spark joins, from beginner to senior | L1: key match → L2: both tables shuffle (`500M` rows move) → L3: don't trust planner stats blindly; verify `BroadcastHashJoin` or hint `broadcast()`. | [Watch](https://www.youtube.com/shorts/bbMC-3X-b24) |
| 54 | The DISTINCT Trap (stumps 80% of engineers) | Adding `.distinct()` masks duplicates instead of fixing where they entered (source dupes, bronze replay, missing dedupe key, broken gold merge) — and breaks at scale. | [Watch](https://www.youtube.com/shorts/daIIfJCzXzE) |

---

## C. Delta Lake, MERGE, Time Travel & Liquid Clustering (11 Shorts)

| # | Short Title | Core Mental Model / Senior Rule | Link |
| :---: | :--- | :--- | :--- |
| 01 | Liquid Clustering didn't speed up your table? 2 reasons | (1) Historical files weren't rewritten — run **`OPTIMIZE FULL`** once; (2) Too many clustering keys (4 keys dilutes skipping) — cut to **1–2 selective keys** (`12 → 6 → 1` file read). | [Watch](https://www.youtube.com/shorts/BBofmke3cCA) |
| 06 | Delta Lake is faster than Parquet. It isn't the format. | Data files are plain Parquet. Speed comes from `_delta_log`: zero cloud `LIST` calls + footer-free `min`/`max` skipping (`16 → 2` files). | [Watch](https://www.youtube.com/shorts/xUB1mNPqT1g) |
| 15 | Delta time travel: 30 days of history, 7 days to undo | `logRetentionDuration = 30d`, `deletedFileRetentionDuration = 7d`. After 7 days `VACUUM` removes old files. Time travel is an undo window, not a backup (`DEEP CLONE` is). | [Watch](https://www.youtube.com/shorts/OouXgSMwVLw) |
| 19 | Delta ACID does not make a failed job safe to rerun | ACID covers *one* write, not a multi-write task. Make reruns **idempotent** via parameterized `replaceWhere` (slice overwrite) or key-based `MERGE`. | [Watch](https://www.youtube.com/shorts/rFYbBlVMpEE) |
| 20 | Slow Delta MERGE? It reads 1,000 files for 20 rows | Random arrival IDs give every file wide `[min, max]` ranges. Cluster by the `MERGE` join key + `OPTIMIZE FULL` → `1,000 → ~20` files read. | [Watch](https://www.youtube.com/shorts/wNo1EKLnE_g) |
| 23 | Databricks lakehouse: do you still need a warehouse? | One Delta copy serves both BI (via SQL Warehouse compute) and ML/Spark. Only keep a second copy for a named constraint (non-Delta tool or single-row OLTP app). | [Watch](https://www.youtube.com/shorts/6oTmvai8oPU) |
| 29 | Delta Lake interview: 5 questions from `_delta_log` | (1) Commit = ACID; (2) OCC: first committer wins; (3) Time travel ≠ backup; (4) `OPTIMIZE` rewrites live files, `VACUUM` deletes dead ones; (5) Liquid Cluster instead of static partition. | [Watch](https://www.youtube.com/shorts/CLMfpmIFWd0) |
| 39 | Small files in Delta Lake, from beginner to senior | L1: ignore (`15k × 2 MB`) → L2: manual nightly `OPTIMIZE` → L3: `optimizeWrite` + `autoCompact` → L4: **UC Managed Table + Predictive Optimization**. | [Watch](https://www.youtube.com/shorts/7Uc-CM-qVhc) |
| 45 | Delta Lake: 10 files on disk, only 3 are the table | Delta never edits files in place — it writes new Parquet files and commits the active list. Never scan raw folders as Parquet or delete files manually. | [Watch](https://www.youtube.com/shorts/vHIQSZtsGR0) |
| 47 | Delta Lake: two jobs write at once. Who wins? | No lock. First committer wins. Blind appends never collide; overlapping merges fail with `ConcurrentAppendException`. With DVs, conflicts check per row. | [Watch](https://www.youtube.com/shorts/7jVsEfKmjgo) |
| 51 | Databricks Liquid Clustering Explained | High-cardinality `PARTITIONED BY customer_id` creates 50k tiny folders. `CLUSTER BY (customer_id)` + `OPTIMIZE FULL` packs tight ranges (`12 → 1` file) and adapts via `ALTER TABLE`. | [Watch](https://www.youtube.com/shorts/BT9Mns0dGPU) |
| 53 | Delta Lake in 60 seconds | Parquet + `_delta_log` = ACID transactions, Time Travel, and Schema Enforcement on cloud object storage. | [Watch](https://www.youtube.com/shorts/w2A7igA9r6g) |

---

## D. Streaming, Auto Loader, Lakeflow & Medallion Architecture (10 Shorts)

| # | Short Title | Core Mental Model / Senior Rule | Link |
| :---: | :--- | :--- | :--- |
| 08 | Auto Loader or COPY INTO? Pick by file count | Thousands of files → `COPY INTO`. Millions or evolving schema → Auto Loader. Reloading 3 re-uploaded fixed files: delete rows + `COPY INTO` beside the stream. | [Watch](https://www.youtube.com/shorts/Z1m972Qa03Q) |
| 11 | Data modeling in order: grain first, Data Vault can wait | Before adding columns, write one sentence defining a row and verify `COUNT(*) = COUNT(DISTINCT grain)`. Order: Grain → Star (Facts/Dims) → SCD2 → Layers. | [Watch](https://www.youtube.com/shorts/1k-OaAmZF9s) |
| 17 | Gold layer: why 3 dashboards show 3 revenue numbers | 1 wide table per dashboard creates conflicting joins and expensive renames (`3 × 40k` rows). Build **one star schema** and expose wide views on top. | [Watch](https://www.youtube.com/shorts/NjUYKI5sZu0) |
| 24 | Incremental loads on Databricks are a bookmark | Auto Loader's checkpoint is its only memory. Delete it alone and all historical files reload as duplicates. Reset checkpoint only with its table. | [Watch](https://www.youtube.com/shorts/gBf4DouzMTY) |
| 27 | Interview: design a medallion pipeline for 1 TB/day | Hourly SLA ≠ always-on stream! Run Auto Loader + guarded Silver `MERGE` (`old never overwrites new`) + Gold refresh every 15m on Serverless. Bug on days 12–14 replays `3 TB`, not `90 TB`. | [Watch](https://www.youtube.com/shorts/P0OPqZlFnfk) |
| 28 | Lakeflow Pipelines: File Order Isn't the Run Order | Pipeline parses all declarations first and builds a dependency DAG from table reads. **Streaming Tables** for arriving rows; **Materialized Views** for changing aggregates. | [Watch](https://www.youtube.com/shorts/we_Do2c5OSw) |
| 31 | Data quality: row checks can't see a missing row | L1 Eyeball → L2 Delta Constraints → L3 Lakeflow Expectations → **L4 Table Freshness/Volume Monitoring** (catches a missing upstream region feed). | [Watch](https://www.youtube.com/shorts/tm_OIvjngps) |
| 32 | Pipeline from scratch: the 2 numbers I pin down first | Pin down **SLA** and **Volume** first — they decide batch vs. stream and cluster size. Changing SLA from daily to 15m changes only the trigger and bill, not the Auto Loader code. | [Watch](https://www.youtube.com/shorts/o2jn_MoolyY) |
| 35 | Structured Streaming interview: 4 Qs, 1 checkpoint | Micro-batch loop; checkpoint stores `offsets` + `commits`; crash before commit replays safely because Delta skips committed batch IDs; use `AvailableNow` unless minutes matter. | [Watch](https://www.youtube.com/shorts/xa4Juc07htM) |
| 38 | Medallion architecture: why three layers? | Save points for rebuilds: Bronze preserves raw beyond Kafka's 7-day TTL; Silver cleans once; Gold holds business metrics. Bug in Silver recovers `30/30` days instead of `7/30`. | [Watch](https://www.youtube.com/shorts/7Kq8HXitTUo) |
| 44 | Auto Loader: how it loads each file exactly once | Checkpoint tracks paths; switch from directory listing (`350k paths/hr`) to **Managed File Events** on UC external locations (`40 events`). Land fixes under new filenames. | [Watch](https://www.youtube.com/shorts/PRjrR7vIDMA) |

---

## E. Compute, Sizing, Photon, Governance & DABs (10 Shorts)

| # | Short Title | Core Mental Model / Senior Rule | Link |
| :---: | :--- | :--- | :--- |
| 02 | Databricks Jobs, from beginner to senior | L1: 1 giant notebook (no repair) → L2: multi-task DAG (repair failed task) → L3: **Asset Bundle YAML in Git** (zero dev/prod drift). | [Watch](https://www.youtube.com/shorts/k8HcqBLVYuo) |
| 09 | Cluster sizing: why more cores isn't faster | Never exceed heaviest stage's task count (`200 tasks` on `256 cores` = `56` idle). Switch from `2 GB/core` compute VMs to `8 GB/core` memory VMs to kill spill. Check **idle cores** and **spill**. | [Watch](https://www.youtube.com/shorts/-ogB8B5wcxs) |
| 13 | Unity Catalog: `INSUFFICIENT_PERMISSIONS` with `SELECT` | Read the error to the end — path requires `USE CATALOG` + `USE SCHEMA` + `SELECT`. Grant the missing parent level, not schema-wide `SELECT`. | [Watch](https://www.youtube.com/shorts/LofiXgbs2i0) |
| 14 | Databricks bundles: deploy jobs without clicking | `databricks.yml` → `targets` (`dev`/`prod`) → `bundle validate -t prod` → `bundle deploy -t prod`. Prod UI locks against drift; bind existing jobs before adopting. | [Watch](https://www.youtube.com/shorts/8Todii-uDJ0) |
| 16 | Job vs All-Purpose vs Serverless in 2 questions | Q1: Can Serverless run it? Yes → Serverless. Q2: Live person or schedule? Person → All-Purpose; Schedule → Job Cluster. | [Watch](https://www.youtube.com/shorts/0kE51NCsYY8) |
| 25 / 46 | Photon: why it's fast, and the step it skips | C++ columnar SIMD engine. Check query plan for **`Photon`** prefixes — Python and Pandas UDFs fall back to JVM/Python. Rewrite with built-ins (`lower`, `trim`). | [Watch](https://www.youtube.com/shorts/dJ58tQMo_MI) |
| 34 | Unity Catalog: why a workspace admin gets denied | UC lives at the account metastore above workspaces. Workspace permissions grant compute access; UC grants to **account groups** grant data access + short-lived storage credentials. | [Watch](https://www.youtube.com/shorts/-JjI_ZYiot0) |
| 37 | Your cluster bills idle time: 9 concepts behind your bill | Driver + workers bill while up. Use Job Clusters/Serverless to kill idle tails, auto-scaling, Spot instances (with retry caveat), Photon, and Cluster Policies to enforce guardrails. | [Watch](https://www.youtube.com/shorts/eVtcOCd4KTU) |
| 42 | Serverless isn't your cluster with settings hidden | Runs on Databricks-managed regional warm pools (seconds startup, zero idle). Use Classic only for init scripts, RDDs, continuous triggers, or steady long jobs where boot is noise. | [Watch](https://www.youtube.com/shorts/iHxrprELg1o) |

---

## F. Learning Path, Debugging & Senior Career Leverage (6 Shorts)

| # | Short Title | Core Mental Model / Senior Rule | Link |
| :---: | :--- | :--- | :--- |
| 05 | Interview prep: are 200 flashcards enough? | Interviews turn on **4 follow-ups**: (1) Mechanism (Why), (2) Architecture placement (Where), (3) Production metric story (When), (4) 10× scale trade-off (Design). Skip config trivia. | [Watch](https://www.youtube.com/shorts/kAezRSnC02Y) |
| 43 | Learning path: 5 stages, why Spark execution isn't first | Learn in dependency order: (1) DataFrames/SQL → (2) Delta `_delta_log` → (3) Spark execution/shuffles → (4) Lakeflow Jobs & Medallion → (5) Unity Catalog. Skip RDDs/MLlib at first. | [Watch](https://www.youtube.com/shorts/9WptKGKr1sw) |
| 52 | Why \$50K separates two Databricks engineers | Ask *"What decision does this data support?"* before writing code. Propose simpler architectures (e.g., a DBSQL Materialized View) and kill unnecessary 24/7 pipelines before building. | [Watch](https://www.youtube.com/shorts/PUz6iGGBsR8) |
| 55 | The Debugging Gap: 15 minutes vs. 2 hours | Don't blindly rerun or Google wrappers. Sequence: Spark UI → failed stage → actual root exception → input volume delta (e.g., accidental 14-month backfill). | [Watch](https://www.youtube.com/shorts/iKIcbtmXaQs) |
| 56 | The Invisible Engineer: why best work gets zero credit | Keep a running log of **prevented incidents** (skew caught, bad records quarantined, PII blocked) with estimated cost saved for performance reviews. | [Watch](https://www.youtube.com/shorts/e5mc47Mvz3Q) |
| 57 | The Firefighter Trap: why outages get promoted faster | Broadcast the risk *before* you fix it (*"Our ingestion has a single point of failure; I'm migrating to Auto Loader"*). Without context, flawless execution looks easy. | [Watch](https://www.youtube.com/shorts/axqFSuuiE1Q) |
