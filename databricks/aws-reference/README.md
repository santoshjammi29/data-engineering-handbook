# AWS Data Engineering & DEA-C01 Reference Track

> **Navigation:** [Monorepo Hub](../../README.md) · [Databricks Track](../README.md) · [Azure Reference](../azure-reference/README.md) · [GCP Reference](../gcp-reference/README.md) · [Snowflake Track](../../sql/snowflake/README.md)

Production reference pack for **AWS Data Engineering** (**S3**, **IAM**, **AWS Glue**, **Amazon Athena**, **Kinesis**, **Step Functions**, **AWS Lambda**) mapped directly to **Databricks Unity Catalog / Delta Lake / Apache Iceberg** and the **AWS Certified Data Engineer – Associate (`DEA-C01`)** exam.

---

## Track Architecture

```mermaid
flowchart LR
    Prod["Producers / CDC"] -->|"PutRecords / KPL"| KDS["Kinesis Data Streams"]
    KDS -->|"Event Source Mapping"| Lam["AWS Lambda / Firehose"]
    Lam -->|"Parquet / JSON"| S3["Amazon S3<br/>(Lifecycle + KMS)"]
    SFN["Step Functions<br/>(Standard / Express)"] -->|"Orchestrate"| Glue["AWS Glue ETL / Crawlers"]
    S3 --> Glue
    Glue -->|"Metadata"| Cat["AWS Glue Data Catalog<br/>(or Unity Catalog)"]
    Cat --> Athena["Amazon Athena<br/>(Trino SQL)"]
    Cat --> DBX["Databricks Lakehouse<br/>(Delta / Iceberg)"]
```

---

## Track Contents

| Guide | Domain Focus | Key Highlights |
| :--- | :--- | :--- |
| [**S3, Glue & Athena vs. Unity Catalog**](s3_glue_athena_vs_unity_catalog.md) | Storage, Catalog & SQL | S3 storage classes & lifecycle rules, IAM least privilege, Glue Crawlers vs Iceberg/Delta, Athena partition projection vs Unity Catalog + Lake Formation |
| [**Kinesis, Step Functions & Lambda**](kinesis_step_functions_lambda.md) | Streaming & Orchestration | Kinesis shards/KPL/EFO vs Firehose, Step Functions Standard vs Express & Map state, Lambda batching & DLQ patterns |
| [**DEA-C01 Exam Blueprint**](dea_c01_exam_blueprint.md) | Certification Mapping | All 4 `DEA-C01` domains (34% / 26% / 22% / 18%) mapped to AWS services and handbook labs |
| [**DEA-C01 50-Question Drill Set**](dea_c01_50_questions.md) | Scenario Exam Practice | 50 realistic `DEA-C01` scenario questions (`DEA-01`–`DEA-50`) with A–D options, answers, and architectural rationales |

---

## Verify Track Integrity

```bash
python3 databricks/aws-reference/verify_aws_reference.py
```
