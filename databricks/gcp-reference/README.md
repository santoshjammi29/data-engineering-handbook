# GCP Data Engineering Reference Track

> **Navigation:** [Monorepo Hub](../../README.md) · [Databricks Track](../README.md) · [Azure Reference](../azure-reference/README.md) · [AWS Reference](../aws-reference/README.md) · [Snowflake Track](../../sql/snowflake/README.md)

Production reference pack for **Google Cloud Platform (GCP) Data Engineering** covering **BigQuery** (Slots, Editions, Physical vs. Logical Storage, Storage Write API), **Cloud Pub/Sub + Dataflow / Apache Beam** (mapped to Kafka + Flink + Iceberg), and **Cloud Composer 2/3** (Airflow on GKE).

---

## GCP Lakehouse & Streaming Architecture

```mermaid
flowchart LR
    Src["App Events / CDC"] -->|"Ordering Keys + At-Least-Once"| PS["Cloud Pub/Sub<br/>(Topics + DLQ)"]
    PS -->|"Unbounded PCollection"| DF["Cloud Dataflow<br/>(Apache Beam Runner v2)"]
    GCS["Cloud Storage (GCS)<br/>(Landing Parquet / Iceberg)"] -->|"Batch / Continuous"| DF
    DF -->|"Storage Write API (gRPC)"| BQ["BigQuery<br/>(Editions + Capacitor)"]
    DF -->|"Open Format Sink"| Ice["BigLake / Iceberg on GCS"]
    Comp["Cloud Composer 2/3<br/>(Airflow + Deferrable Ops)"] -.->|"Orchestrates"| DF
    Comp -.->|"Orchestrates"| BQ
```

---

## Track Contents

| Guide | Domain Focus | Key Topics |
| :--- | :--- | :--- |
| [**BigQuery FinOps, Slots & Storage Write API**](bigquery_finops_slots_storage_write.md) | Warehouse & Ingestion | On-demand (\$6.25/TiB) vs Editions autoscaling slots, physical vs logical storage billing, partitioning/clustering, Storage Write API streams |
| [**Pub/Sub & Dataflow (Beam) vs. Kafka & Flink**](pubsub_dataflow_beam_vs_kafka_flink.md) | Streaming & Event Time | Pub/Sub ack deadlines/ordering keys/DLQ, Beam `PCollection`/`ParDo`/watermarks/triggers, Runner v2, direct mapping to Kafka + Flink |
| [**Cloud Composer 2/3 Orchestration**](cloud_composer_orchestration.md) | Workflow Orchestration | Airflow on GKE Autopilot, deferrable operators, Workload Identity, DAG serialization, sizing vs Astronomer & MWAA |
