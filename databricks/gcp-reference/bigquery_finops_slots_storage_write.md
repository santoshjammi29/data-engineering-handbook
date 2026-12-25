# BigQuery FinOps: Slots, Editions, Storage & Storage Write API

> **Navigation:** [GCP Reference](README.md) · [Pub/Sub & Dataflow vs. Kafka & Flink](pubsub_dataflow_beam_vs_kafka_flink.md) · [Cloud Composer](cloud_composer_orchestration.md)

Mastering BigQuery economics requires understanding **On-Demand vs. Editions Slot Reservations**, **Logical vs. Physical Storage billing**, **Partitioning & Clustering**, and replacing legacy streaming inserts with the **BigQuery Storage Write API**.

---

## 1. Compute Pricing: On-Demand vs. BigQuery Editions

| Model | Billing Unit | Baseline Rate / Mechanics | Best Fit |
| :--- | :--- | :--- | :--- |
| **On-Demand** | Bytes scanned (`TiB`) | **\$6.25 per TiB** scanned (first 1 TiB/month free; 10 MB min per referenced table) | Ad-hoc exploration, spiky low-volume BI, dev/test sandboxes |
| **Standard Edition** | Slot-hour (autoscaling only, max 1,600 slots/reservation) | Pay-as-you-go autoscaling in **50-slot increments**; no 1- or 3-year commitments | Departmental reporting, non-mission-critical ELT with variable load |
| **Enterprise Edition** | Slot-hour (baseline + autoscale + 1yr/3yr CUDs) | Adds **Materialized Views**, **Search Indexes**, **BI Engine**, **Row/Column security**, **Data Masking** | Production enterprise analytics needing predictable baseline + elastic bursts |
| **Enterprise Plus** | Slot-hour (baseline + autoscale + 1yr/3yr CUDs) | Adds **Multi-Region Managed Disaster Recovery**, **CMEK everywhere**, highest SLA & compliance | Regulated banking/healthcare workloads requiring automated cross-region failover |

### Slot FinOps Rules
1. **Break-Even Math**: A 100-slot Enterprise reservation running 1 hour costs ~\$6.00 (on-demand slot rate \$0.06/slot-hr). If your team executes heavy SQL scanning > 1 TiB/hour (\$6.25/TiB), **Slot Reservations** quickly undercut On-Demand pricing while capping runaway `SELECT *` costs (queries queue for slots instead of racking up surprise \$5,000 byte-scan bills).
2. **Enforce `require_partition_filter = TRUE` & `maximum_bytes_billed`**: On On-Demand projects, always set `maximum_bytes_billed` at the job/client level and `require_partition_filter = TRUE` on large tables so analysts cannot accidentally scan 5 years of unpartitioned logs.
3. **Avoid `LIMIT 10` Fallacy in On-Demand**: `SELECT * FROM huge_table LIMIT 10` still bills for scanning **all columns** across the entire table (or partition) because `LIMIT` does not prune columns or partitions. Always select explicit columns and filter on the partition column.

---

## 2. Logical vs. Physical Storage Billing

BigQuery splits storage into **Active** (modified in last 90 days) and **Long-Term** (untouched for 90 consecutive days — **50% cheaper**):

| Storage Billing Model | Measured On | Time Travel & Fail-Safe Included? | When It Wins |
| :--- | :--- | :--- | :--- |
| **Logical Storage** (Default) | **Uncompressed** logical bytes (~100 GB CSV/JSON equivalent) | **Yes** (Time Travel up to 7 days + 7-day Fail-Safe included free) | High-churn staging tables overwritten hourly (where Time Travel bytes > active physical bytes) |
| **Physical Storage** (Opt-in per dataset) | **Compressed** Capacitor columnar bytes on disk | **Billed separately** (Time Travel + Fail-Safe physical bytes count toward storage!) | Append-mostly / low-churn analytics tables with **high compression ratios (5x–12x)** (cuts storage bills 40–70%) |

> **FinOps Trap**: Never blindly switch an entire project to Physical Storage! If a staging table is `TRUNCATE`d and reloaded every 15 minutes, 7 days of Time Travel + 7 days of Fail-Safe retains **hundreds of historical copies** of compressed bytes, making Physical Storage *more* expensive than Logical Storage unless you lower `time_travel_window_hours` (minimum 48 hours).

---

## 3. Partitioning & Clustering Optimization

- **Partitioning** (coarse-grained physical directory split, max **10,000 partitions** per table): Use `DATE(event_ts)` or `TIMESTAMP_TRUNC(event_ts, DAY)` (or `HOUR` only for ultra-high-volume streaming). Avoid partitioning by high-cardinality integer IDs that exceed 10,000 partitions.
- **Clustering** (up to **4 columns**, e.g., `CLUSTER BY tenant_id, country, event_type`): Sorts Capacitor blocks inside each partition so BigQuery prunes blocks automatically. Unlike partitioning, clustering has **zero partition-count limit**, handles high-cardinality strings (`customer_id`), and undergoes **free automatic background re-clustering** by BigQuery.

---

## 4. BigQuery Storage Write API vs. Legacy `insertAll`

```mermaid
flowchart LR
    Prod["Dataflow / Kafka / App"] -->|"gRPC Protobuf Multiplexed"| Stream["Storage Write API"]
    Stream -->|"Default Stream (At-Least-Once, Free up to 2 TiB/mo)"| Table["BigQuery Table<br/>(Immediate Visibility)"]
    Stream -->|"Committed Stream (Exactly-Once Offsets)"| Table
    Stream -->|"Pending Stream (Batch Commit)"| Commit["CommitWriteStream<br/>(Atomic All-or-Nothing)"]
```

| Dimension | Legacy Streaming (`tabledata.insertAll`) | BigQuery **Storage Write API** |
| :--- | :--- | :--- |
| **Protocol & Format** | REST JSON over HTTP/1.1 | High-throughput **gRPC** with Protocol Buffers (or Arrow) |
| **Cost** | \$0.010 per 200,000 rows (~5x–10x more expensive at scale) | **First 2 TiB/month free**, then ~\$0.025 per GiB (typically **50%+ cheaper**) |
| **Delivery Guarantee** | Best-effort deduplication via `insertId` (1-min window, not strict) | **Strict Exactly-Once** via stream offsets (Committed) or atomic batch commit (Pending) |
| **Schema & Throughput** | Higher serialization overhead; soft limits | Built-in schema evolution notification + multi-GB/s throughput |

### Storage Write API Modes
1. **Default Stream**: Lowest setup friction, at-least-once delivery, immediate visibility — ideal for event telemetry where downstream queries deduplicate or tolerate rare duplicates.
2. **Committed Stream**: Supports **exact stream offsets** so Dataflow/Flink checkpoints achieve true end-to-end **exactly-once** streaming without duplicate rows.
3. **Pending Stream**: Buffers gigabytes across parallel workers and calls `FinalizeWriteStream` + `BatchCommitWriteStreams` to make an entire multi-worker batch visible **atomically** (ideal replacement for `LOAD` jobs when strict all-or-nothing batch visibility is required).
