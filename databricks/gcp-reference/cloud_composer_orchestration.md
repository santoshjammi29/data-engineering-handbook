# Cloud Composer 2 & 3 Orchestration Guide

> **Navigation:** [GCP Reference](README.md) · [BigQuery FinOps & Storage Write API](bigquery_finops_slots_storage_write.md) · [Pub/Sub & Dataflow vs. Kafka & Flink](pubsub_dataflow_beam_vs_kafka_flink.md)

Production architecture, sizing, security, and comparison guide for **Google Cloud Composer (Managed Apache Airflow)** versus **Astronomer** and **Amazon MWAA**.

---

## 1. Cloud Composer 2 vs. Cloud Composer 3 Architecture

```mermaid
flowchart TB
    DAG["GCS DAGs Bucket<br/>(Synced via CI/CD)"] -->|"Serialized DAGs"| Meta["Cloud SQL Metadata DB<br/>(PostgreSQL)"]
    Sched["Airflow Schedulers<br/>(HA Replicas)"] --> Meta
    Trig["Airflow Triggerers<br/>(Asyncio Deferrable Ops)"] -->|"Resume Event"| Meta
    Sched -->|"Celery / K8s Queue"| Work["Autoscaling Workers<br/>(GKE Autopilot / Serverless)"]
    Work -->|"Workload Identity (IAM)"| GCP["BigQuery / Dataflow /<br/>Dataproc / GCS"]
```

| Dimension | Cloud Composer 2 | Cloud Composer 3 |
| :--- | :--- | :--- |
| **Kubernetes Plane** | GKE Autopilot cluster visible in your VPC project (requires subnet/IP CIDR planning) | **Fully abstracted / serverless** compute plane managed in Google tenant project; simpler Private IP setup without GKE VPC peering complexity |
| **Worker Autoscaling** | Scales workers `min_count` to `max_count` based on queued/running tasks | Faster elastic scaling + simplified environment presets (`Small`, `Medium`, `Large`) |
| **Networking** | Private IP GKE requires careful secondary pod/service IP ranges and PSA | Simplified **Direct VPC Egress / Private Service Connect** without exposing GKE internals |
| **Storage Sync** | GCS bucket (`gs://.../dags`, `plugins`, `data`) backed by Cloud Storage FUSE | Same GCS bucket pattern + built-in DAG processor isolation |

---

## 2. Deferrable Operators (Cutting Worker Slot Waste by 80%)

Traditional Airflow **Sensors** (`BigQueryTableExistenceSensor`, `GCSObjectExistenceSensor`, `DataflowJobStatusSensor` in `poke` or `reschedule` mode) occupy a full worker slot during polling or hammer the metadata DB.

**Deferrable Operators (`deferrable=True`)** release the worker slot immediately after submitting a BigQuery/Dataflow/Dataproc job and hand off lightweight async polling (`asyncio`) to the **Airflow Triggerer**:
- **One Triggerer process** handles **thousands** of concurrent waiting tasks in a few hundred MB of RAM.
- **Workers remain 100% dedicated** to short Python tasks, `dbt` runs, or local data validation.

```python
from airflow.providers.google.cloud.operators.bigquery import BigQueryInsertJobOperator

run_silver_merge = BigQueryInsertJobOperator(
    task_id="merge_silver_orders",
    configuration={
        "query": {
            "query": "CALL analytics.sp_merge_silver_orders();",
            "useLegacySql": False,
        }
    },
    location="US",
    deferrable=True,  # Frees worker slot while BigQuery executes
)
```

---

## 3. DAG Parsing, Serialization & Top-Level Code Hygiene

1. **Zero Heavy Imports or API Calls at DAG Top Level**: Airflow's DAG Processor parses every `.py` file in `/dags` every ~30 seconds. Calling `BigQueryClient().query(...)` or `SecretManagerServiceClient()` outside an operator/task at module scope burns scheduler CPU, exhausts Cloud SQL connections, and causes `DagBag import timeout` failures.
2. **Dynamic Task Mapping (`expand()`) over Huge Static Loops**: Instead of generating 500 static tasks inside a Python `for` loop (bloating serialized DAG JSON in PostgreSQL), use Airflow 2.x **Dynamic Task Mapping** (`task.expand(...)`) so DAG parsing stays tiny and sub-tasks fan out cleanly at runtime.
3. **Workload Identity (Zero JSON Key Files)**: Bind the Composer Kubernetes Service Account (`composer-worker`) to a GCP IAM Service Account via **Workload Identity** rather than mounting static service account JSON keys.

---

## 4. Cloud Composer vs. Amazon MWAA vs. Astronomer vs. Databricks Lakeflow Jobs

| Platform | Compute Runtime | Scaling & Isolation | Key Strength | Watch-Out |
| :--- | :--- | :--- | :--- | :--- |
| **Cloud Composer 3** | Managed Airflow on Google-managed K8s | Elastic worker autoscaling + Triggerer | Seamless Workload Identity + GCP operators (BigQuery, Dataflow, Dataproc) | Base environment runs 24/7 (min ~\$300–\$600+/mo even when idle) |
| **Amazon MWAA** | Managed Airflow on AWS ECS Fargate | `MinWorkers`/`MaxWorkers` autoscaling | Native IAM execution roles + VPC integration | Slower PyPI dependency rebuilds; no native multi-tenant Airflow UI isolation |
| **Astronomer (Astro)** | Managed Airflow (AWS/GCP/Azure) | KEDA-driven worker & Airflow 3/DAG-only deploys | Fastest CI/CD DAG-only deploys, Astro CLI local parity, multi-cloud control plane | Additional vendor contract/layer above cloud provider |
| **Databricks Lakeflow Jobs** | Native Databricks Serverless / Cluster DAGs | Zero idle orchestrator cost (pay only during task execution) | Native Spark/Delta/Unity Catalog lineage, task values, repair-run | Not a general-purpose multi-cloud Airflow replacement if orchestrating external SaaS/BigQuery |

---

## 5. Composer FinOps Guardrails

1. **Avoid Running Heavy Spark/Pandas Inside Airflow Workers**: Airflow is an **orchestrator**, not a data processing engine. Offload transforms to **BigQuery SQL**, **Cloud Dataflow**, **Dataproc Serverless**, or **Databricks Jobs** via `deferrable=True` operators so Composer stays on a `Small` environment.
2. **Consolidate Environments by Blast Radius, Not by Team**: Running 15 separate `Small` Composer environments for 15 squads multiplies always-on Scheduler + Cloud SQL + Webserver baseline costs by 15x. Consolidate onto shared Prod / Non-Prod Composer instances using folder-level RBAC and separate GCP Service Accounts per team connection.
3. **Use Cloud Workflows / Cloud Scheduler for Trivial Single-Job Triggers**: If you only trigger one BigQuery scheduled query or one Cloud Run container daily with no complex DAG dependencies, **Cloud Scheduler + Cloud Workflows** costs pennies per month compared to a 24/7 Airflow cluster.
