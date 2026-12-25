# Cloud Pub/Sub & Dataflow (Apache Beam) vs. Kafka & Flink

> **Navigation:** [GCP Reference](README.md) · [BigQuery FinOps & Storage Write API](bigquery_finops_slots_storage_write.md) · [Cloud Composer](cloud_composer_orchestration.md)

Direct architectural translation between GCP's serverless streaming stack (**Cloud Pub/Sub + Dataflow / Apache Beam**) and open-source / lakehouse streaming (**Apache Kafka + Apache Flink + Apache Iceberg**).

---

## 1. Pub/Sub & Dataflow Architecture vs. Kafka & Flink

```mermaid
flowchart LR
    subgraph GCP["GCP Serverless Streaming"]
        Pub["Publishers"] -->|"Ordering Key (Optional)"| Topic["Cloud Pub/Sub Topic"]
        Topic -->|"Ack Deadline + Retry"| Sub["Pull / BigQuery / GCS Subscription"]
        Sub -->|"Exceeded Max Attempts"| DLQ1["Pub/Sub Dead-Letter Topic"]
        Sub -->|"Unbounded PCollection"| Beam["Cloud Dataflow (Beam Runner v2)<br/>(Watermarks + Triggers)"]
        Beam -->|"Storage Write API"| BQ["BigQuery / BigLake Iceberg"]
    end

    subgraph OSS["Open Lakehouse Streaming"]
        KProd["Producers"] -->|"Partition Key"| KTopic["Kafka Topic (Partitions)"]
        KTopic -->|"Consumer Group Offsets"| Flink["Apache Flink<br/>(RocksDB State + Checkpoints)"]
        Flink -->|"Invalid Records"| DLQ2["Kafka DLQ Topic"]
        Flink -->|"Two-Phase Commit Sink"| Ice["Apache Iceberg / Delta"]
    end
```

---

## 2. Cloud Pub/Sub Mechanics vs. Apache Kafka

| Capability | Google Cloud Pub/Sub | Apache Kafka |
| :--- | :--- | :--- |
| **Scaling Model** | **Serverless, partitionless** (auto-scales to GB/s; zero broker/partition sizing) | **Partitioned log** (throughput scales by partition count and broker cluster) |
| **Message Retention** | Up to **31 days** (default 7 days; supports replay via `Seek` to timestamp/snapshot) | Configurable per topic (days, weeks, or infinite compacted topics) |
| **Ordering Guarantee** | Unordered by default; enable **Ordering Keys** (per-region endpoint; **1 MB/s** limit per ordering key) | Strict total order **per partition** via `partition_key` hash |
| **Consumer Model** | **Subscriptions**: Pull (Dataflow/clients), Push (HTTPS), **BigQuery Subscription**, **Cloud Storage Subscription** (zero-compute direct sink!) | Consumer Groups tracking offsets (`__consumer_offsets`); Kafka Connect for direct sinks |
| **Acknowledgment & DLQ** | Per-message `ackId` + `ack_deadline` (10s–600s); built-in **Dead-Letter Topic** after `max_delivery_attempts` (5–100) | Offset commit per partition (`enable.auto.commit=false`); DLQ implemented in consumer/Connect |

### Critical Pub/Sub Gotchas
1. **Ack Deadline Expiration Loops**: If a worker takes 90 seconds to process a heavy message while `ack_deadline = 30s`, Pub/Sub assumes the worker died and redelivers the same message repeatedly. Fix: use client-library **lease extension** (`max_lease_duration`) or push heavy work to async storage.
2. **Ordering Key Head-of-Line Blocking**: Enabling ordering keys forces sequential delivery per key *and* stalls the key on NACK/failure until resolved. Only enable ordering keys when business logic strictly requires in-order updates (e.g., stateful CDC per `order_id`), and pair with a DLQ so one poison message doesn't block a key forever.

---

## 3. Dataflow / Apache Beam vs. Apache Flink

| Concept | Cloud Dataflow (Apache Beam) | Apache Flink |
| :--- | :--- | :--- |
| **Dataset Abstraction** | **`PCollection`** (unified bounded batch + unbounded stream) | **`DataStream` / Table API** (unified streaming-first engine) |
| **Transforms** | `ParDo` (`DoFn`), `GroupByKey`, `Combine` (partial combiner before shuffle), `CoGroupByKey` | `map`/`flatMap`, `keyBy`, `KeyedProcessFunction`, `AggregateFunction` |
| **Event-Time Windowing** | `FixedWindows`, `SlidingWindows`, `Sessions` + **Watermarks** + **Triggers** (`AfterWatermark`, `withAllowedLateness`) | `TumblingEventTimeWindows`, `SlidingEventTimeWindows`, `SessionWindows` + `WatermarkStrategy` + `sideOutputLateData` |
| **State & Shuffle Engine** | **Streaming Engine** (offloads state & shuffle out of worker VMs onto GCP backend) + **Dataflow Shuffle** (batch) | Embedded **RocksDB** state backend + periodic checkpoints to S3/GCS |
| **Container & Multi-Lang** | **Runner v2** (portable Fn API supporting Python + Java cross-language transforms such as Java BigQuery/Kafka IOs inside Python Beam!) | Native JVM (Java/Scala) + PyFlink |
| **Autoscaling** | **Horizontal Autoscaling** + **Right Fitting** (FlexRS for batch) + **Vertical Autoscaling** (Prime) | Kubernetes Operator / Reactive Mode |

### Apache Beam Late-Data & Trigger Pattern (Python)
```python
import apache_beam as beam
from apache_beam import window
from apache_beam.transforms.trigger import AccumulationMode, AfterProcessingTime, AfterWatermark

windowed_metrics = (
    events
    | "AssignEventTime" >> beam.Map(lambda e: window.TimestampedValue(e, e["event_epoch"]))
    | "Fixed5MinWindowWithLateness" >> beam.WindowInto(
        window.FixedWindows(300),
        trigger=AfterWatermark(
            early=AfterProcessingTime(30),
            late=AfterProcessingTime(60),
        ),
        allowed_lateness=3600,  # Accept events up to 1 hour late
        accumulation_mode=AccumulationMode.ACCUMULATING,
    )
    | "KeyByTenant" >> beam.Map(lambda e: (e["tenant_id"], e["amount_usd"]))
    | "SumPerTenant" >> beam.CombinePerKey(sum)
)
```

---

## 4. FinOps & Reliability Checklist for Dataflow

1. **Always Enable Streaming Engine + Runner v2**: Moving state storage off worker local SSDs lets Dataflow downscale workers rapidly during off-peak hours and unlocks cross-language Java connectors from Python pipelines.
2. **Use `CombinePerKey` Instead of `GroupByKey` for Associative Aggregations**: `CombinePerKey` performs map-side partial aggregation on workers before shuffling across the network, cutting shuffle bytes by 10–100x.
3. **Bypass Dataflow Completely for Raw Landing**: If you only need raw Pub/Sub JSON/Avro landed into BigQuery or GCS Parquet without complex Beam windowing, use **Pub/Sub BigQuery Subscriptions** or **Cloud Storage Subscriptions** — zero Dataflow worker VMs required!
4. **Update vs. Drain Streaming Pipelines**: Use `--update` (with compatible coder/transform step names) for in-place state-preserving upgrades; use **Drain** when changing windowing/state schemas so in-flight windows flush cleanly before stopping.
