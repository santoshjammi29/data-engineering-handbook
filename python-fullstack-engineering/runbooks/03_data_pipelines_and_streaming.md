# Data Pipelines, Kafka, Spark, Databricks & ADF Runbooks (`RB-21` – `RB-30`)

> Operational runbooks for Kafka lag, schema drift, freshness SLAs, Spark OOM/skew, Databricks Lakeflow Jobs, streaming checkpoints, ADF, backfills, and Polars/DuckDB.

---

## RB-21: Kafka Consumer Lag and Partition Skew

- **Severity:** SEV-2 | **Domain:** Streaming / Kafka
- **Symptoms:** Consumer group offset lag grows monotonically; fraud/lakehouse dashboards trail real time by minutes or hours.
- **Detection Signals:** `kafka_consumergroup_lag > threshold`; single partition lagging while sibling partitions have `0` lag.
- **Impact:** Delayed fraud alerts, stale operational dashboards, risk of topic retention expiry causing data loss.
- **Likely Causes:** Hot partition key (e.g. omnibus `account_id`); slow downstream sink write; consumer rebalance storm; undersized consumer replica count.
- **Safe Diagnostic Commands:**
  ```bash
  kafka-consumer-groups.sh --bootstrap-server <broker> --describe --group <group-id>
  ```
- **Mitigation:** Scale consumer instances up to partition count; temporarily increase topic retention (`retention.ms`) to prevent unconsumed message deletion.
- **Recovery:** Optimize batch sink writes, tune `max.poll.interval.ms` / `max.poll.records`, and salt or isolate hot keys onto dedicated topics.
- **Validation:** Confirm consumer lag trends downward and returns below SLO (`< 5 seconds`) across all partitions.
- **Escalation Criteria:** Escalate to Streaming Platform Lead before increasing partition count (which alters key-to-partition hashing).
- **Prevention:** Monitor per-partition lag (not just sum), load-test consumer throughput, and avoid blocking calls inside poll loops.

---

## RB-22: Upstream Schema Drift and Contract Violation

- **Severity:** SEV-2 | **Domain:** Data Contracts
- **Symptoms:** Bronze-to-Silver ingestion job fails contract validation or routes >1% of rows to `silver_quarantine`.
- **Detection Signals:** Data contract validator alert (`MissingColumn`, `TypeMismatch`, `UnknownEnum`); quarantine row spike.
- **Impact:** Silver/Gold tables frozen at previous watermark; downstream analytics delayed (protected from silent corruption).
- **Likely Causes:** Upstream team renamed a column, changed string-to-int type, or introduced an undocumented currency/status code without version bump.
- **Safe Diagnostic Commands:**
  ```bash
  uv run python -m banking_platform.cli dq inspect-quarantine --limit 20
  ```
- **Mitigation:** Keep WAP gate closed so corrupt data does not pollute Gold; notify upstream data producer with exact failing schema diff.
- **Recovery:** Either have upstream revert breaking change or ship a backward-compatible Silver adapter + updated contract version, then replay Bronze/Quarantine partition.
- **Validation:** Confirm `Bronze_count == Silver_count + Quarantine_count` and quarantine delta drops to `0`.
- **Escalation Criteria:** Escalate to Data Governance Lead if upstream repeatedly violates SLA/contract agreements.
- **Prevention:** Enforce Schema Registry compatibility (`BACKWARD`) and CI contract diff tests in producer repos.

---

## RB-23: Missing or Stale Data SLA Breach

- **Severity:** SEV-2 | **Domain:** Data Freshness
- **Symptoms:** Gold regulatory or operations table lacks today's `business_date` partition past the 06:00 UTC SLA cutoff.
- **Detection Signals:** Freshness monitor alert (`now_utc - max_watermark > SLA`); Streamlit Control Centre shows stale-data warning badge.
- **Impact:** Analysts and executives view outdated metrics; risk of regulatory reporting delay.
- **Likely Causes:** Upstream file drop missed/delayed; Airflow/Databricks trigger paused; silent empty-file ingestion.
- **Safe Diagnostic Commands:**
  ```bash
  # Check latest partition watermark and orchestrator run history
uv run python -m banking_platform.cli dq freshness-report
  ```
- **Mitigation:** Display explicit `DATA STALE AS OF <timestamp>` banner in UI; verify whether upstream source actually delivered files.
- **Recovery:** Resume paused orchestrator or ingest late upstream drop; run idempotent partition backfill for missing `business_date`.
- **Validation:** Confirm new `business_date` partition passes row-count bounds and reconciliation gate.
- **Escalation Criteria:** Escalate to Upstream System Owner if source extract is >30 minutes late; notify Compliance if BCBS 239 cutoff is threatened.
- **Prevention:** Alert on upstream arrival deadlines (not just downstream job failure) and assert minimum expected row counts.

---

## RB-24: Spark Driver and Executor OOM (Exit 137)

- **Severity:** SEV-2 | **Domain:** PySpark / Databricks
- **Symptoms:** Spark job fails with `ExecutorLostFailure (Exit 137)` or `java.lang.OutOfMemoryError: Java heap space` on driver.
- **Detection Signals:** Spark UI shows high GC time (`> 20%`), executor container killed by YARN/K8s OOM killer, or driver heap pegged at 100%.
- **Impact:** Failed nightly ETL or risk aggregation pipeline.
- **Likely Causes:** Calling `.collect()` or `.toPandas()` on a large DataFrame (Driver OOM); overly large broadcast join; severe data skew on single executor; Python UDF memory bloat.
- **Safe Diagnostic Commands:**
  ```bash
  # Inspect Spark UI Stages -> Executors -> Memory / Spill metrics
databricks runs get-output <run-id>
  ```
- **Mitigation:** Retry job on a memory-optimized instance family (`Standard_E16ds_v5`) with `spark.sql.adaptive.enabled=true` as immediate relief.
- **Recovery:** Remove `.collect()`/`.toPandas()`, lower `autoBroadcastJoinThreshold` if broadcasting huge tables, replace Python UDFs with native Spark SQL/Photon, and fix skew (`RB-25`).
- **Validation:** Confirm job completes with zero executor losses, `< 5%` GC time, and zero disk spill.
- **Escalation Criteria:** Escalate to Staff Data Engineer if Photon/JVM native memory tuning (`spark.executor.memoryOverhead`) is required.
- **Prevention:** Enforce code-review ban on unbounded `.collect()`/`.toPandas()` and track Spark memory metrics per job.

---

## RB-25: Spark Shuffle Spill and Data Skew

- **Severity:** SEV-2 | **Domain:** PySpark / Performance
- **Symptoms:** Spark stage races to 199/200 tasks in 30 seconds, then stalls for 40 minutes on 1 straggler task with multi-GB shuffle spill.
- **Detection Signals:** Spark UI stage summary shows `Max Task Duration > 10x Median` and `Spill (Disk) > 0 GB`.
- **Impact:** Missed batch SLA and severe DBU cost waste while 99% of executors sit idle.
- **Likely Causes:** Skewed join/groupBy key (e.g., `NULL` account IDs, default placeholder `'UNKNOWN'`, or omnibus settlement accounts).
- **Safe Diagnostic Commands:**
  ```bash
  # Profile top skewed keys in Bronze/Silver table
# SELECT account_id, COUNT(*) FROM silver_tx GROUP BY 1 ORDER BY 2 DESC LIMIT 10
  ```
- **Mitigation:** Enable AQE skew join optimization (`spark.sql.adaptive.skewJoin.enabled=true`) and increase `spark.sql.shuffle.partitions`.
- **Recovery:** Filter/separate `NULL` or sentinel keys before join, apply salted keys for extreme skew, or switch to broadcast join if dimension table fits in memory.
- **Validation:** Verify max task duration is within `2x` of median and disk spill drops to `0 B`.
- **Escalation Criteria:** Escalate to Data Platform Architect if upstream key modeling itself needs redesign.
- **Prevention:** Profile key cardinality on new joins and enable AQE + Photon by default in DABs job templates.

---

## RB-26: Databricks Lakeflow Job and Cluster Failure

- **Severity:** SEV-2 | **Domain:** Databricks Platform
- **Symptoms:** Databricks Lakeflow Job / Spark Declarative Pipeline fails at cluster startup or mid-task.
- **Detection Signals:** Databricks Job failure webhook; cluster event log shows `CLOUD_PROVIDER_LAUNCH_FAILURE`, quota limit, or library install error.
- **Impact:** Delayed lakehouse refresh across downstream Silver/Gold tables.
- **Likely Causes:** Azure regional VM quota exhaustion; PyPI/wheel install timeout; expired Service Principal permissions; broken DABs bundle deploy.
- **Safe Diagnostic Commands:**
  ```bash
  databricks jobs get-run <run-id>
databricks clusters events <cluster-id>
  ```
- **Mitigation:** Use Databricks Job Repair Run (`repair-run`) to re-execute only failed tasks; switch to Serverless compute or fallback VM SKU pool.
- **Recovery:** Pin wheel dependencies inside Unity Catalog Volumes / private artifact feed; fix DABs YAML and redeploy via CI.
- **Validation:** Confirm repaired job reaches `TERMINATED / SUCCESS` and downstream DQ gates pass.
- **Escalation Criteria:** Escalate to Azure Cloud Ops for subscription vCPU quota increases.
- **Prevention:** Use Serverless Lakeflow Jobs or warm instance pools with pinned internal wheel artifacts.

---

## RB-27: Structured Streaming Checkpoint and State Failure

- **Severity:** SEV-1 | **Domain:** Streaming / Spark
- **Symptoms:** Structured Streaming job crashes immediately on restart with `IllegalStateException`, RocksDB state corruption, or incompatible stateful operator error.
- **Detection Signals:** Continuous streaming job restart loop; error referencing `/checkpoints/state/` or schema mismatch.
- **Impact:** Real-time ingestion or fraud pipeline halted; Kafka lag accumulating (`RB-21`).
- **Likely Causes:** Deploying a breaking change to a stateful aggregation/watermark on an existing checkpoint; manual deletion of checkpoint subdirectories; corrupted cloud storage write.
- **Safe Diagnostic Commands:**
  ```bash
  databricks runs get-output <run-id>
# Inspect checkpoint metadata (read-only) in ADLS Gen2 / UC Volume
  ```
- **Mitigation:** Roll back immediately to the previous known-good job artifact version if failure began right after a deploy.
- **Recovery:** If stateful schema evolution is required, execute blue-green streaming cutover with a fresh checkpoint starting from a verified Kafka offset/timestamp and deduplicated Delta `MERGE` sink.
- **Validation:** Verify streaming micro-batches progress cleanly, state memory is bounded, and zero duplicate rows land in Silver.
- **Escalation Criteria:** Escalate to Streaming Architect. **Privileged/Destructive:** Deleting a production checkpoint directory without an offset-recovery plan risks data loss or massive duplication.
- **Prevention:** Test stateful streaming upgrades against copied staging checkpoints in CI before production deploy.

---

## RB-28: Azure Data Factory Pipeline and IR Failure

- **Severity:** SEV-2 | **Domain:** Azure / ADF
- **Symptoms:** ADF Copy or Databricks Notebook activity fails with `UserError`, `SystemError`, or Self-Hosted Integration Runtime (SHIR) offline.
- **Detection Signals:** Azure Monitor ADF activity failure alert; SHIR node status `Unavailable`.
- **Impact:** On-premises or hybrid banking feeds fail to land in ADLS Gen2 Bronze.
- **Likely Causes:** SHIR VM crashed or lost network route; expired Managed Identity/Linked Service credential; upstream SFTP/SQL source timeout.
- **Safe Diagnostic Commands:**
  ```bash
  az datafactory pipeline-run query-by-factory --factory-name <adf> -g <rg> --last-updated-after <iso-ts>
  ```
- **Mitigation:** Fail over to secondary HA SHIR node; verify upstream SFTP/SQL reachability.
- **Recovery:** Restart/patch unhealthy SHIR node, refresh Linked Service Key Vault reference, and rerun failed ADF pipeline from failed activity.
- **Validation:** Confirm Bronze files land with expected byte size and checksum manifest.
- **Escalation Criteria:** Escalate to Hybrid Network / Windows Ops team for on-prem SHIR VM firewall or host issues.
- **Prevention:** Always deploy SHIR as a 2+ node HA cluster with automated health alerts and Managed Identity auth.

---

## RB-29: Failed Historical Backfill and Partition Partial Write

- **Severity:** SEV-2 | **Domain:** Data Engineering
- **Symptoms:** Multi-day historical backfill aborted midway, leaving some `business_date` partitions updated and others stale or duplicated.
- **Detection Signals:** Orchestrator backfill DAG partial failure; row-count jump or discrepancy across date range.
- **Impact:** Inconsistent historical time series and broken period-over-period comparisons.
- **Likely Causes:** Non-idempotent `append` mode instead of `replaceWhere`; transient cluster preemption midway through unpartitioned write.
- **Safe Diagnostic Commands:**
  ```bash
  # Check row counts by business_date to identify affected partitions
# SELECT business_date, COUNT(*) FROM gold_ledger GROUP BY 1 ORDER BY 1 DESC LIMIT 30
  ```
- **Mitigation:** Pause downstream consumers of affected date range; use Delta Time Travel (`RESTORE TABLE ... TO VERSION AS OF`) if partial corruption occurred.
- **Recovery:** Re-run backfill strictly per single `business_date` partition using atomic `replaceWhere` overwrite and automated DQ verification per date.
- **Validation:** Verify every backfilled `business_date` matches expected row counts and GL reconciliation totals.
- **Escalation Criteria:** Escalate to Data Platform Lead before running Delta `RESTORE` on shared Gold tables. **Privileged/Destructive:** Overwriting Gold history requires audit ticket.
- **Prevention:** Mandate atomic `replaceWhere` partition overwrites and idempotent date-parameterized pipelines.

---

## RB-30: Polars / DuckDB Sandbox Memory Exhaustion and Small-Files Storm

- **Severity:** SEV-3 | **Domain:** Python Data Engines
- **Symptoms:** DuckDB sandbox throws `Out of Memory Error: could not allocate block` or Polars scan takes 60s+ reading thousands of tiny Parquet files.
- **Detection Signals:** DuckDB query failure rate spike; ADLS/local folder contains >10,000 tiny `< 1 MB` Parquet files.
- **Impact:** Slow analyst sandbox queries or batch container OOMs.
- **Likely Causes:** Unbounded analyst cross-join; eager `pl.read_parquet` instead of `scan_parquet().collect(engine='streaming')`; uncompacted streaming micro-batch output files.
- **Safe Diagnostic Commands:**
  ```bash
  find datasets/ -name '*.parquet' | wc -l
du -sh datasets/
  ```
- **Mitigation:** Enforce DuckDB `memory_limit='512MB'`, `threads=2`, and `LIMIT 1000`; reject queries lacking date predicates on large views.
- **Recovery:** Run Parquet/Delta compaction (`OPTIMIZE`) targeting 128 MB–512 MB files; refactor eager Polars pipelines to lazy streaming.
- **Validation:** Verify analytical query latency drops `< 1s` and container RSS remains `< 60%` of limit.
- **Escalation Criteria:** Escalate to Data Architect if dataset size has crossed >100 GB single-node threshold (graduate to PySpark/Photon).
- **Prevention:** Schedule nightly `OPTIMIZE` / compaction jobs and enforce lazy Polars scans in code review.

---
