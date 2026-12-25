# S3, IAM, AWS Glue & Amazon Athena vs. Databricks Unity Catalog

> **Navigation:** [AWS Reference](README.md) · [Kinesis, Step Functions & Lambda](kinesis_step_functions_lambda.md) · [DEA-C01 Blueprint](dea_c01_exam_blueprint.md)

Mapping AWS foundational data lake primitives (**S3**, **IAM**, **AWS Glue**, **Amazon Athena**, **Lake Formation**) to **Databricks Unity Catalog**, **Delta Lake**, and **Apache Iceberg**.

---

## 1. Amazon S3 Storage Classes, Lifecycle Rules & Cost Mechanics

| S3 Storage Class | Min Storage Duration | Retrieval Fee / Latency | Best Lakehouse Tier Fit |
| :--- | :---: | :--- | :--- |
| **S3 Standard** | None | Free / milliseconds | Hot Silver & Gold Delta/Iceberg tables, active checkpoints |
| **S3 Intelligent-Tiering** | None (monitoring fee per 1,000 objects > 128 KB) | Free / milliseconds (auto Archive tiers optional) | Unpredictable access patterns, Bronze landing zones where access decays unevenly |
| **S3 Standard-IA** | 30 days | Per-GB retrieval fee / milliseconds | Infrequently queried historical partitions (30–90+ days) |
| **S3 Glacier Instant Retrieval** | 90 days | Higher per-GB retrieval / milliseconds | Regulatory compliance archives requiring instant SQL queryability |
| **S3 Glacier Flexible / Deep Archive** | 90 / 180 days | Minutes–hours (async restore required) | Cold compliance raw JSON backups (never put active Delta/Iceberg Parquet files here without restore orchestration) |

### S3 FinOps & Small-Object Gotchas
1. **128 KB Minimum Object Size in IA / Intelligent-Tiering**: Objects smaller than 128 KB are billed *as if they were 128 KB* in Standard-IA and are never moved by Intelligent-Tiering (and still incur monitoring overhead if eligible, though S3 skips monitoring objects < 128 KB). Always compact small Parquet/JSON files (`OPTIMIZE` or Firehose buffering) before tiering.
2. **Prefix Partitioning & KMS Request Throttling**: S3 supports 3,500 PUT/COPY/POST/DELETE and 5,500 GET/HEAD requests per second *per partitioned prefix*. However, **SSE-KMS** enforces account-level KMS API quotas (e.g., 5,500–50,000 req/s depending on region) unless **S3 Bucket Keys** are enabled (reduces KMS calls by up to 99%).
3. **Lifecycle Expiration of Incomplete Multipart Uploads**: Always configure an S3 Lifecycle rule (`AbortIncompleteMultipartUpload` after 7 days) so crashed Spark/Glue jobs do not leave hidden orphaned chunks accruing storage charges.

---

## 2. IAM Least Privilege & Lakehouse Trust Boundaries

```mermaid
flowchart LR
    Role["IAM Execution Role<br/>(Glue / Lambda / Databricks UC)"] -->|"AssumeRole + ExternalId"| Cred["Unity Catalog Storage Credential<br/>(or Lake Formation Data Location)"]
    Cred -->|"Scoped Prefix + KMS Decrypt"| S3["S3 Bucket<br/>(SSE-KMS + Bucket Key)"]
    S3 -->|"Deny Unencrypted / Non-TLS"| Policy["S3 Bucket Policy Guardrail"]
```

- **Never use static IAM Access Keys (`AKIA...`)** in notebooks, Lambda env vars, or Glue scripts. Use IAM Roles (EC2 Instance Profiles, ECS Task Roles, Glue Service Roles) or **Unity Catalog Storage Credentials** with cross-account `sts:AssumeRole` + `ExternalId` (prevents confused-deputy attacks).
- **Enforce TLS & Encryption in Bucket Policies**: Explicitly `Deny` `s3:*` when `aws:SecureTransport == "false"` and `Deny` `s3:PutObject` when `s3:x-amz-server-side-encryption` is not `aws:kms` (or `AES256`).

---

## 3. AWS Glue Crawlers & Data Catalog vs. Unity Catalog

| Capability | AWS Glue Data Catalog + Crawlers | Databricks Unity Catalog (UC) |
| :--- | :--- | :--- |
| **Metadata Discovery** | Glue Crawlers infer schemas on S3 prefixes (charged per DPU-hour; can fail or split tables on mixed schemas) | Native DDL / Auto Loader (`_rescued_data`) + Iceberg/Delta transaction logs (zero crawler lag) |
| **Namespace Hierarchy** | 2-level (`database.table`) — cross-account via Resource Links / Lake Formation | **3-level** (`catalog.schema.table`) with multi-workspace isolation |
| **Fine-Grained Access (RLS/CLS)** | Requires **AWS Lake Formation** LF-Tags + Data Filters (Athena, EMR, Glue) | Built-in ANSI SQL `ROW FILTER` & `MASK` functions + dynamic views |
| **Lineage & Audit** | Glue Data Lineage / CloudTrail API logs (table-level) | Automatic column-level lineage across SQL, Python, Notebooks, and `system.access.audit` |
| **Open Interop** | Hive Metastore compatible + Iceberg REST / Glue Iceberg support | Delta Lake + **UniForm** + **Iceberg REST Catalog** + Lakehouse Federation |

> **Glue ETL Bookmark Gotcha (`job-bookmark-enable`)**: Glue Job Bookmarks track processed S3 keys and JDBC high-watermarks by transformation context (`transformation_ctx`). If you refactor a script without preserving `transformation_ctx`, or forget `job.commit()` at the end of the Glue job, bookmarks reset or fail to advance — causing full re-ingestion duplicates.

---

## 4. Amazon Athena Tuning: Partition Projection vs. Glue Partitions

Amazon Athena is serverless **Trino/Presto** billed **\$5.00 per TB scanned** (minimum 10 MB per query).

1. **Avoid `MSCK REPAIR TABLE` on Millions of Partitions**: `MSCK REPAIR TABLE` lists S3 recursively and adds partitions to Glue Data Catalog slowly, often timing out at > 20,000 partitions and bloating `GetPartitions` API latency.
2. **Use Athena Partition Projection (`projection.enabled = true`)**: Encodes partition bounds (e.g., `date` range `2020-01-01,NOW` with `interval = 1`, `interval.unit = DAYS`) directly in table properties so Athena computes S3 paths mathematically in memory — **zero Glue `GetPartitions` calls**.
3. **Convert JSON/CSV to Columnar Parquet/ORC + Snappy/Zstd**: Cuts Athena scan bytes (and cost) by **80–95%** via column pruning and Parquet min/max row-group statistics.
4. **CTAS & `UNLOAD` Limits**: Athena `CREATE TABLE AS SELECT (CTAS)` defaults to 100 partitions per query (`bucket_count` / `partitioned_by`); use `INSERT INTO` or Apache Iceberg tables in Athena v3 for ACID `MERGE`, `UPDATE`, and compaction (`OPTIMIZE ... REWRITE DATA USING BIN_PACK`).
