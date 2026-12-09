# Level 07 — Cloud & Platform Engineering with Python

> **Navigation:** [Curriculum Index](../README.md) · [← Level 06](../06_data_engineering/README.md) · [Level 08 →](../08_production_engineering/README.md)

## Level Overview

Level 07 equips Python engineers to operate enterprise cloud data platforms end-to-end: **Azure SDKs & Managed Identity**, **Databricks SDK / DABs / Unity Catalog / Lakeflow**, **Kafka / Debezium / Airflow / Dagster / dlt**, and **Containers / Kubernetes / Terraform / Pulumi / FinOps**. Every module provides deterministic local dry-run simulations alongside explicit cloud prerequisites, RBAC roles, cost estimates, and teardown guidance.

```mermaid
flowchart TB
    A["01 Azure Platform<br/>Identity / KV / ADLS /<br/>SQL / EH"] --> B["02 Databricks Platform<br/>SDK / DABs / UC /<br/>Lakeflow"]
    B --> C["03 Streaming &<br/>Orchestration<br/>Kafka / Debezium /<br/>Airflow / Dagster / dlt"]
    C --> D["04 Cloud Native & IaC<br/>Docker / K8s / Terraform<br/>/ Pulumi / FinOps"]
```

## Modules

| # | Module | Key Topics | Runnable Examples |
| :--- | :--- | :--- | :--- |
| 01 | [Azure SDK, Identity, Storage, SQL & Messaging](01_azure_sdk_identity_storage_sql/README.md) | `DefaultAzureCredential`, Key Vault, ADLS Gen2, Azure SQL, ADF, Event Hubs, Service Bus | [`examples.py`](01_azure_sdk_identity_storage_sql/azure_sdk_identity_storage_sql.py) |
| 02 | [Databricks SDK, DABs, Lakeflow & Unity Catalog](02_databricks_sdk_dabs_lakeflow_uc/README.md) | DABs `databricks.yml`, Unity Catalog RBAC, Lakeflow Jobs/SDP, SQL Connector, System Tables | [`examples.py`](02_databricks_sdk_dabs_lakeflow_uc/databricks_sdk_dabs_lakeflow_uc.py) |
| 03 | [Kafka, Debezium, Airflow, Dagster & dlt](03_kafka_debezium_airflow_dagster_dlt/README.md) | Kafka partitioning, Debezium CDC, Airflow DAGs, Dagster assets, Prefect, dlt incremental | [`examples.py`](03_kafka_debezium_airflow_dagster_dlt/kafka_debezium_airflow_dagster_dlt.py) |
| 04 | [Containers, Kubernetes, Terraform, Pulumi & FinOps](04_containers_k8s_terraform_pulumi/README.md) | Docker/Compose, AKS/ACA, Terraform, Pulumi Python, Private Link, WIF, FinOps | [`examples.py`](04_containers_k8s_terraform_pulumi/containers_k8s_terraform_pulumi.py) |

## Verification

```bash
uv run pytest -q tests/test_curriculum_l4_l9.py -k "07_cloud_platform_engineering"
```
