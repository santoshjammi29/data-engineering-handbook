# ClickHouse OLAP Internals & Comparison vs. DuckDB and Trino

> **Core Insight:** ClickHouse achieves sub-second analytics over billions of rows not by magic hardware, but by physically sorting data on disk via `MergeTree` (`ORDER BY` sparse primary index), pre-aggregating incrementally at write time (**Materialized Views**), and executing vectorized SIMD pipelines over compressed column blocks.

## 1. ClickHouse `MergeTree` Engine Internals

```mermaid
flowchart LR
    INS["Batch INSERT (10k–100k rows)"] --> PART1["Immutable Part A (Sorted by ORDER BY)"]
    INS2["Batch INSERT"] --> PART2["Immutable Part B (Sorted by ORDER BY)"]
    PART1 -->|"Background Compaction Merge"| MERGED["Larger Consolidated Part (A+B)"]
    PART1 -->|"Every 8,192 Rows"| IDX["primary.idx Sparse Index (Fits in RAM)"]
    PART1 -->|"Column Files"| COL["col.bin (LZ4 / ZSTD) + col.mrk2 Marks"]
```

### Key Architectural Mechanics
1. **Immutable Parts & Background Merges:** Every `INSERT` writes a new sorted directory (*part*). Never send single-row `INSERT`s (`1 row/query`) — batch `10,000–100,000` rows or use `async_insert = 1` so background merge threads are not overwhelmed by *Too many parts*.
2. **Sparse Primary Index (`primary.idx`):** Unlike B-Trees indexing every row, ClickHouse stores **1 index entry per granule** (default `index_granularity = 8,192` rows). For a 1-billion-row table, `primary.idx` has only ~122,000 entries and sits completely in RAM, letting queries binary-search directly to byte offsets via `.mrk2` mark files.
3. **Choosing `ORDER BY` (Sorting Key):**
   - Put **low-cardinality filter columns first** (`tenant_id, toDate(event_ts), event_type, user_id`) so range scans skip >95% of granules, while trailing high-cardinality columns improve LZ4/ZSTD run-length compression.
   - `PRIMARY KEY` defaults to `ORDER BY`; it does **not** enforce uniqueness!

### Specialized `MergeTree` Variants

| Engine | Behavior During Background Merge | Primary Use Case |
| :--- | :--- | :--- |
| **`MergeTree`** | Concatenates sorted parts | Immutable logs, clickstream, observability traces |
| **`ReplacingMergeTree(ver)`** | Deduplicates rows sharing the same `ORDER BY` key, keeping latest `ver` | CDC / upsert replication (always query with `FINAL` or `argMax` for exactness before merge finishes) |
| **`SummingMergeTree`** | Sums numeric non-key columns sharing the same `ORDER BY` key | High-volume counters & metric rollups |
| **`AggregatingMergeTree`** | Merges intermediate binary `AggregateFunction` states (`uniqState`, `quantileState`) | Exact/approximate rollups (`COUNT DISTINCT`, P95) via Materialized Views |

## 2. Sharding & Replication (`Distributed` + `ReplicatedMergeTree`)

- **Replication (High Availability):** `ReplicatedMergeTree` coordinates part metadata and leaderless/quorum replication via **ClickHouse Keeper** (built-in Raft coordinator replacing ZooKeeper).
- **Sharding (Horizontal Scale):** A `Distributed` table is a stateless router sitting over local `ReplicatedMergeTree` shards using a sharding key (e.g., `cityHash64(tenant_id)` or `rand()`). Put `Distributed` joins on matching sharding keys or use `GLOBAL IN` / `GLOBAL JOIN` carefully so workers do not broadcast huge intermediate tables unnecessarily.

## 3. Materialized Views vs. Projections

| Mechanism | When It Executes | What It Stores | Best For |
| :--- | :--- | :--- | :--- |
| **Materialized View (`TO target_table`)** | **Write time** (an `INSERT` trigger on the source part only, *not* a full-table scan!) | Separate destination table (often `AggregatingMergeTree`) | Pre-aggregating 10B raw events into 10M hourly/daily rollups |
| **Projection (`ALTER TABLE ... ADD PROJECTION`)** | **Write time + Merge time** inside the *same* table part; **selected transparently by query optimizer** | Alternate `ORDER BY` sort order or pre-aggregated mini-parts tied to source part lifecycle | Serving queries filtering on a column *not* leading the primary `ORDER BY` key while keeping single-table semantics and mutations consistent |

## 4. Join Memory & Execution Guardrails

ClickHouse excels at scans and star-schema lookups, whereas massive many-to-many distributed shuffles can hit RAM limits:
- Prefer **Dictionaries** (`CREATE DICTIONARY` in-memory hash/flat lookup) or **denormalized OBT** for fast dimension enrichment.
- When joining large tables, choose the join algorithm explicitly:
  - `hash` (default, fastest, must fit right-hand table in RAM).
  - `grace_hash` or `partial_merge` (spills partitions to disk cleanly instead of throwing `Memory limit exceeded` when `max_bytes_in_join` is exceeded).

## 5. ClickHouse vs. DuckDB vs. Trino

| Dimension | **ClickHouse** | **DuckDB** | **Trino** |
| :--- | :--- | :--- | :--- |
| **Deployment Model** | Stateful shared-nothing OLAP cluster (or Cloud) | **In-process embedded** single-node analytical engine (`pip install duckdb`) | Stateless **distributed MPP query federation** engine |
| **Storage Format** | Proprietary high-speed `MergeTree` parts (or Iceberg/S3 external reads) | `.duckdb` native columnar file or direct zero-copy scan of Parquet/Iceberg/CSV | Reads external **Iceberg / Delta / Hive / Postgres / Kafka** (owns no storage) |
| **Concurrency & Latency** | **100s–1,000s QPS** at 10–150 ms for customer-facing analytics & telemetry | High-throughput single-user / micro-batch analytical transforms (`100 MB–100 GB` local/S3) | Medium concurrency (`10–100` concurrent BI/ad-hoc queries across multi-TB lakehouse) |
| **Scale Sweet Spot** | Multi-TB to PB real-time dashboards, observability, event analytics | GBs to low TBs on a single beefy machine without cluster ops | Multi-TB to PB federated data lake joins across heterogeneous sources |
| **Writes & Streaming** | High-throughput streaming inserts + write-time Materialized Views | Single-writer ACID transactions; ultra-fast batch Parquet/Arrow exports | Batch/micro-batch Iceberg/Delta CTAS & MERGE; not built for 100k events/sec OLTP/streaming inserts |

## Cross-Links

- [SQL Track Home](../README.md)
- [OBT vs. Star Schema vs. Data Vault 2.0](../../data-system-design/docs/obt_vs_star_schema_vs_data_vault.md)
- [Databricks vs. Snowflake vs. Fabric](../../docs/databricks_vs_snowflake_vs_fabric.md)
