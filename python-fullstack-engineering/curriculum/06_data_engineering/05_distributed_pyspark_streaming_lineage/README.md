# 06.05 — Distributed PySpark, Streaming Checkpoints & OpenLineage

> **Navigation:** [Level 06](../README.md) · [← Medallion & SCD2](../04_medallion_scd_bitemporal_reconciliation/README.md) · [Level 07 →](../../07_cloud_platform_engineering/README.md)

## Cross-Track Deep Dives
This module bridges Python data engineering into distributed Spark/Databricks execution. For full PySpark notebooks and Delta Lake recipes, see:
- [`../../../../pyspark/README.md`](../../../../pyspark/README.md) — Production PySpark DataFrames, SQL, Structured Streaming & AQE
- [`../../../../databricks/README.md`](../../../../databricks/README.md) — Photon, Liquid Clustering, Lakeflow Jobs/SDP & Unity Catalog

## Objectives
- Diagnose **data skew** and apply deterministic **salting** to balance shuffle partitions.
- Choose between **Broadcast Hash Join (BHJ)** and **Sort-Merge Join (SMJ)** based on dimension table size and `autoBroadcastJoinThreshold`.
- Model **Structured Streaming** checkpoints, event-time watermarks, and late-data handling (drop vs side-output).
- Plan deterministic **replay / backfill** windows and emit **OpenLineage** `RunEvent` metadata payloads.

## Runnable Examples

```bash
uv run python curriculum/06_data_engineering/05_distributed_pyspark_streaming_lineage/distributed_pyspark_streaming_lineage.py
```

Functions in [`distributed_pyspark_streaming_lineage.py`](distributed_pyspark_streaming_lineage.py):
1. `example_skew_detection_and_salting` — Detects a hot partition key (> 80% volume) and redistributes it across `N` salt buckets.
2. `example_broadcast_vs_sort_merge_join_planner` — Estimates join strategy (BHJ vs SMJ) from table memory footprint and broadcast threshold.
3. `example_streaming_watermark_late_data_router` — Tracks event-time watermarks, updates checkpoint offsets, and routes late events to a side output.
4. `example_idempotent_backfill_window_planner` — Splits a multi-day regulatory backfill into idempotent `replaceWhere` daily partitions.
5. `example_openlineage_run_event_emitter` — Emits a schema-compliant OpenLineage `COMPLETE` `RunEvent` linking Bronze input to Silver output.
