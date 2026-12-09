"""Python-native Pulumi IaC blueprint for the Azure Banking Data Platform.

Designed so `ruff` and Python syntax checks pass cleanly even when `pulumi`
is not installed in the local lightweight dev venv.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class LandingZoneConfig:
    project: str = "bdeip"
    environment: str = "dev"
    location: str = "uksouth"
    containers: tuple[str, ...] = ("bronze", "silver", "gold", "quarantine")
    tags: dict[str, str] = field(
        default_factory=lambda: {
            "project": "python-fullstack-engineering",
            "managed_by": "pulumi",
            "cost_center": "data-platform",
        }
    )


def build_resource_plan(cfg: LandingZoneConfig) -> dict[str, object]:
    """Build deterministic resource specification usable for unit testing or Pulumi apply."""
    rg_name = f"rg-{cfg.project}-{cfg.environment}"
    storage_name = f"st{cfg.project}{cfg.environment}".replace("-", "")
    kv_name = f"kv-{cfg.project}-{cfg.environment}"
    return {
        "resource_group": {"name": rg_name, "location": cfg.location, "tags": cfg.tags},
        "storage_account": {
            "name": storage_name,
            "is_hns_enabled": True,
            "minimum_tls_version": "TLS1_2",
            "allow_blob_public_access": False,
            "allow_shared_key_access": False,
            "containers": list(cfg.containers),
        },
        "key_vault": {
            "name": kv_name,
            "enable_rbac_authorization": True,
            "enable_purge_protection": True,
            "soft_delete_retention_in_days": 90,
            "public_network_access": "Disabled",
        },
    }


def deploy() -> tuple[object, object]:
    """Apply the Pulumi stack when invoked via `pulumi up`."""
    import pulumi  # type: ignore[import-not-found]
    import pulumi_azure_native as azure_native  # type: ignore[import-not-found]

    stack = pulumi.get_stack()
    cfg = LandingZoneConfig(environment=stack)
    plan = build_resource_plan(cfg)

    rg_spec = plan["resource_group"]
    if not isinstance(rg_spec, dict):
        raise TypeError("Expected resource_group spec to be a dictionary")
    rg = azure_native.resources.ResourceGroup(
        "platform-rg",
        resource_group_name=str(rg_spec["name"]),
        location=cfg.location,
        tags=cfg.tags,
    )

    st_spec = plan["storage_account"]
    if not isinstance(st_spec, dict):
        raise TypeError("Expected storage_account spec to be a dictionary")
    storage = azure_native.storage.StorageAccount(
        "adls-gen2",
        account_name=str(st_spec["name"]),
        resource_group_name=rg.name,
        location=rg.location,
        kind=azure_native.storage.Kind.STORAGE_V2,
        sku=azure_native.storage.SkuArgs(name=azure_native.storage.SkuName.STANDARD_LRS),
        is_hns_enabled=True,
        minimum_tls_version=azure_native.storage.MinimumTlsVersion.TLS1_2,
        allow_blob_public_access=False,
        allow_shared_key_access=False,
        tags=cfg.tags,
    )

    pulumi.export("resource_group_name", rg.name)
    pulumi.export("storage_account_name", storage.name)
    return rg, storage


if __name__ == "__main__":
    deploy()
