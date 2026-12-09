# 07.03 — Kafka, Debezium CDC, Airflow, Dagster, Prefect & dlt

> **Navigation:** [Level 07](../README.md) · [← Databricks SDK & DABs](../02_databricks_sdk_dabs_lakeflow_uc/README.md) · [Next: Containers, K8s & IaC →](../04_containers_k8s_terraform_pulumi/README.md)

## Cross-Track Deep Dive
For full Kafka KRaft, Flink, and streaming architecture blueprints, see [`../../../../data-system-design/streaming/README.md`](../../../../data-system-design/streaming/README.md).

## Prerequisites, Cost & Cleanup
- **Local Dev**: Run Redpanda/Kafka + Postgres via `compose.yml` or optional `uv sync --extra streaming`.
- **Cloud**: Confluent Cloud Basic/Standard cluster or Azure Event Hubs for Kafka. Delete test topics and connectors after sandbox runs to avoid idle partition charges.

## Runnable Examples

```bash
uv run python curriculum/07_cloud_platform_engineering/03_kafka_debezium_airflow_dagster_dlt/kafka_debezium_airflow_dagster_dlt.py
```

Functions in [`kafka_debezium_airflow_dagster_dlt.py`](kafka_debezium_airflow_dagster_dlt.py):
1. `example_kafka_deterministic_partitioner` — Routes account events to consistent partitions via SHA-256 key hashing and tracks consumer offsets.
2. `example_debezium_cdc_envelope_parser` — Parses Debezium `c`/`u`/`d` envelopes into normalized Silver mutation records.
3. `example_airflow_dag_topological_validator` — Validates an Airflow task DAG for acyclicity and computes topological execution order.
4. `example_dagster_software_defined_asset_graph` — Models asset-centric lineage (Dagster/Prefect style) with freshness SLAs.
5. `example_dlt_incremental_merge_simulator` — Simulates a `dlt` incremental resource merge with primary-key upsert and cursor persistence.
