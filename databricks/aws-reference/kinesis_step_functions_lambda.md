# Kinesis, Step Functions & AWS Lambda Streaming & Orchestration

> **Navigation:** [AWS Reference](README.md) · [S3, Glue & Athena vs. Unity Catalog](s3_glue_athena_vs_unity_catalog.md) · [DEA-C01 Blueprint](dea_c01_exam_blueprint.md)

Design patterns, throughput math, and failure-mode guardrails for serverless ingestion and orchestration on AWS (**Kinesis Data Streams**, **Amazon Data Firehose**, **AWS Step Functions**, and **AWS Lambda**).

---

## 1. Kinesis Data Streams vs. Amazon Data Firehose

```mermaid
flowchart LR
    App["Producers (IoT / Microservices)"] -->|"PutRecords / KPL"| KDS["Kinesis Data Streams<br/>(Shards / On-Demand)"]
    KDS -->|"EFO (2 MB/s per Consumer)"| Flink["Managed Service for<br/>Apache Flink / Spark"]
    KDS -->|"Event Source Mapping"| Lam["AWS Lambda Consumer"]
    KDS -->|"Direct Stream Source"| FH["Amazon Data Firehose<br/>(Buffer: 60-900s or 1-128 MB)"]
    FH -->|"Parquet + Partitioning"| S3["Amazon S3 Lakehouse"]
    Lam -->|"On Failure"| DLQ["SQS DLQ / S3 Error Prefix"]
```

| Dimension | Amazon Kinesis Data Streams (KDS) | Amazon Data Firehose |
| :--- | :--- | :--- |
| **Role** | Durable, ordered **streaming log** (24h default, up to 365 days retention) | Fully managed **delivery pipeline** (zero shard management) |
| **Throughput Unit** | **Shard**: **1 MB/s or 1,000 records/s IN**; **2 MB/s OUT** (shared across standard consumers) | Auto-scales transparently to GB/s; buffered by size (1–128 MB) and interval (60–900s) |
| **Capacity Modes** | **Provisioned** (fixed shard count; split/merge shards) vs **On-Demand** (auto-scales up to 200 MB/s+) | Fully serverless (pay per GB ingested + format conversion/dynamic partitioning) |
| **Consumer Fan-Out** | Standard polling shares 2 MB/s/shard; **Enhanced Fan-Out (EFO)** gives *each* registered consumer a dedicated **2 MB/s** HTTP/2 push pipe (~70 ms latency) | Delivers directly to S3, Redshift, OpenSearch, Snowflake, Iceberg Tables |
| **Inline Transform** | Consumer code (Lambda, Flink, Databricks Structured Streaming) | Optional Lambda transformation + built-in JSON-to-Parquet/ORC conversion |

### Critical Kinesis Gotchas (`DEA-C01` Exam Traps)
1. **Hot Partition Key (`ProvisionedThroughputExceededException`)**: Sending 5,000 records/s with the same `PartitionKey` (e.g., `"default"` or a single mega-tenant ID) saturates *one* shard (1 MB/s / 1,000 rec/s limit) even when the stream has 50 shards. Fix: append a random salt or composite key (`customer_id#hash_bucket`) when strict global ordering across all keys is unnecessary.
2. **KPL Aggregation vs. Consumer Deaggregation**: **Kinesis Producer Library (KPL)** packs multiple small user records into a single 1 MB Kinesis record to maximize throughput and cut `PUT` unit cost. Consumers using raw `boto3` or custom Lambda *must* use the KCL / `aws_kinesis_agg` deaggregator (Lambda's native Kinesis ESM automatically deaggregates KPL records in standard runtimes when configured, or requires explicit handling if custom-serialized).

---

## 2. AWS Lambda Event-Source Mapping (ESM) & Poison-Pill Defense

When Lambda polls Kinesis Data Streams or DynamoDB Streams:
- **Parallelization Factor (`1` to `10`)**: Allows up to 10 concurrent Lambda invocations *per shard* (ordered within each PartitionKey hash), breaking the 1-Lambda-per-shard bottleneck without resharding.
- **Batch Window & Batch Size**: Set `MaximumBatchingWindowInSeconds` (e.g., 5–30s) + `BatchSize` (up to 10,000) to amortize cold starts and downstream DB writes.
- **Bisect on Function Error (`BisectBatchOnFunctionError = true`) + `MaximumRetryAttempts` + `OnFailure` Destination**: Without these, a single malformed "poison pill" record crashes the batch and blocks the entire shard until retention expires! Bisecting splits the failing batch in half recursively until the single bad record is isolated and routed to an SQS DLQ or S3 failure bucket, while valid records succeed.
- **`ReportBatchItemFailures`**: Always return `{"batchItemFailures": [{"itemIdentifier": seq_num}]}` so Lambda retries only from the failed sequence number instead of re-processing already committed records in the batch.

---

## 3. AWS Step Functions: Standard vs. Express Workflows

| Feature | Step Functions **Standard** | Step Functions **Express** |
| :--- | :--- | :--- |
| **Execution Semantics** | **Exactly-once** workflow execution (state transitions persisted) | **At-least-once** (Sync Express) / Asynchronous high-rate |
| **Max Duration** | **1 year** | **5 minutes** |
| **Billing Model** | Per **state transition** (\$0.025 per 1,000 transitions) | Per **execution count + duration/memory** (much cheaper at > 100k events/min) |
| **Integrations** | Full `.sync` (wait for Glue/EMR/Athena/ECS job completion) + `.waitForTaskToken` (human/async callbacks) | Ideal for Lambda/API/IoT microservices, rapid fan-out |
| **Scale Patterns** | **Distributed Map (`ItemReader` on S3)** processes up to 10,000 concurrent child executions over millions of S3 objects | High-throughput streaming micro-workflows |

### Step Functions Resilience Pattern
```json
{
  "StartAt": "RunGlueSilverJob",
  "States": {
    "RunGlueSilverJob": {
      "Type": "Task",
      "Resource": "arn:aws:states:::glue:startJobRun.sync",
      "Parameters": { "JobName": "silver_orders_merge" },
      "Retry": [
        {
          "ErrorEquals": ["Glue.ConcurrentRunsExceededException", "States.TaskFailed"],
          "IntervalSeconds": 30,
          "MaxAttempts": 3,
          "BackoffRate": 2.0
        }
      ],
      "Catch": [
        {
          "ErrorEquals": ["States.ALL"],
          "ResultPath": "$.errorInfo",
          "Next": "NotifyOpsSns"
        }
      ],
      "End": true
    }
  }
}
```
> **FinOps Trap**: Putting a tight polling loop (`Wait 5s -> CheckGlueStatus -> Choice`) in a **Standard** Step Function burns 2 state transitions every 5 seconds! Always use **`.sync` optimized integrations** (`glue:startJobRun.sync`, `athena:startQueryExecution.sync`, `emr-containers:startJobRun.sync`) so Step Functions waits natively with **zero polling transition charges**.
