# 07.02 — Databricks SDK, DABs, Lakeflow, Unity Catalog & System Tables

> **Navigation:** [Level 07](../README.md) · [← Azure SDK & Identity](../01_azure_sdk_identity_storage_sql/README.md) · [Next: Kafka, Airflow & Dagster →](../03_kafka_debezium_airflow_dagster_dlt/README.md)

## Cross-Track Deep Dive
For full Databricks notebooks, Metric Views, Genie, Lakebase, and 105 production recipes, see [`../../../../databricks/README.md`](../../../../databricks/README.md).

## Cloud Prerequisites, RBAC, Cost & Cleanup
- **Prerequisites**: Databricks workspace (Azure Databricks / AWS / Free Edition), OAuth M2M Service Principal (never long-lived PATs in CI/CD), `databricks-cli` >= 0.230, optional `uv sync --extra cloud`.
- **Minimum Unity Catalog Privileges**: `USE CATALOG`, `USE SCHEMA`, `SELECT` (readers) or `MODIFY` (ETL service principal).
- **Cost & Cleanup**: Use Serverless Compute with auto-termination and budget alerts via `system.billing.usage`. Destroy ephemeral dev bundles with `databricks bundle destroy -t dev`.

## Runnable Local Simulations (`databricks_sdk_dabs_lakeflow_uc.py`)

```bash
uv run python curriculum/07_cloud_platform_engineering/02_databricks_sdk_dabs_lakeflow_uc/databricks_sdk_dabs_lakeflow_uc.py
```

Functions in [`databricks_sdk_dabs_lakeflow_uc.py`](databricks_sdk_dabs_lakeflow_uc.py):
1. `example_dabs_bundle_yaml_validator` — Parses and validates a `databricks.yml` Asset Bundle across `dev`, `staging`, and `prod` targets with `run_as` SPs.
2. `example_unity_catalog_three_level_grants` — Generates least-privilege Unity Catalog `GRANT` statements across `catalog.schema.table`.
3. `example_lakeflow_sdp_expectations_spec` — Defines a Lakeflow Spark Declarative Pipeline (SDP) task DAG with `@dlt.expect_or_drop` rules.
4. `example_dbsql_parameterized_query_builder` — Builds parameterized Databricks SQL Connector queries preventing SQL injection.
5. `example_system_tables_dbu_finops_analyzer` — Aggregates synthetic `system.billing.usage` records using `Decimal` to flag DBU cost anomalies.
