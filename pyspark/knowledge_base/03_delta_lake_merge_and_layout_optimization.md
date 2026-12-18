# 03. Delta Lake Transactions, MERGE, Time Travel & Layout Optimization

> **Navigation:** [← 02. Performance, Skew & Joins](02_performance_skew_memory_and_joins.md) · [Knowledge Base Home](README.md) · [Next: Production Pipelines & Governance →](04_production_pipelines_streaming_and_governance.md)

---

## 1. What Makes Delta Lake Faster & Reliable (`_delta_log`)

Delta Lake is **not** a different file format — open a Delta directory and the data files are plain Parquet (`CONVERT TO DELTA` rewrites zero data files). Everything that makes Delta ACID and faster than raw Parquet lives in `_delta_log/`:

1. **The Log Is the Table:** Every commit adds a numbered JSON file (`00000...009.json`) listing `add` and `remove` actions. If Version 8 has `{A, B}`, Version 9 removes `B` and adds `C`, and a crashed writer leaves uncommitted file `D` on disk, **4 files exist physically**, yet every Delta reader sees **only `{A, C}`**. Never scan a Delta folder with `spark.read.parquet()` — it reads stale/uncommitted files and ignores Deletion Vectors.
2. **Why Delta Beats Raw Parquet Reads:**
   - **Zero cloud `LIST` storms:** Reads the file list from `_delta_log` (plus periodic Parquet checkpoints) instead of listing thousands of cloud object paths.
   - **Footer-free file skipping:** Stores per-file `min`/`max` stats in `_delta_log` at commit time, so Spark prunes files without opening a single Parquet footer.
3. **Optimistic Concurrency Control (Two Jobs Write at Once):**
   - Delta takes **no lock**. Both writers write Parquet files in parallel and race to commit version `N+1`.
   - **First committer wins.** The loser inspects what changed:
     - Two blind appends → no conflict → loser commits cleanly as `N+2`.
     - Two `MERGE`s touching the same file/rows → loser fails loudly with `ConcurrentAppendException` (with Deletion Vectors on unpartitioned/liquid-clustered tables, conflicts are checked at **row level** instead of file level).
   - **Fix:** Partition/cluster to isolate concurrent merges, include partition predicates in `MERGE ON`, and retry with a sequence/timestamp guard.

---

## 2. Delta `MERGE`: Write Amplification vs. Deletion Vectors

![Delta MERGE: Write Amplification vs Deletion Vectors](../../assets/whiteboards/delta_merge_write_amplification_dv.webp)

A slow `MERGE` updating 20 rows has **two separate costs** — measure both in `DESCRIBE HISTORY` (`operationMetrics`: `scanTimeMs`, `rewriteTimeMs`, `numTargetFilesAdded`, `numTargetRowsCopied`):

### Cost 1: Finding Candidate Files (Search)
If rows landed in arrival order with random `customer_id`, every file's `[min, max]` spans nearly every customer. Updating 20 customers forces Delta to scan **1,000 of 1,000 files**.
- **Fix:** Liquid Cluster by the `MERGE` join key (after `OPTIMIZE FULL`, files read drops from `1,000 → ~20–40`, `-96%`).
- **Target date filter trap:** Only restrict target dates in `MERGE ON` when **every possible true match** falls inside that date window. A mistaken target date filter converts a legitimate late update into a **duplicate `INSERT`**!

### Cost 2: Rewriting Files (Write Amplification)
- **Copy-on-Write (CoW):** Updating 2 rows across two 1,000-row Parquet files + inserting 1 new row rewrites `2,001` rows for 3 logical changes (**667× write amplification**).
- **Deletion Vectors (Merge-on-Read):** Marks deleted/updated row positions in a tiny roaring-bitmap sidecar file and writes only the new/updated rows. Readers honor the markers; `OPTIMIZE` physically compacts later.

### Idempotent `MERGE` Contract (ACID ≠ Safe to Rerun)
Delta ACID protects *one* commit — it does **not** stop two separate `append` runs from doubling rows. For safe retries and backfills:
1. **Complete slice ownership:** Overwrite the exact slice with `replaceWhere` (parameterized by logical run date, never `current_date()`).
2. **Incremental upserts:** Deduplicate the source batch to **one authoritative after-image per key** (rejecting conflicting equal sequences), then `MERGE` with a monotonic sequence guard (`WHEN MATCHED AND src.seq > tgt.seq`) and **preserve deletion markers/tombstones** so a replayed stale event cannot resurrect a deleted row.

---

## 3. Time Travel, `RESTORE` & The 7-Day `VACUUM` Trap

`DESCRIBE HISTORY` defaults to **30 days** of transaction log retention (`delta.logRetentionDuration`), **but deleted data file retention defaults to only 7 days** (`delta.deletedFileRetentionDuration`).

- **Day 3 recovery:** `RESTORE TABLE orders TO VERSION AS OF 3` copies zero bytes — it appends Version 5 pointing back to Version 3's file list.
- **Day 10 failure:** Even if `DESCRIBE HISTORY` still lists Version 3, `VACUUM` deletes unreferenced files older than 7 days, and applicable runtimes enforce the deleted-file retention boundary at read time. You can *see* Version 3 in history, but **cannot read or restore it**.
- **`OPTIMIZE` vs. `VACUUM`:** `OPTIMIZE` compacts *live* small files (increases physical files on disk temporarily); `VACUUM` deletes *dead* unreferenced files after retention expires.
- **Recovery math:** Extending retention from `7 → 30 days` adds `23 days`. At `80 GB/day` of rewritten files, budget **`1,840 GB`** of steady-state extra storage — and remember: **Time Travel is an undo window, NOT a backup** (use `DEEP CLONE` for true backups).
- **Selective repair vs. `RESTORE`:** If Version 42 is corrupt and Version 43 has valid new payments, `RESTORE TO 41` will also undo Version 43! Compare a selective repair against restoring 41 + replaying 43.

---

## 4. Liquid Clustering vs. Z-Ordering vs. Static Partitioning

![Liquid Clustering vs Z-Ordering vs Partitioning](../../assets/whiteboards/delta_liquid_clustering_vs_zorder.webp)

### Why Liquid Clustering Didn't Speed Up Your Table (2 Common Reasons)
1. **Old files were never re-clustered:** Declaring `CLUSTER BY (customer_id)` only affects *new* writes; plain `OPTIMIZE` only clusters unclustered data. Run **`OPTIMIZE table FULL`** once to reorganize historical files.
2. **Too many clustering keys:** Clustering on 4 columns forces every file to stay tight across all 4 dimensions, keeping `customer_id` ranges wide (`6/12` files read). Narrow to **1–2 keys** matching your busiest selective `WHERE` filters → `1/12` files read (**83.3% bytes skipped**).

### Small-File Evolution (4 Levels)
1. **Level 1 (Reactive):** 15,000 × 2 MB files — cloud open/metadata overhead dominates scan time.
2. **Level 2 (Manual):** Scheduled nightly `OPTIMIZE` job (operational overhead).
3. **Level 3 (Write-time):** Enable `optimizeWrite` + `autoCompact` on external streaming tables.
4. **Level 4 (Platform-managed):** Use **Unity Catalog Managed Tables** with **Predictive Optimization** — Databricks compacts and clusters automatically in the background. (Check `DESCRIBE DETAIL`: thousands of files averaging `< 8 MB` = small-file problem.)

### The 4 Questions That Decide Layout Migration
A new-table default (`CLUSTER BY`) is **not** automatic justification to retrofit an existing table. Decide per table (**Adopt / Retain / Defer**):
1. **Table size & write pattern:** Skip layout maintenance on tiny tables; inspect append frequency and update locality.
2. **Real query mix:** Weight point lookups, date-range scans, and full scans by frequency and compute cost (improving point lookups can regress range scans if unchecked).
3. **Retention & legal purge boundaries:** Predictable date-based purges/TTLs may justify retaining static date partitioning.
4. **Switching cost & payback math:**
   - Example: Migration costs `900` units upfront, saves `50/month` in reads, and adds `20/month` in maintenance → net saving = `30/month` → **`30-month` payback**. If the table retires in `18 months`, **DEFER** (`360` units unrecovered).
