# AWS Certified Data Engineer – Associate (`DEA-C01`) Exam Blueprint

> **Navigation:** [AWS Reference](README.md) · [50-Question Drill Set](dea_c01_50_questions.md) · [S3, Glue & Athena vs. UC](s3_glue_athena_vs_unity_catalog.md) · [Kinesis, Step Functions & Lambda](kinesis_step_functions_lambda.md)

Structured mapping of all **4 `DEA-C01` official exam domains** to AWS architectural patterns, anti-patterns, and handbook cross-references.

---

## Domain Weights & Handbook Mapping

| Domain | Official Weight | Core AWS Services Tested | Handbook Coverage & Labs |
| :--- | :---: | :--- | :--- |
| **1. Data Ingestion and Transformation** | **34%** | Kinesis Data Streams / Firehose, MSK, Glue ETL (PySpark / DynamicFrames), EMR, Lambda, AppFlow, DMS, Step Functions, EventBridge | [Kinesis, Step Functions & Lambda](kinesis_step_functions_lambda.md) · [DEA-01 to DEA-17](dea_c01_50_questions.md) |
| **2. Data Store Management** | **26%** | S3 (storage classes, lifecycle, partitioning), Redshift (dist/sort keys, RA3, Spectrum, Serverless), DynamoDB, OpenSearch, Glue Data Catalog, Apache Iceberg / Hudi / Delta | [S3, Glue & Athena vs. UC](s3_glue_athena_vs_unity_catalog.md) · [DEA-18 to DEA-30](dea_c01_50_questions.md) |
| **3. Data Operations and Support** | **22%** | CloudWatch Logs/Metrics/Alarms, CloudTrail, Glue Job Bookmarks & Data Quality (DQDL), Athena tuning, Step Functions retries/DLQ, CI/CD (SAM/CDK/CodePipeline) | [S3, Glue & Athena](s3_glue_athena_vs_unity_catalog.md) · [Kinesis & SFN](kinesis_step_functions_lambda.md) · [DEA-31 to DEA-41](dea_c01_50_questions.md) |
| **4. Data Security and Governance** | **18%** | IAM (roles, policies, STS), KMS (SSE-KMS, Bucket Keys, key rotation), Lake Formation (LF-Tags, row/cell security), Macie (PII discovery), VPC Endpoints, Secrets Manager | [S3, Glue & Athena](s3_glue_athena_vs_unity_catalog.md) · [DEA-42 to DEA-50](dea_c01_50_questions.md) |

---

## High-Yield Decision Matrix (`DEA-C01` Rapid Recall)

| Scenario Signal in Exam Prompt | Canonical Best AWS Answer | Why Distractors Fail |
| :--- | :--- | :--- |
| "Deliver streaming JSON to S3 as Parquet partitioned by date, no custom consumer code" | **Amazon Data Firehose** with dynamic partitioning & Parquet record format conversion | KDS + EC2/Flink adds unnecessary operational overhead when no stateful windowing is needed |
| "Multiple independent streaming consumers each need dedicated 2 MB/s/shard with <100 ms latency" | **Kinesis Data Streams Enhanced Fan-Out (EFO)** | Standard polling shares a single 2 MB/s/shard limit across all consumers |
| "Enforce column-level, row-level, and cell-level security across Athena, Glue, and EMR without duplicating tables" | **AWS Lake Formation** LF-Tags + Data Filters | S3 bucket policies operate only at prefix/object level, not SQL row/column level |
| "Automatically detect PII (SSN, credit cards) across existing S3 buckets" | **Amazon Macie** | AWS Glue Data Quality checks schema/null/regex rules in ETL, not automated cross-bucket PII ML discovery |
| "Orchestrate a 4-hour Glue job, wait for completion, and support human approval callback" | **Step Functions Standard Workflow** with `.sync` / `.waitForTaskToken` | Express Workflows cap at 5 minutes; EventBridge alone cannot manage stateful callback tokens |
| "Avoid `MSCK REPAIR TABLE` slowness on Athena queries over 500k daily date/region prefixes" | **Athena Partition Projection** | Adding Glue partitions via Lambda/repair still hits Glue API throttling and slow planning |
| "Migrate on-prem Oracle CDC continuously to S3 Parquet with minimal downtime" | **AWS DMS** (Full Load + CDC) | Snowball is offline bulk; DataSync copies files, not live relational WAL/redo logs |
| "Keep Redshift compute decoupled from petabyte cold data while scaling concurrency unpredictably" | **Redshift RA3** (managed storage) or **Redshift Serverless** + Concurrency Scaling | `DC2` couples local SSD to compute nodes, forcing over-provisioning for storage |
| "PreventGlue/Lambda private subnet jobs from routing S3 traffic over public internet / NAT Gateway cost" | **S3 Gateway VPC Endpoint** | Interface Endpoints (PrivateLink) charge hourly + per-GB for S3 whereas S3 Gateway Endpoints are free |
| "Ensure Glue PySpark job processes only newly landed S3 files across runs" | **Glue Job Bookmarks** (with stable `transformation_ctx` & `job.commit()`) | S3 Inventory lists files daily but does not track per-ETL-run checkpoint state |

---

## Study Workflow

1. Review [S3, Glue & Athena vs. Unity Catalog](s3_glue_athena_vs_unity_catalog.md) and [Kinesis, Step Functions & Lambda](kinesis_step_functions_lambda.md).
2. Complete all 50 scenarios in [DEA-C01 50-Question Drill Set](dea_c01_50_questions.md) under timed conditions (90 minutes total, ~1.8 min/question).
3. Run `python3 databricks/aws-reference/verify_aws_reference.py` to confirm drill integrity.
