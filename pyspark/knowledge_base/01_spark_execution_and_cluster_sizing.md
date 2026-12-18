# 01. Spark Execution, Partitions, Cluster Sizing & Compute Cost

> **Navigation:** [Knowledge Base Home](README.md) · [Next: Performance, Skew, Memory & Joins →](02_performance_skew_memory_and_joins.md)

![Spark Cluster Sizing & Wave Math](../../assets/whiteboards/spark_cluster_sizing_waves_math.webp)

---

## 1. The Execution Chain: Code → Plan → Stages → Tasks → Cores

Most Spark bugs and interview slips come from treating a cluster as "one big computer" or PySpark as "pandas on a bigger machine." Instead, trace every query through one unbroken chain:

1. **Driver vs. Executors:** The **driver** runs your notebook, compiles DataFrame/SQL code via Catalyst into a physical plan, schedules tasks, and collects results. It has **zero worker task slots**. **Worker executors** read source files directly from cloud storage and execute tasks (`1 task = 1 partition = 1 CPU slot`).
2. **Why Spark is Lazy on Purpose:** Saying "Spark is lazy to build a DAG" is only half the answer. Spark waits for an **action** (`write`, `count`, `show`, `collect`) so Catalyst can see the *entire* chain before reading a single byte:
   - **Predicate pushdown:** Moves `.filter()` into the scan so Delta's `_delta_log` min/max stats skip irrelevant files unopened.
   - **Column pruning:** Reads only the requested Parquet columns (e.g., 3 of 40 columns).
   - **Cost of laziness:** Every action recomputes the entire lineage from source unless cached (on classic compute) or persisted as an intermediate Delta table (on Serverless). Never call `.count()` just to log rows before `.write()` on an uncached DataFrame.
3. **PySpark vs. Spark SQL Speed:** Both compile to the **exact same Catalyst physical plan**. Rewriting PySpark in SQL buys zero speed. What *does* break speed is any **Python UDF** (`EvalPython` in `.explain("formatted")`), which serializes rows out of the JVM/Photon engine into a Python worker and back. Even a Pandas UDF falls off Photon.
4. **Narrow vs. Wide Transformations:**
   - **Narrow** (`select`, `filter`, `withColumn`): Runs in place on each executor; chained into a single stage.
   - **Wide** (`groupBy`, `join`, `distinct`, `orderBy`, `repartition`, `window`): Requires an `Exchange` (shuffle) across executors, which cuts a **stage boundary**. Partial aggregation runs locally before the exchange (e.g., 100 partitions × 10,000 rows for 2 banks collapses 1,000,000 rows to at most 200 partial sums before crossing the network).

```python
# Inspect physical plan from inputs upward; look for Exchange, EvalPython, and Photon prefixes
summary = payments.where("posted").groupBy("bank").sum("cents")
summary.explain("formatted")
```

---

## 2. Partitions, Tasks & Files (Never Confuse Table vs. Spark Partitions)

Three completely different concepts share the word "partition":

| Type | What It Controls | Lifetime | Common Trap |
| :--- | :--- | :--- | :--- |
| **Input (Scan) Partition** | Logical byte slice read by one scan task (`spark.sql.files.maxPartitionBytes`, default `128 MiB`) | One stage | A single `.gzip` file is **unsplittable** → 1 reader → 1 busy slot on a 16-core cluster (`6.25%` utilization). |
| **Shuffle Partition** | Hash-routed bucket after an `Exchange` (default `200`, dynamically coalesced by AQE) | One stage | `800 GB / 200 = 4 GB/task` → broad spill on every reducer even while cores sit idle. |
| **Physical Table Partition** | `PARTITIONED BY` directory folders on cloud storage | Permanent on disk | High-cardinality keys (e.g., `user_id`) explode into tens of thousands of tiny files. |

### `repartition(n)` vs. `coalesce(n)` — The Senior Answer
- **`coalesce(1)` is narrow (no stage boundary):** Because a stage runs one task per *ending* partition, `coalesce(1)` can drag the **entire upstream filter/transform stage down to 1 single task**, starving every other core.
- **`repartition(1)` pays for a shuffle:** That shuffle creates a stage boundary so upstream transformations keep full parallelism (e.g., 8 or 64 tasks), and only the final write stage runs 1 task.
- **Rule:** Use `coalesce(n)` only when `n` still keeps enough partitions for your cores (or after an explicit stage boundary). To speed up a serial `.gzip` read, fix the upstream file format/splitting — `repartition()` after reading accelerates only *downstream* stages, never the scan itself.

### Output File Explosion Math
If 200 tasks each write rows spanning 30 distinct date directories without write optimization: `200 × 30 = 6,000` tiny output files in one batch. Mitigate via Optimized Writes (`delta.autoOptimize.optimizeWrite`), Liquid Clustering, or managed Predictive Optimization.

---

## 3. Cluster Sizing & Wave Math (Step by Step)

Never start sizing by guessing a large cluster. Start from the **critical-path stage** in the Spark UI:

$$\text{Slots} = \text{Workers} \times \text{Cores per Worker}$$
$$\text{Waves} = \left\lceil \frac{\text{Tasks}}{\text{Slots}} \right\rceil, \qquad \text{Mean MB / Task} = \frac{\text{Shuffle MB}}{\text{Tasks}}$$

### Worked Example: 800 GB Shuffle
| Workers | Slots (8/worker) | Tasks | Mean MB / Task | Waves | Outcome |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 50 | 400 | 200 | `4,000 MB` | 1 | **200 slots idle (50% waste) + every reducer spills!** |
| 50 | 400 | 3,200 | `250 MB` | 8 | Zero idle, balanced, higher cluster cost |
| 25 | 200 | 200 | `4,000 MB` | 1 | Zero idle, but every reducer still spills (`4 GB` each) |
| **25** | **200** | **3,200** | **`250 MB`** | **16** | **Best fit: ~6 s/wave = 96 s (< 120 s budget), half the workers** |

**Key Sizing Laws:**
1. **Never provision more cores than your heaviest stage has tasks** (for 200 equal tasks, 100 and 150 slots both take 2 waves).
2. **Adding workers never shrinks bytes per task.** Fix broad spill by pruning columns early, increasing shuffle partitions (targeting ~128–256 MB/task as a starting trial), or switching from compute-optimized (~2 GB/core) to memory-optimized (~8 GB/core) VMs.
3. **Exclude the driver's cores** when calculating distributed slot capacity.
4. **Watch for narrow sink bottlenecks:** A 16-connection JDBC export on a 400-slot cluster uses `16 / 400 = 4%` of slots (384 idle). Persist to Delta first, then run the export on a small 32-slot job task (`50%` busy, same speed, fraction of the cost).

---

## 4. Choosing Compute & Cutting Costs (Photon Break-Even)

![Databricks Compute Tiers & Photon Cost Break-Even](../../assets/whiteboards/databricks_compute_cost_photon_matrix.webp)

### The 2-Question Compute Decision Rule
Instead of weighing 4 compute types at once, ask two questions in order:
1. **Can Serverless run it?** (Standard Python/SQL/Delta without custom init scripts, RDDs, R, or unsupported low-level configs) → **Yes: use Serverless** (seconds startup from Databricks' warm pool, zero idle tail, zero VM sizing).
2. **If Classic is required: a live person or a schedule?**
   - **Live notebook exploration** → All-Purpose compute (enforce a short auto-termination idle timer via Cluster Policy).
   - **Scheduled pipeline** → Job compute (lower DBU rate, terminates immediately on completion; zero idle tail).
   - **BI dashboards & SQL serving** → SQL Warehouse (concurrency scaling + tuned auto-stop).

### Idle Tail Math
A 10-minute hourly job running on an interactive cluster with a 15-minute idle timer pays for `15 × 24 = 360` idle minutes (**+6 paid idle hours/day**). Moving scheduled jobs off All-Purpose compute is the fastest zero-risk cost cut.

### Photon Break-Even Math
Photon is a C++ vectorized execution engine that processes columnar batches using CPU SIMD instructions instead of JVM row-by-row evaluation.
- **Break-even rule:** If Photon raises the effective hourly rate by **+25%** (`100 → 125 units/hr`), runtime must drop by **more than 20%** (`60 min → < 48 min`) to lower total cost.
  - At `42 min`: `125 × (42 / 60) = 87.5 units` (**12.5% net savings**).
- **Verify coverage:** Open the physical plan and confirm compute operators have the **`Photon`** prefix (`PhotonScan`, `PhotonFilter`, `PhotonHashAggregate`). Any Python or Pandas UDF forces a fallback out of Photon.

### Cost-Cutting Priority Order
1. **Eliminate idle capacity:** Move scheduled jobs off All-Purpose; shorten idle timers; enforce Cluster Policies.
2. **Right-size refresh cadence:** Moving a 15-minute job (`96 launches/day`) to hourly (`24 launches/day`) eliminates **72 cold starts/day** if SLA permits.
3. **Fix layout & narrow stages** (compaction, Liquid Clustering, splitting narrow exports) before buying larger VMs.
4. **Rank by cost per successful, timely delivery** (including driver time, retries, and cloud VM costs).
