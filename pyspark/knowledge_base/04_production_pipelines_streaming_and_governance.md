# 04. Production Pipelines, Auto Loader, Lakeflow, Unity Catalog & DABs

> **Navigation:** [← 03. Delta, MERGE & Layout](03_delta_lake_merge_and_layout_optimization.md) · [Knowledge Base Home](README.md) · [Next: 57 Shorts Compendium →](05_shorts_mental_models_and_traps.md)

![Auto Loader Discovery, Checkpoints & Schema Evolution](../../assets/whiteboards/databricks_autoloader_checkpoints_schema.webp)

---

## 1. Medallion Architecture: Rebuild Contracts, Not Just Folder Names

The three Medallion layers are **recovery save points** — ask of every step: *"If this logic is wrong next month, what do I rebuild it from?"*

| Layer | Contract | Rebuild Rule | Anti-Pattern |
| :--- | :--- | :--- | :--- |
| **Bronze** | Append-only raw arrival evidence (`payload`, `_metadata.file_path`, ingestion time) | **Never rebuilt** from upstream (Kafka forgets after 7 days; Bronze keeps 30+) | Casting numeric amounts with locale-blind parsers before preserving raw strings. |
| **Silver** | Cleaned, validated facts & entities at a defined **grain**; deterministic parsing, deduplication, quarantine | Rebuilt from **Bronze** when cleaning/dedupe rules change | Skipping Silver so 3 Gold tables each dedupe independently (1 bug → 3 copies). |
| **Gold** | Consumer-facing star schema (facts + dimensions + agreed KPI definitions, timezone, currency) | Rebuilt from **Silver** when business definitions change | 1 wide table per dashboard causing 3 different revenue totals and 40k-row renames. |

**Reconciliation Rule:** From `50,000` arrivals, if `300` are quarantined as invalid and `700` duplicates are removed, report all three buckets (`49,000 + 300 + 700 = 50,000`) so counts reconcile end-to-end.

**Data Modeling Order:** **Grain first** (one sentence for what a single row represents, proven by `COUNT(*) = COUNT(DISTINCT grain_key)`) → **Facts & Dimensions** (numbers you sum in facts; words you filter/group by in dimensions) → **History (SCD Type 2)** → **Layers**. Skip Data Vault until multiple conflicting source systems genuinely demand it.

---

## 2. Auto Loader, Checkpoints & Schema Evolution

### Auto Loader vs. `COPY INTO` (Pick by File Count, Not Language)
Both load cloud files into Delta and skip already-loaded files (and Auto Loader works in SQL too via Streaming Tables):
- **`COPY INTO`:** Tracks loaded files inside the target Delta table metadata. Best for **thousands of files over time** (e.g., 20 CSVs/day = 7,300/year) or one-off targeted reloads.
- **Auto Loader (`cloudFiles`):** Tracks seen file paths in a **RocksDB checkpoint** (`cloud_files_state`), supports **Managed File Events** (zero directory listing at millions of files), handles schema evolution, and drains backlogs in bounded batches. Best for **millions of files** or evolving schemas.
- **Re-uploading 3 fixed files with the same filename:** Auto Loader skips them (paths already in checkpoint). Delete their bad rows and run `COPY INTO` on those 3 files beside the running stream — or land fixes under **new filenames** and let Silver `MERGE` keep the latest version.

### Checkpoints, Triggers & Schema Evolution
1. **The checkpoint is your bookmark:** Never delete a checkpoint to silence an error — doing so makes every historical file look brand new and duplicates the entire table. Reset a checkpoint *only* together with its target table.
2. **Structured Streaming crash safety:** A stream writes `offsets` (what it *will* read) before processing, and `commits` after the Delta write. If it crashes *after* Delta commits but *before* the checkpoint commits, restart replays the batch and Delta's transaction log skips the already-committed batch ID → **zero duplicates**.
3. **Trigger choice (`AvailableNow` vs. `processingTime`):** Pin down **SLA** and **volume** first. If hourly freshness suffices, run `trigger(availableNow=True)` on a schedule (drains backlog in micro-batches, then shuts compute off). Use continuous `processingTime` only when sub-minute/few-minute freshness is required.
4. **Schema evolution (`addNewColumns` vs. `rescue`):**
   - `addNewColumns`: Updates the stored schema location and intentionally **stops the stream** for review/restart. Review target compatibility, then resume with the **original checkpoint**.
   - `rescue`: Captures unexpected/malformed fields in `_rescued_data`. Gate promotion with a threshold (e.g., `250 / 50,000 = 0.5%` exceeds a `0.2%` / `100-row` limit → quarantine and alert).
5. **Backlog drain math:** `1,000,000` files at `1,000` files/batch = `1,000` batches × `12 s` = **3 hours 20 minutes** (excluding retries/discovery). For growing streaming lag: at `1,000 arrivals/s` and `800 processed/s`, backlog grows by `60,000` every 5 minutes; increasing throughput to `1,200/s` yields a `200/s` net drain, clearing `240,000` queued records in **20 minutes**.

---

## 3. Lakeflow Declarative Pipelines (DLT) vs. Spark Jobs

| Dimension | Lakeflow Jobs (Tasks) | Lakeflow Declarative Pipelines (DLT / SDP) |
| :--- | :--- | :--- |
| **Execution Order** | Author explicitly wires task dependencies | Derived automatically from dataset reads (`File order ≠ run order`) |
| **Incremental State** | You manage checkpoints / `MERGE` / watermarks | **Streaming Tables** track incremental reads; **Materialized Views** refresh changing aggregates |
| **CDC & Quality** | Custom `MERGE` + manual quarantine tables | `AUTO CDC` (keys + sequence + delete handling) + Expectations (`retain` / `drop` / `fail`) |
| **External Side Effects** | **Put API posts / webhooks here** with idempotency keys & durable receipts | **Never** place external API calls inside a recomputable dataset definition |

**Combined Pattern:** Use a **Lakeflow Job** to orchestrate a **Lakeflow Pipeline** (Bronze/Silver/Gold) followed by downstream notification/export tasks.

---

## 4. Unity Catalog, Managed vs. External & Data Quality

### Why `GRANT SELECT` Isn't Enough
Unity Catalog lives at the **account/region metastore level**, above individual workspaces (so making someone a **Workspace Admin** still gives `INSUFFICIENT_PERMISSIONS`!). Every read resolves a 3-part name (`catalog.schema.table`) and checks **three gates in sequence**:
1. `USE CATALOG` on the catalog
2. `USE SCHEMA` on the schema
3. `SELECT` on the table/view

**Production debugging:** When an interactive notebook succeeds but a scheduled job fails, inspect `current_user()` — the scheduled job runs under a **service principal (`run_as`)**, not the developer. Always grant to **account-level groups** (never workspace-local groups) and scope to the exact tables needed (granting schema-wide `SELECT` on a 40-table schema when a job needs 2 exposes 38 extra tables + future ones).

### Managed vs. External Tables
- **Managed Table (default for new curated Delta tables):** Platform controls file lifecycle, Predictive Optimization, and cleanup.
- **External Table:** Required when another team/engine owns the storage lifecycle (e.g., partner-owned raw CSV landing zone). **Risk:** Dropping an external table leaves orphaned files on disk (`4 TB × 18 units/TB-mo = 72/mo` or `864/yr` wasted) and exposes direct cloud-path access outside table grants.

### The 4 Levels of Data Quality (Row Checks Can't See Missing Rows)
1. **Manual eyeballing** (catches nothing reliably).
2. **Delta Constraints** (`NOT NULL`, `CHECK`) — hard-stops the batch on any bad row.
3. **Lakeflow Expectations** — drops or quarantines bad rows while good rows keep flowing.
4. **Table-Level Monitoring (Freshness & Volume)** — catches an empty upstream feed where `25%` of orders never arrived (every landed row was valid, so Levels 2 & 3 stayed green for 5 days!).

---

## 5. Deploying Production Jobs with Databricks Asset Bundles (DABs)

Hand-clicking jobs in Dev and Prod guarantees drift (missing retries, half the workers, wrong catalog). Follow the 4-step DABs workflow:
1. **`databricks.yml` in Git** beside your code (tasks, dependencies, retries, schedules, compute, permissions — zero hardcoded secrets).
2. **Targets (`dev` / `prod`):** Share one job definition; override only environment-specific catalogs, run-as service principals, and capacity.
3. **`databricks bundle validate -t prod`:** Catches config errors (note: validation cannot prove runtime table grants — test data access under the `run_as` principal!).
4. **`databricks bundle deploy -t prod`:** Deploys via CI with short-lived federated OIDC credentials and locks the UI job against stray clicks. Bind pre-existing hand-built prod jobs to their resource ID before adopting, or Prod ends up with duplicate jobs.
