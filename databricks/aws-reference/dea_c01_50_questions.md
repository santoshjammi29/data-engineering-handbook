# AWS Certified Data Engineer – Associate (`DEA-C01`) 50-Question Scenario Drill Set

> **Navigation:** [AWS Reference](README.md) · [DEA-C01 Exam Blueprint](dea_c01_exam_blueprint.md) · [S3, Glue & Athena vs. UC](s3_glue_athena_vs_unity_catalog.md) · [Kinesis, Step Functions & Lambda](kinesis_step_functions_lambda.md)

Complete 50-question scenario drill set (`DEA-01` through `DEA-50`) aligned to the 4 `DEA-C01` exam domains:
- **Domain 1 — Data Ingestion and Transformation (34%)**: `DEA-01` – `DEA-17` (17 questions)
- **Domain 2 — Data Store Management (26%)**: `DEA-18` – `DEA-30` (13 questions)
- **Domain 3 — Data Operations and Support (22%)**: `DEA-31` – `DEA-41` (11 questions)
- **Domain 4 — Data Security and Governance (18%)**: `DEA-42` – `DEA-50` (9 questions)

---

## Domain 1: Data Ingestion and Transformation (`DEA-01` – `DEA-17`)

### `DEA-01`
A telemetry platform ingests 15,000 JSON events per second from IoT devices and needs them written directly to Amazon S3 in Apache Parquet format partitioned by `event_date` and `region` without writing custom consumer or buffering code. Which AWS service configuration satisfies this with minimal operational overhead?
- **A.** Amazon Kinesis Data Streams with a custom EC2 Python consumer writing Parquet via PyArrow
- **B.** Amazon Data Firehose with Dynamic Partitioning and built-in JSON-to-Parquet record format conversion
- **C.** Amazon SQS Standard queue polled by an AWS Step Functions Express Workflow
- **D.** AWS Glue Crawler triggered every 60 seconds via Amazon EventBridge
- **Answer:** **B**
- **Rationale:** Amazon Data Firehose is a serverless delivery stream that natively buffers streaming JSON, extracts partition keys via Dynamic Partitioning, and converts records to Parquet/ORC using an AWS Glue Data Catalog schema without custom consumer code.

### `DEA-02`
Four independent downstream analytics applications must each read the same Amazon Kinesis Data Streams stream concurrently at 1.5 MB/s per shard with end-to-end delivery latency under 100 ms. Standard consumers are experiencing `ProvisionedThroughputExceededException` on `GetRecords`. What is the most appropriate fix?
- **A.** Enable Enhanced Fan-Out (EFO) and register each consumer independently
- **B.** Double the Kinesis shard retention period from 24 hours to 48 hours
- **C.** Replace Kinesis Data Streams with Amazon SNS FIFO topics
- **D.** Reduce producer `PutRecords` batch size to 1 record per call
- **Answer:** **A**
- **Rationale:** Standard Kinesis consumers share a single 2 MB/s per-shard read quota (4 × 1.5 MB/s = 6 MB/s > 2 MB/s). Enhanced Fan-Out gives each registered consumer a dedicated 2 MB/s HTTP/2 push pipe (~70 ms latency).

### `DEA-03`
An application writes clickstream records to a 10-shard Kinesis Data Stream using `customer_tier` (`"FREE"` or `"PAID"`) as the partition key. Ninety percent of traffic is `"FREE"`, causing throttling errors even though overall stream throughput is 3 MB/s. How should the engineer resolve the throttling?
- **A.** Increase the Lambda consumer batch size to 10,000
- **B.** Switch the partition key to a high-cardinality composite key (e.g., `customer_id#random_suffix`)
- **C.** Enable Kinesis Data Streams server-side KMS encryption
- **D.** Add an S3 Gateway VPC Endpoint in the consumer VPC
- **Answer:** **B**
- **Rationale:** A low-cardinality partition key routes 90% of traffic onto a single shard, exceeding the 1 MB/s or 1,000 records/s per-shard write limit. A high-cardinality key distributes writes evenly across all 10 shards.

### `DEA-04`
An AWS Lambda function polling a Kinesis Data Stream fails repeatedly whenever a single malformed JSON payload arrives, stalling the entire shard until data expires. Which Event Source Mapping (ESM) configuration isolates bad payloads without halting valid records?
- **A.** Set `ParallelizationFactor` to 10 and disable retries
- **B.** Enable `BisectBatchOnFunctionError`, configure `MaximumRetryAttempts`, and attach an SQS/SNS `OnFailure` destination
- **C.** Switch the Lambda memory allocation from 512 MB to 10,240 MB
- **D.** Replace the Lambda ESM with an S3 Event Notification
- **Answer:** **B**
- **Rationale:** `BisectBatchOnFunctionError` recursively splits failing Kinesis batches in half until the poison-pill record is isolated and routed to the `OnFailure` DLQ after `MaximumRetryAttempts` expires, unblocking the shard.

### `DEA-05`
A data engineering team wants to migrate a 4 TB on-premises PostgreSQL database to an Amazon S3 data lake with an initial historical snapshot followed by continuous low-latency replication of inserts, updates, and deletes (CDC). Which service provides this natively?
- **A.** AWS DataSync
- **B.** AWS Snowball Edge
- **C.** AWS Database Migration Service (AWS DMS) using Full Load + CDC to an S3 Parquet target
- **D.** Amazon AppFlow
- **Answer:** **C**
- **Rationale:** AWS DMS supports heterogeneous Full Load plus ongoing Change Data Capture (reading PostgreSQL WAL logical replication) and writes CDC Parquet files with an operation indicator column (`Op`: I/U/D) directly to S3.

### `DEA-06`
A PySpark AWS Glue ETL job reads millions of tiny 5 KB JSON files from S3 (`s3://raw-events/2026/`) and suffers from severe driver OOM and S3 `LIST` latency. Which Glue optimization specifically targets the small-file overhead during ingestion?
- **A.** Enable Glue DynamicFrame grouping (`groupFiles: "inPartition"`, `groupSize`)
- **B.** Switch the Glue worker type from `G.2X` to `G.025X`
- **C.** Disable S3 versioning on the destination bucket
- **D.** Run `MSCK REPAIR TABLE` inside the Spark driver loop
- **Answer:** **A**
- **Rationale:** AWS Glue's `groupFiles` and `groupSize` options coalesce hundreds of thousands of small S3 files into balanced Spark tasks inside the reader, slashing driver metadata overhead and task scheduling latency.

### `DEA-07`
An AWS Glue PySpark job configured with Job Bookmarks (`--job-bookmark-option job-bookmark-enable`) re-processes the exact same S3 files on every scheduled run. What is the most likely root cause in the script?
- **A.** The script reads data via `spark.read.parquet()` instead of `glueContext.create_dynamic_frame.from_catalog(..., transformation_ctx=...)` or omits `job.commit()`
- **B.** The S3 bucket uses SSE-S3 instead of SSE-KMS
- **C.** The Glue Data Catalog database name contains underscores
- **D.** The Glue job uses Worker Type `G.1X` instead of `Standard`
- **Answer:** **A**
- **Rationale:** Glue Job Bookmarks track state using `transformation_ctx` on Glue `DynamicFrame` sources and persist watermark updates only when `job.commit()` executes at job completion.

### `DEA-08`
An orchestration pipeline must trigger an AWS Glue ETL job that runs for 3 hours, wait for completion, run an Amazon Athena `INSERT INTO` query, and pause for a manual finance sign-off via email link before publishing Gold tables. Which workflow engine and pattern fits best?
- **A.** AWS Step Functions Express Workflow polling Glue every 5 seconds
- **B.** AWS Step Functions Standard Workflow using `.sync` integrations (`glue:startJobRun.sync`, `athena:startQueryExecution.sync`) and `.waitForTaskToken`
- **C.** Amazon EventBridge Scheduler firing fixed cron rules 4 hours apart
- **D.** Amazon SQS FIFO queue triggering AWS Lambda synchronously
- **Answer:** **B**
- **Rationale:** Standard Workflows support executions up to 1 year, avoid polling charges via `.sync` service integrations, and natively pause indefinitely for external human approvals using `.waitForTaskToken`.

### `DEA-09`
A real-time analytics team needs stateful 5-minute tumbling window aggregations with late-arriving event watermarks over an Amazon MSK (Managed Streaming for Apache Kafka) topic, outputting results to Apache Iceberg tables on S3. Which managed compute service is purpose-built for this?
- **A.** Amazon Managed Service for Apache Flink
- **B.** AWS Glue Crawler
- **C.** Amazon Athena Saved Queries
- **D.** AWS Transfer Family
- **Answer:** **A**
- **Rationale:** Amazon Managed Service for Apache Flink executes continuous stateful stream processing (event-time windows, watermarks, RocksDB state checkpoints) over MSK/Kinesis and writes Iceberg/S3 natively.

### `DEA-10`
A SaaS operations team needs a no-code scheduled integration to pull Salesforce `Opportunity` and Zendesk `Ticket` incremental updates into Amazon S3 every hour with built-in field mapping and KMS encryption. Which AWS service should they choose?
- **A.** Amazon AppFlow
- **B.** AWS Direct Connect
- **C.** Amazon Kinesis Video Streams
- **D.** AWS Storage Gateway
- **Answer:** **A**
- **Rationale:** Amazon AppFlow is a fully managed SaaS integration service with native incremental connectors for Salesforce, Zendesk, ServiceNow, and SAP that writes encrypted Parquet/JSON to S3 or Redshift.

### `DEA-11`
A Step Functions workflow must iterate over 1.2 million S3 CSV files in parallel (up to 2,000 concurrent Lambda processors) and write summary manifests back to S3 without exceeding the 25,000-event execution history limit. Which Step Functions state should be used?
- **A.** Inline `Map` state with `MaxConcurrency = 40`
- **B.** Distributed `Map` state with `ItemReader` targeting S3 object list and `MaxConcurrency = 2000`
- **C.** Nested `Parallel` branches hardcoded per prefix
- **D.** `Wait` loop incrementing a counter variable
- **Answer:** **B**
- **Rationale:** Step Functions Distributed Map natively lists S3 buckets/manifests via `ItemReader`, spawns up to 10,000 parallel child workflow executions, and isolates each child's history from the parent's 25,000-event limit.

### `DEA-12`
A company uses Amazon MSK for Kafka ingestion and wants to eliminate consumer code for landing raw Kafka messages into S3 as compressed Parquet files. Which MSK capability solves this with zero custom consumer infrastructure?
- **A.** MSK Connect with an S3 Sink Connector
- **B.** MSK Replicator
- **C.** Amazon S3 Transfer Acceleration
- **D.** AWS Glue Schema Registry alone
- **Answer:** **A**
- **Rationale:** MSK Connect runs fully managed Kafka Connect clusters (such as the S3 Sink Connector) that automatically scale workers and write partitioned Parquet/Avro files to S3 without custom consumer applications.

### `DEA-13`
A Glue PySpark job joins a 2 TB `fact_orders` table with a 40 MB `dim_stores` lookup table and experiences heavy network shuffle and executor spill. What is the fastest Spark optimization inside the Glue job?
- **A.** Wrap `dim_stores` with `F.broadcast(dim_stores)` to perform a broadcast hash join
- **B.** Repartition `dim_stores` into 2,000 partitions
- **C.** Enable `spark.sql.cartesianProduct.enabled = true`
- **D.** Write both tables as uncompressed CSV before joining
- **Answer:** **A**
- **Rationale:** Broadcasting the 40 MB dimension table sends a read-only copy to every executor, eliminating the expensive network shuffle of the 2 TB fact table.

### `DEA-14`
An ingestion pipeline receives nested JSON arrays inside `order_items` and must flatten each array element into separate rows inside an AWS Glue DynamicFrame job before writing to Redshift. Which DynamicFrame transform performs this flattening?
- **A.** `Relationalize.apply()`
- **B.** `DropNullFields.apply()`
- **C.** `ResolveChoice.apply()`
- **D.** `SplitFields.apply()`
- **Answer:** **A**
- **Rationale:** `Relationalize.apply()` flattens nested JSON structs and explodes nested arrays into normalized relational child tables/DataFrames suitable for Redshift or RDS loading.

### `DEA-15`
A team writes a high-throughput Java producer sending 8,000 small 200-byte telemetry events/sec to Kinesis Data Streams and wants to minimize `PutRecord` API costs and shard write-request saturation. Which approach is optimal?
- **A.** Use the Kinesis Producer Library (KPL) with record aggregation enabled
- **B.** Send each 200-byte event synchronously via `PutRecord` in a single thread
- **C.** Convert the stream to Amazon S3 Glacier Deep Archive
- **D.** Use AWS CloudFormation StackSets per event
- **Answer:** **A**
- **Rationale:** KPL aggregates multiple small user records into larger Kinesis payload blocks (up to 1 MB) and batches them via `PutRecords`, dramatically cutting `PUT` Payload Unit charges and HTTP round-trips while respecting per-shard 1,000 records/s limits.

### `DEA-16`
During a rolling deployment, an upstream microservice starts emitting a new optional column `device_os` and occasionally sends `price` as a string `"19.99"` instead of a double in JSON payloads read by AWS Glue DynamicFrames. Which Glue transform resolves ambiguous mixed column types?
- **A.** `ResolveChoice.apply()` (e.g., `cast:double` or `make_cols`)
- **B.** `Filter.apply()`
- **C.** `Spigot.apply()`
- **D.** `Map.apply()` without schema casting
- **Answer:** **A**
- **Rationale:** Glue's `ResolveChoice` explicitly handles schema choice ambiguities (such as string vs double) by casting, picking a type, or splitting into separate typed columns instead of failing downstream Parquet writes.

### `DEA-17`
An AWS Lambda function processing Kinesis Data Streams events uses `ReportBatchItemFailures` and encounters a transient DynamoDB throttling error on record #42 out of a batch of 100 records (records #1–#41 succeeded). What should the Lambda handler return?
- **A.** Throw an unhandled exception so all 100 records are replayed
- **B.** Return `{"batchItemFailures": [{"itemIdentifier": "<seq_num_42>"}]}`
- **C.** Return HTTP 200 with an empty object `{}`
- **D.** Delete the Kinesis shard via `DeleteStream`
- **Answer:** **B**
- **Rationale:** Returning the failed record's sequence number in `batchItemFailures` tells Lambda ESM to checkpoint records #1–#41 and retry starting cleanly from record #42.

---

## Domain 2: Data Store Management (`DEA-18` – `DEA-30`)

### `DEA-18`
An Amazon Athena query scans a daily-partitioned S3 table spanning 5 years (`year/month/day`, ~180,000 partitions registered in Glue Data Catalog). Query planning time alone exceeds 25 seconds before any data is scanned. How can the team eliminate catalog partition lookup latency?
- **A.** Run `MSCK REPAIR TABLE` before every Athena query
- **B.** Configure Athena Partition Projection (`projection.enabled = true`) in table properties
- **C.** Convert Parquet files to uncompressed JSON lines
- **D.** Move the data from S3 Standard to S3 Glacier Flexible Retrieval
- **Answer:** **B**
- **Rationale:** Partition Projection computes S3 partition locations in memory from configured date/range patterns, bypassing Glue `GetPartitions` API calls completely and cutting planning overhead from tens of seconds to milliseconds.

### `DEA-19`
A data lake stores 80 TB of compliance audit logs in S3. Auditors query logs from the last 30 days frequently; logs aged 31–365 days are queried only twice a quarter but require **millisecond** query availability in Athena when needed; logs older than 365 days only need retrieval within 5 hours once a year. Which S3 Lifecycle policy minimizes cost?
- **A.** Keep all 80 TB in S3 Standard indefinitely
- **B.** Transition to S3 Glacier Instant Retrieval at day 31, and S3 Glacier Flexible Retrieval at day 365
- **C.** Transition directly to S3 Glacier Deep Archive at day 31
- **D.** Transition to S3 One Zone-IA at day 1
- **Answer:** **B**
- **Rationale:** Glacier Instant Retrieval provides millisecond access (compatible with Athena SQL) at much lower storage cost for quarterly reads, while Glacier Flexible Retrieval cuts cost further after 365 days when 5-hour async restore is acceptable.

### `DEA-20`
An enterprise Redshift cluster uses `DC2.8xlarge` nodes and is running out of local SSD storage, forcing the team to add expensive compute nodes even though CPU utilization is only 20%. Which migration yields independent storage scaling and lower cost?
- **A.** Migrate to Amazon Redshift `RA3` nodes (or Redshift Serverless) backed by Redshift Managed Storage
- **B.** Switch from `DC2.8xlarge` to `DC2.large` with 10x more nodes
- **C.** Disable columnar compression (`ENCODE RAW`) on all tables
- **D.** Move Redshift tables into Amazon ElastiCache Redis
- **Answer:** **A**
- **Rationale:** Redshift `RA3` nodes decouple compute from S3-backed Redshift Managed Storage (automatically caching hot blocks on local NVMe), allowing compute to be sized for CPU/memory rather than total historical TB.

### `DEA-21`
In Amazon Redshift, a 5-billion-row `fact_sales` table is frequently joined to a 3-billion-row `fact_shipments` table on `order_id`, and filtered by `order_date` range predicates. Which distribution and sort key design minimizes data redistribution and disk I/O?
- **A.** `DISTSTYLE EVEN` on both tables with no `SORTKEY`
- **B.** `DISTSTYLE KEY` on `order_id` for both tables and `COMPOUND SORTKEY (order_date)`
- **C.** `DISTSTYLE ALL` on `fact_sales`
- **D.** `DISTSTYLE KEY` on `customer_region` for `fact_sales` and `DISTSTYLE EVEN` on `fact_shipments`
- **Answer:** **B**
- **Rationale:** Collocating both large fact tables on the join key (`DISTSTYLE KEY` on `order_id`) keeps matching rows on the same compute slice (zero network shuffle), while `SORTKEY (order_date)` enables zone-map block skipping on date range filters.

### `DEA-22`
A Redshift table stores a 50,000-row lookup table `dim_currency` that is joined by every analytical query across a 16-node cluster. Which distribution style maximizes join performance for this tiny dimension table?
- **A.** `DISTSTYLE ALL`
- **B.** `DISTSTYLE EVEN`
- **C.** `DISTSTYLE KEY` on `currency_name`
- **D.** External Redshift Spectrum table in CSV
- **Answer:** **A**
- **Rationale:** `DISTSTYLE ALL` replicates a copy of the small 50k-row dimension table to the first slice of every compute node, making all joins with large distributed fact tables local with zero broadcast overhead at query time.

### `DEA-23`
A data lake team needs ACID `UPDATE`, `DELETE`, and row-level GDPR erasure on S3 tables queried simultaneously by Amazon Athena, AWS Glue Spark, and EMR Trino without duplicating data. Which open table format is natively supported across all three AWS services?
- **A.** Apache Iceberg in AWS Glue Data Catalog
- **B.** Plain Hive CSV tables
- **C.** Amazon RDS MySQL snapshots
- **D.** DynamoDB Streams JSON files
- **Answer:** **A**
- **Rationale:** Apache Iceberg provides ACID snapshots, schema/partition evolution, time travel, and row-level `DELETE`/`MERGE` natively across Amazon Athena v3, AWS Glue Spark, and Amazon EMR.

### `DEA-24`
An S3 bucket holding raw JSON logs receives millions of tiny 10 KB files per month. A lifecycle rule transitions objects to S3 Standard-IA after 30 days, yet the S3 bill increases instead of dropping. Why?
- **A.** S3 Standard-IA enforces a 128 KB minimum billable object size per object plus transition/retrieval charges
- **B.** S3 Standard-IA charges extra for SSE-S3 encryption
- **C.** S3 Standard-IA duplicates every object across 6 AWS regions
- **D.** S3 Standard-IA prohibits `GET` requests
- **Answer:** **A**
- **Rationale:** Objects smaller than 128 KB transitioned to S3 Standard-IA are billed as 128 KB (a 12.8× inflation for 10 KB files) plus per-1,000-object transition fees. Compact small files into 128+ MB Parquet before tiering.

### `DEA-25`
An operational microservice requires single-digit millisecond key-value lookups by `session_id` at 50,000 reads/sec, and the analytics team needs every item mutation replicated within minutes to an S3 data lake for historical reporting without impacting production RCUs. Which architecture fits?
- **A.** Amazon DynamoDB with DynamoDB Streams -> Kinesis Data Firehose (or Zero-ETL / Glue) -> S3 Parquet
- **B.** Amazon Athena querying S3 CSV directly from the microservice
- **C.** Amazon Redshift Serverless serving 50,000 point lookups/sec
- **D.** Amazon S3 Glacier Instant Retrieval as the operational OLTP store
- **Answer:** **A**
- **Rationale:** DynamoDB delivers consistent single-digit ms OLTP reads at 50k RPS, while DynamoDB Streams (or Kinesis Data Streams for DynamoDB + Firehose) captures mutations asynchronously with zero impact on table read capacity.

### `DEA-26`
A Redshift cluster experiences sudden query queuing every Monday at 9:00 AM when 80 analysts open BI dashboards simultaneously, while baseline load the rest of the week fits comfortably on 4 `ra3.xlplus` nodes. What is the most cost-effective solution?
- **A.** Resize the cluster permanently to 24 `ra3.xlplus` nodes
- **B.** Enable Redshift Concurrency Scaling (automatically adds transient clusters during burst queuing)
- **C.** Disable Workload Management (WLM) queues
- **D.** Export all Redshift tables to S3 CSV every Monday morning
- **Answer:** **B**
- **Rationale:** Redshift Concurrency Scaling bursts out transiently within seconds to absorb Monday-morning read concurrency spikes (with 1 free hour of concurrency scaling credit earned per 24h of main cluster usage) instead of paying 24/7 for 24 nodes.

### `DEA-27`
A data engineer notices 12 TB of unexplained S3 storage charges in a bucket where `aws s3 ls` only shows 2 TB of active Parquet files. Previous Spark/Glue jobs suffered repeated network timeouts during large writes. What is the hidden cost source and fix?
- **A.** Incomplete multipart uploads; add an S3 Lifecycle rule (`AbortIncompleteMultipartUpload` after 7 days)
- **B.** S3 Transfer Acceleration fees; disable HTTPS
- **C.** Glue Data Catalog table comments; delete table descriptions
- **D.** Athena Saved Queries; delete query history
- **Answer:** **A**
- **Rationale:** Failed multipart uploads leave billed orphan parts invisible to standard `s3 ls` object listings. An `AbortIncompleteMultipartUpload` lifecycle policy automatically reclaims them.

### `DEA-28`
An analytics team wants to query 200 TB of cold historical clickstream Parquet files in S3 directly from Redshift SQL alongside 5 TB of hot dimensional tables inside Redshift, without loading the 200 TB into Redshift managed storage. Which feature enables this?
- **A.** Amazon Redshift Spectrum (external schemas backed by AWS Glue Data Catalog)
- **B.** Redshift `COPY` into temporary tables on every query
- **C.** Amazon DynamoDB DAX
- **D.** AWS CloudTrail Lake
- **Answer:** **A**
- **Rationale:** Redshift Spectrum pushes down filters and aggregations over S3 Parquet/ORC/Iceberg external tables to an elastic Spectrum layer while joining seamlessly with local Redshift tables.

### `DEA-29`
An Amazon OpenSearch Service cluster stores 90 days of application logs for full-text search. Logs older than 14 days are searched rarely, and the team wants to cut hot EBS storage costs by 70% while keeping all 90 days searchable in the same OpenSearch endpoint. Which storage tier solves this?
- **A.** Index State Management (ISM) transitioning indices > 14 days to OpenSearch UltraWarm / Cold storage (S3-backed)
- **B.** Replicate every index to 10 availability zones
- **C.** Convert OpenSearch documents into Redshift `DISTSTYLE ALL` tables
- **D.** Store logs in Amazon ElastiCache Memcached
- **Answer:** **A**
- **Rationale:** OpenSearch UltraWarm and Cold tiers store read-only older indices on S3 with local caching via ISM lifecycle policies, slashing storage cost while preserving unified Kibana/OpenSearch API searchability.

### `DEA-30`
An Athena table uses Apache Iceberg on S3, and streaming Firehose micro-batches commit new Parquet files every 60 seconds. After two weeks, query latency degrades sharply due to tens of thousands of tiny data files and delete files. Which command restores query speed?
- **A.** `OPTIMIZE table_name REWRITE DATA USING BIN_PACK` followed by `VACUUM table_name`
- **B.** `MSCK REPAIR TABLE table_name`
- **C.** `DROP TABLE` and recreate as CSV
- **D.** Increase Athena query timeout to 60 minutes
- **Answer:** **A**
- **Rationale:** Athena's Iceberg `OPTIMIZE ... REWRITE DATA` compacts fragmented small files and merges positional/equality delete files into optimal ~128–512 MB Parquet blocks, while `VACUUM` expires old snapshots and orphan files.

---

## Domain 3: Data Operations and Support (`DEA-31` – `DEA-41`)

### `DEA-31`
A production AWS Glue ETL job needs automated validation gates that fail the pipeline if `order_id` completeness drops below 100%, `amount_usd` falls below `0`, or row count deviates by more than 30% from historical runs, without writing custom PySpark assertion frameworks. What should the engineer configure?
- **A.** AWS Glue Data Quality (DQDL rulesets integrated in Glue Studio / Glue ETL)
- **B.** Amazon S3 Access Analyzer
- **C.** AWS Config conformance packs
- **D.** Amazon Inspector
- **Answer:** **A**
- **Rationale:** AWS Glue Data Quality uses open-source Deequ-backed Data Quality Definition Language (DQDL) rules (`IsComplete`, `ColumnValues`, `RowCount`) directly inside Glue ETL pipelines to evaluate and fail/alert on anomalies.

### `DEA-32`
A Redshift Serverless workgroup has unexpectedly high monthly RPU bills because analysts occasionally run unindexed `SELECT *` Cartesian joins that run for hours. Which safeguard enforces an automatic hard cap on runaway query execution and RPU consumption?
- **A.** Configure Redshift Serverless Usage Limits (`max_rpu_hours`) and Query Monitoring Rules (QMR) / `statement_timeout`
- **B.** Disable CloudWatch Logs for Redshift
- **C.** Change all tables to `TEMP` tables
- **D.** Increase the base RPU capacity from 32 to 512
- **Answer:** **A**
- **Rationale:** Redshift Serverless Usage Limits cap daily/weekly/monthly RPU consumption (alert or turn off), while QMR and `statement_timeout` abort runaway queries consuming excessive CPU/nested-loop rows.

### `DEA-33`
An Athena query fails with `HIVE_PARTITION_SCHEMA_MISMATCH` after an upstream team changed a column `discount_pct` from `INT` to `DOUBLE` in newly written daily Parquet partitions. How can the schema evolution be resolved cleanly without rewriting historical files?
- **A.** Ensure the table uses Parquet with name-based column mapping and update the Glue Data Catalog column type to `DOUBLE` (widening `INT` -> `DOUBLE`), or migrate to Apache Iceberg
- **B.** Delete all historical Parquet partitions
- **C.** Switch the output format to XML
- **D.** Run `MSCK REPAIR TABLE` in a loop
- **Answer:** **A**
- **Rationale:** Updating the Glue catalog schema from `INT` to wider `DOUBLE` (with Parquet name-based access or Iceberg schema evolution) allows Athena to safely read both older `INT` and newer `DOUBLE` partitions.

### `DEA-34`
An AWS Glue Spark job running in a private VPC subnet must read/write large Parquet datasets in S3 and fetch JDBC credentials from AWS Secrets Manager. Currently, the VPC routes all traffic through a NAT Gateway, incurring $4,000/month in NAT data-processing charges. How should the team eliminate S3 NAT Gateway fees?
- **A.** Add an **S3 Gateway VPC Endpoint** to the private subnet route tables (and an Interface Endpoint for Secrets Manager)
- **B.** Move the Glue job into a public subnet with public IPs
- **C.** Replace S3 with Amazon EFS
- **D.** Route S3 traffic through an Application Load Balancer
- **Answer:** **A**
- **Rationale:** S3 Gateway VPC Endpoints are free (zero hourly or per-GB data processing fees) and keep all S3 traffic inside the AWS backbone, completely bypassing the NAT Gateway's $0.045/GB charge.

### `DEA-35`
A data engineer updates an AWS Glue Data Catalog table schema via a Glue Crawler whenever upstream JSON adds a nested attribute, causing downstream Athena views to break due to unexpected column drops or type reassignments. Which Crawler setting prevents destructive overwrites of existing columns?
- **A.** Set Crawler `SchemaChangePolicy` `UpdateBehavior` to `LOG` (or `UPDATE_IN_DATABASE` with `DeleteBehavior = LOG`) and enable `CombineCompatibleSchemas` where appropriate
- **B.** Set `DeleteBehavior` to `DELETE_FROM_DATABASE`
- **C.** Run the Crawler with `RecrawlBehavior = CRAWL_EVERYTHING` every minute
- **D.** Disable IAM permissions on S3
- **Answer:** **A**
- **Rationale:** Configuring `DeleteBehavior = LOG` prevents crawlers from deleting missing partitions/tables, and `UpdateBehavior = LOG` prevents silent schema mutation without review.

### `DEA-36`
A team wants to deploy Step Functions state machines, Glue jobs, Lambda consumers, and IAM roles across `dev`, `staging`, and `prod` AWS accounts reproducibly via GitHub Actions pull-request checks and automated integration tests. Which practice aligns with AWS DataOps best practices?
- **A.** Infrastructure as Code (AWS CDK / AWS SAM / Terraform) deployed via GitHub Actions OIDC (`sts:AssumeRoleWithWebIdentity`) with isolated per-environment parameters
- **B.** Manual edits in the AWS Management Console in `prod` followed by copying JSON snippets into Slack
- **C.** Embedding root AWS account access keys in `.env` files committed to Git
- **D.** Using a single shared S3 bucket and Glue database for `dev` and `prod`
- **Answer:** **A**
- **Rationale:** IaC (CDK/SAM/Terraform) paired with short-lived OIDC federation eliminates static long-lived secrets and guarantees deterministic, peer-reviewed promotion across `dev`/`staging`/`prod`.

### `DEA-37`
An Amazon Athena workgroup serves multiple business units sharing the same AWS account. Finance wants per-team query cost attribution, enforced 100 GB per-query scan caps, and centralized output bucket encryption. Which Athena feature enforces these guardrails?
- **A.** Separate **Athena Workgroups** per team with `BytesScannedCutoffPerQuery`, enforced workgroup settings, CloudWatch metrics, and cost allocation tags
- **B.** Separate AWS Organizations root accounts per query
- **C.** S3 Requester Pays on the Glue Data Catalog
- **D.** Sharing the `primary` workgroup with `EnforceWorkGroupConfiguration = false`
- **Answer:** **A**
- **Rationale:** Athena Workgroups enforce per-query scan byte limits (`BytesScannedCutoffPerQuery`), override client output locations/KMS encryption, and publish per-workgroup CloudWatch metrics and billing tags.

### `DEA-38`
A Spark job on Amazon EMR (or AWS Glue) fails intermittently with `Container killed by YARN for exceeding memory limits` on a single executor while 99 other executors finish in 2 minutes. Inspection of the Spark UI shows task #87 reading 45 GB while tasks #0–#98 read 50 MB each. What is the root cause and fix?
- **A.** Data skew on the join/groupBy key; enable Spark Adaptive Query Execution (`spark.sql.adaptive.skewJoin.enabled = true`) or salt the skewed key
- **B.** Insufficient S3 bucket versioning
- **C.** Glue Data Catalog lacks partition projection
- **D.** The driver needs `spark.driver.maxResultSize = 1MB`
- **Answer:** **A**
- **Rationale:** A single hot key routes 45 GB to one partition/executor, causing memory OOM. Enabling AQE skew-join splitting (or key salting) splits the skewed partition across multiple tasks.

### `DEA-39`
Operations engineers need an automated alert in Slack/PagerDuty whenever any AWS Glue job transitions to `FAILED` or `TIMEOUT`, with full job run ID and error message delivered within seconds (without polling `GetJobRuns`). Which event-driven pattern solves this?
- **A.** Amazon EventBridge rule matching `Glue Job State Change` (`FAILED`, `TIMEOUT`) -> SNS Topic / Lambda webhook
- **B.** A cron Lambda calling `glue:GetJobRuns` every 60 seconds
- **C.** Reading CloudTrail S3 logs once every 24 hours via Athena
- **D.** AWS Config rule checking Glue tags daily
- **Answer:** **A**
- **Rationale:** AWS Glue natively emits `Glue Job State Change` events to Amazon EventBridge in near real time, enabling zero-polling event-driven alerting to SNS, PagerDuty, or Slack.

### `DEA-40`
An AWS Glue PySpark pipeline runs daily over 10 TB of S3 data, and engineers want to observe executor memory usage, shuffle spill, and GC pauses after the job finishes without leaving an active cluster running. Which tool should they enable?
- **A.** AWS Glue Spark UI backed by an S3 event-log prefix
- **B.** Amazon CloudFront real-time logs
- **C.** AWS X-Ray daemon on S3 buckets
- **D.** Amazon Route 53 query logging
- **Answer:** **A**
- **Rationale:** Enabling the Glue Spark UI writes Spark event logs to a designated S3 path, allowing engineers to inspect DAG stages, task skew, and shuffle spill asynchronously after job completion.

### `DEA-41`
An Amazon Kinesis Data Streams consumer application falls behind during peak traffic, risking data loss before the 24-hour default stream retention expires. Which CloudWatch metric provides the earliest quantitative warning that consumers are falling behind?
- **A.** `GetRecords.IteratorAgeMilliseconds` approaching retention window
- **B.** `S3.NumberOfObjects`
- **C.** `Glue.driver.jvm.heap.used`
- **D.** `Athena.ProcessedBytes`
- **Answer:** **A**
- **Rationale:** `IteratorAgeMilliseconds` measures the age of the last record read by a consumer relative to when it was written to the stream; rising iterator age directly signals consumer lag before retention expiry.

---

## Domain 4: Data Security and Governance (`DEA-42` – `DEA-50`)

### `DEA-42`
Multiple analytics teams query the same `customers` Iceberg/Parquet table in Amazon Athena and AWS Glue, but HR analysts must see all columns while Marketing analysts must have `ssn` and `salary` masked/excluded and see only rows where `country = 'US'`, without maintaining duplicate S3 copies. Which AWS service enforces this centrally?
- **A.** AWS Lake Formation (Data Filters for column-level and row-level/cell-level security + LF-Tags)
- **B.** Amazon S3 bucket policies with prefix conditions
- **C.** Amazon VPC Security Groups
- **D.** AWS Glue Job Bookmarks
- **Answer:** **A**
- **Rationale:** AWS Lake Formation provides centralized Data Catalog permissions, LF-Tag-based access control, and Data Filters enforcing column exclusion and row/cell-level predicates across Athena, Glue, and EMR without copying S3 data.

### `DEA-43`
A security audit requires scanning 400 TB of existing S3 buckets to automatically discover and classify uncataloged PII (SSNs, passport numbers, credit cards) and alert Security Hub if sensitive data lands in a publicly accessible bucket. Which service fulfills this?
- **A.** Amazon Macie
- **B.** AWS Glue Data Quality
- **C.** Amazon GuardDuty EKS Protection
- **D.** AWS IAM Access Analyzer alone
- **Answer:** **A**
- **Rationale:** Amazon Macie uses managed ML and pattern detectors to continuously discover sensitive PII/PHI in S3 buckets and evaluates bucket encryption/public-access posture, emitting findings to Security Hub and EventBridge.

### `DEA-44`
An S3 lakehouse stores billions of encrypted Parquet files using SSE-KMS (`aws:kms`), and high-concurrency Spark/Athena queries trigger `KMS.ThrottlingException` (`Rate exceeded`) plus high KMS `GenerateDataKey`/`Decrypt` API charges. What single S3 configuration reduces KMS API calls by up to 99%?
- **A.** Enable **S3 Bucket Keys** on the S3 bucket / KMS configuration
- **B.** Switch encryption to plaintext HTTP
- **C.** Disable IAM roles and use root credentials
- **D.** Compress Parquet with Gzip instead of Snappy
- **Answer:** **A**
- **Rationale:** S3 Bucket Keys generate a short-lived bucket-level data key in KMS and derive object keys locally within S3, slashing KMS API requests and throttling by up to 99% while preserving KMS auditability.

### `DEA-45`
An AWS Glue job needs credentials to connect to an external Snowflake or PostgreSQL source. Hardcoding passwords in job parameters risks exposure in CloudWatch Logs and console history. What is the secure AWS-native pattern?
- **A.** Store credentials in **AWS Secrets Manager** (with automated rotation enabled) and reference them via Glue Connections or `secretsmanager:GetSecretValue` IAM permissions
- **B.** Pass passwords as plaintext `--password` Glue job arguments
- **C.** Store credentials in an unencrypted S3 object named `creds.txt`
- **D.** Commit credentials inside the Python wheel uploaded to S3
- **Answer:** **A**
- **Rationale:** AWS Secrets Manager encrypts credentials with KMS, supports automated rotation, integrates natively with AWS Glue Connections, and grants access via scoped IAM role permissions without plaintext exposure.

### `DEA-46`
A compliance requirement dictates that all data written to `s3://prod-regulated-lakehouse/` must use TLS 1.2+ in transit and SSE-KMS encryption at rest; any client attempting unencrypted `HTTP` or unencrypted `PutObject` must be rejected at the bucket boundary. How should this be enforced?
- **A.** Attach an S3 Bucket Policy with explicit `Deny` statements on `aws:SecureTransport == "false"` and `s3:x-amz-server-side-encryption != "aws:kms"`
- **B.** Rely only on client-side convention in developer READMEs
- **C.** Enable S3 Transfer Acceleration
- **D.** Configure an Athena Workgroup description
- **Answer:** **A**
- **Rationale:** Explicit `Deny` conditions in the S3 Bucket Policy override any `Allow` permissions across IAM roles, guaranteeing non-TLS or unencrypted uploads are blocked at the storage perimeter.

### `DEA-47`
Data Account A owns a central Glue Data Catalog database (`sales_db`) and wants Analytics Account B to query tables in Athena using Lake Formation permissions without copying S3 objects. How should cross-account metadata sharing be configured?
- **A.** Grant Lake Formation permissions (or LF-Tags) from Account A to Account B via AWS RAM, and create a **Resource Link** in Account B's Glue Data Catalog
- **B.** Export the Glue Catalog metadata as CSV nightly and re-crawl in Account B
- **C.** Share Account A's root IAM user password with Account B
- **D.** Replicate all S3 buckets with S3 Batch Operations into Account B
- **Answer:** **A**
- **Rationale:** Lake Formation uses AWS Resource Access Manager (RAM) to share databases/tables cross-account, and Resource Links in the consumer account make those shared tables queryable locally in Athena/Glue without data duplication.

### `DEA-48`
A healthcare pipeline ingests free-text clinical notes into S3 and must detect and redact patient names, phone numbers, and medical record IDs before storing curated notes in the Silver zone. Which AWS managed AI/NLP service performs PII entity detection and redaction out of the box?
- **A.** Amazon Comprehend (`DetectPiiEntities` / `ContainsPiiEntities`)
- **B.** Amazon Rekognition
- **C.** Amazon Polly
- **D.** AWS Glue Crawler
- **Answer:** **A**
- **Rationale:** Amazon Comprehend provides built-in NLP PII detection (`DetectPiiEntities`) returning entity offsets and confidence scores so ETL pipelines can mask or redact sensitive entities from unstructured text.

### `DEA-49`
A production data platform must track every API call (`GetObject`, `StartJobRun`, `StartQueryExecution`, `Decrypt`) made by human engineers and service roles for 7-year forensic auditing. Which AWS service captures immutable control-plane and S3 data-event audit trails?
- **A.** AWS CloudTrail (Management Events + S3 Data Events logged to an immutable S3 bucket with Object Lock)
- **B.** Amazon CloudWatch Container Insights alone
- **C.** AWS Trusted Advisor
- **D.** Amazon Athena query history tab (45-day UI limit)
- **Answer:** **A**
- **Rationale:** CloudTrail records control-plane API activity across AWS services and optional S3 Object-level Data Events (`GetObject`/`PutObject`), and writing logs to an S3 bucket with Object Lock guarantees tamper-evident retention.

### `DEA-50`
A cross-account Databricks Unity Catalog or third-party vendor role needs read-only access to a specific S3 prefix in your AWS account (`arn:aws:iam::111122223333:role/external-reader`), and your security team requires protection against the **confused deputy** problem. What IAM trust policy condition is mandatory?
- **A.** Require `sts:ExternalId` in the `AssumeRole` trust policy condition alongside the specific trusted AWS principal ARN
- **B.** Use `"Principal": "*"` with no conditions
- **C.** Issue permanent IAM user access keys instead of IAM roles
- **D.** Disable STS session expiration
- **Answer:** **A**
- **Rationale:** Requiring a unique, secret `sts:ExternalId` in the cross-account `sts:AssumeRole` trust policy prevents another tenant on the third-party SaaS platform from tricking the SaaS provider into assuming your IAM role (confused deputy prevention).
