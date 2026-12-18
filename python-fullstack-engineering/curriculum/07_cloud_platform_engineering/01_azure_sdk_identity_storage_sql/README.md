# 07.01 — Azure SDK, Managed Identity, Key Vault, ADLS Gen2, SQL & Messaging

> **Navigation:** [Level 07](../README.md) · [Next: Databricks SDK & DABs →](../02_databricks_sdk_dabs_lakeflow_uc/README.md)

## Cloud Prerequisites, RBAC, Cost & Cleanup
- **Prerequisites**: Azure Subscription, `az login` (local dev) or User-Assigned Managed Identity (UAMI) in AKS/ACA/Databricks, optional extra `uv sync --extra cloud`.
- **Minimum RBAC Roles (Least Privilege)**:
  - Key Vault: `Key Vault Secrets User` (never `Key Vault Administrator` for app runtime).
  - ADLS Gen2: `Storage Blob Data Contributor` scoped to container/path (never Storage Account Key).
  - Event Hubs / Service Bus: `Azure Event Hubs Data Sender/Receiver`, `Azure Service Bus Data Sender/Receiver`.
- **Estimated Sandbox Cost**: Key Vault Standard (~\$0.03 / 10k ops), ADLS Gen2 LRS (~\$0.02/GB/month), Event Hubs Basic (~\$11/month), Azure SQL Serverless (auto-pause enabled).
- **Cleanup**: Always deploy into an ephemeral resource group (`rg-bdeip-dev-sandbox`) and tear down with `az group delete --name rg-bdeip-dev-sandbox --yes --no-wait`.

## Runnable Local Simulations (`azure_sdk_identity_storage_sql.py`)

```bash
uv run python curriculum/07_cloud_platform_engineering/01_azure_sdk_identity_storage_sql/azure_sdk_identity_storage_sql.py
```

Functions in [`azure_sdk_identity_storage_sql.py`](azure_sdk_identity_storage_sql.py):
1. `example_default_azure_credential_chain` — Simulates the `DefaultAzureCredential` resolution order (Env -> Workload Identity -> Managed Identity -> Azure CLI).
2. `example_key_vault_secret_rotation_policy` — Builds a Key Vault secret URI & expiry-check rotation policy (no plaintext secrets).
3. `example_adls_gen2_hierarchical_path_builder` — Constructs deterministic `abfss://` Medallion paths and POSIX ACL specs.
4. `example_adf_metadata_pipeline_spec` — Generates an Azure Data Factory metadata-driven Copy Activity JSON spec for Azure SQL -> ADLS Gen2.
5. `example_event_hubs_and_service_bus_envelopes` — Builds partitioned Event Hubs telemetry events and Service Bus transactional payment envelopes.
