"""Level 07, Module 01: Azure SDK, Managed Identity, Storage, SQL & Messaging (Local Dry-Run Simulations)."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from typing import Any


def example_default_azure_credential_chain() -> dict[str, Any]:
    """Simulate DefaultAzureCredential provider precedence across environments."""
    def resolve_credential(env: dict[str, str]) -> str:
        if env.get("AZURE_FEDERATED_TOKEN_FILE"):
            return "WorkloadIdentityCredential"
        if env.get("IDENTITY_ENDPOINT"):
            return "ManagedIdentityCredential"
        if env.get("AZURE_CLI_LOGGED_IN") == "true":
            return "AzureCliCredential"
        raise RuntimeError("No Azure credential available")

    aks_cred = resolve_credential({"AZURE_FEDERATED_TOKEN_FILE": "/var/run/secrets/azure/tokens/token"})
    dev_cred = resolve_credential({"AZURE_CLI_LOGGED_IN": "true"})
    assert aks_cred == "WorkloadIdentityCredential"
    assert dev_cred == "AzureCliCredential"
    return {"aks_runtime": aks_cred, "local_dev": dev_cred}


def example_key_vault_secret_rotation_policy() -> dict[str, Any]:
    """Build a Key Vault secret reference and evaluate 30-day rotation threshold."""
    now = datetime(2026, 1, 15, tzinfo=UTC)
    secret_meta = {
        "vault_uri": "https://kv-bdeip-prod.vault.azure.net/",
        "secret_name": "swift-gateway-mtls-cert",
        "expires_on": now + timedelta(days=12),
        "rotation_window_days": 30,
    }
    days_remaining = (secret_meta["expires_on"] - now).days
    needs_rotation = days_remaining <= secret_meta["rotation_window_days"]
    assert needs_rotation is True
    return {"secret_name": secret_meta["secret_name"], "days_remaining": days_remaining, "needs_rotation": needs_rotation}


def example_adls_gen2_hierarchical_path_builder() -> dict[str, Any]:
    """Generate canonical ADLS Gen2 abfss:// paths and least-privilege ACL entries."""
    business_dt = date(2026, 1, 15)
    account = "stbdeipprod"
    container = "lakehouse"
    path = f"abfss://{container}@{account}.dfs.core.windows.net/bronze/core_ledger/dt={business_dt.isoformat()}/"
    acls = [
        {"principal": "sp-ingest-etl", "permissions": "rwx", "scope": "access"},
        {"principal": "grp-data-analysts", "permissions": "r-x", "scope": "access"},
    ]
    assert path.startswith("abfss://lakehouse@stbdeipprod.dfs.core.windows.net/")
    return {"abfss_path": path, "acl_count": len(acls)}


def example_adf_metadata_pipeline_spec() -> dict[str, Any]:
    """Generate a metadata-driven ADF Copy Activity spec (Azure SQL -> ADLS Gen2 Parquet)."""
    spec = {
        "name": "Copy_AzureSQL_To_Bronze",
        "type": "Copy",
        "source": {
            "type": "AzureSqlSource",
            "sqlReaderQuery": "SELECT * FROM dbo.ledger_entries WHERE updated_at > '@{pipeline().parameters.watermark}'",
            "isolationLevel": "ReadCommitted",
        },
        "sink": {
            "type": "ParquetSink",
            "storeSettings": {"type": "AzureBlobFSWriteSettings"},
        },
        "auth": "SystemAssignedManagedIdentity",
    }
    assert spec["auth"] == "SystemAssignedManagedIdentity"
    return spec


def example_event_hubs_and_service_bus_envelopes() -> dict[str, Any]:
    """Construct partitioned Event Hubs telemetry and Service Bus payment envelopes."""
    eh_event = {
        "partition_key": "ACC-100001",
        "content_type": "application/json",
        "body": {"event": "CARD_AUTH", "amount_minor": 4500, "ts": datetime.now(UTC).isoformat()},
    }
    sb_message = {
        "message_id": "idem-00000000-0000-0000-0000-000000000055",
        "session_id": "ACC-100001",
        "time_to_live_seconds": 3600,
        "dead_letter_on_expiration": True,
    }
    assert eh_event["partition_key"] == sb_message["session_id"]
    return {"event_hubs": eh_event, "service_bus": sb_message}


def run_all() -> dict[str, Any]:
    return {
        "default_azure_credential_chain": example_default_azure_credential_chain(),
        "key_vault_secret_rotation_policy": example_key_vault_secret_rotation_policy(),
        "adls_gen2_hierarchical_path_builder": example_adls_gen2_hierarchical_path_builder(),
        "adf_metadata_pipeline_spec": example_adf_metadata_pipeline_spec(),
        "event_hubs_and_service_bus_envelopes": example_event_hubs_and_service_bus_envelopes(),
    }


if __name__ == "__main__":
    results = run_all()
    print(f"Executed {len(results)} examples successfully.")
