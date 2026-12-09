"""Mocked Pulumi IaC unit tests verifying infrastructure/pulumi/__main__.py without cloud accounts."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pulumi
import pytest

TRACK_ROOT = Path(__file__).resolve().parents[1]
PULUMI_MAIN = TRACK_ROOT / "infrastructure" / "pulumi" / "__main__.py"


class _AzureMocks(pulumi.runtime.Mocks):
    def __init__(self) -> None:
        self.created_resources: list[tuple[str, str, dict[str, Any]]] = []

    def new_resource(
        self, args: pulumi.runtime.MockResourceArgs
    ) -> tuple[str | None, dict[str, Any]]:
        self.created_resources.append((args.typ, args.name, dict(args.inputs)))
        outputs = dict(args.inputs)
        if "resource_group_name" in args.inputs and "name" not in outputs:
            outputs["name"] = args.inputs["resource_group_name"]
        if "account_name" in args.inputs and "name" not in outputs:
            outputs["name"] = args.inputs["account_name"]
        return f"{args.name}-id", outputs

    def call(
        self, args: pulumi.runtime.MockCallArgs
    ) -> tuple[dict[str, Any], list[tuple[str, str]] | None]:
        return {}, None


def _build_fake_azure_native() -> ModuleType:
    """Provide lightweight stub types matching pulumi_azure_native signatures used in __main__.py."""
    root = ModuleType("pulumi_azure_native")

    resources = ModuleType("pulumi_azure_native.resources")

    class ResourceGroup(pulumi.CustomResource):
        def __init__(self, name: str, **kwargs: Any) -> None:
            props = {**kwargs, "name": kwargs.get("resource_group_name", name)}
            super().__init__("azure-native:resources:ResourceGroup", name, props)
            self._rg_name = pulumi.Output.from_input(str(props["name"]))
            self._rg_location = pulumi.Output.from_input(str(props.get("location", "uksouth")))

        @property
        def name(self) -> pulumi.Output[str]:
            return self._rg_name

        @property
        def location(self) -> pulumi.Output[str]:
            return self._rg_location

    resources.ResourceGroup = ResourceGroup  # type: ignore[attr-defined]

    storage = ModuleType("pulumi_azure_native.storage")

    class Kind:
        STORAGE_V2 = "StorageV2"

    class SkuName:
        STANDARD_LRS = "Standard_LRS"

    class MinimumTlsVersion:
        TLS1_2 = "TLS1_2"

    class SkuArgs(dict[str, Any]):
        pass

    class StorageAccount(pulumi.CustomResource):
        def __init__(self, name: str, **kwargs: Any) -> None:
            props = {**kwargs, "name": kwargs.get("account_name", name)}
            super().__init__("azure-native:storage:StorageAccount", name, props)
            self._acct_name = pulumi.Output.from_input(str(props["name"]))

        @property
        def name(self) -> pulumi.Output[str]:
            return self._acct_name

    storage.Kind = Kind  # type: ignore[attr-defined]
    storage.SkuName = SkuName  # type: ignore[attr-defined]
    storage.MinimumTlsVersion = MinimumTlsVersion  # type: ignore[attr-defined]
    storage.SkuArgs = SkuArgs  # type: ignore[attr-defined]
    storage.StorageAccount = StorageAccount  # type: ignore[attr-defined]

    root.resources = resources  # type: ignore[attr-defined]
    root.storage = storage  # type: ignore[attr-defined]
    sys.modules["pulumi_azure_native.resources"] = resources
    sys.modules["pulumi_azure_native.storage"] = storage
    return root


def _load_pulumi_module() -> ModuleType:
    spec = importlib.util.spec_from_file_location("bdeip_pulumi_iac", PULUMI_MAIN)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules["bdeip_pulumi_iac"] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.unit
def test_pulumi_resource_plan_security_defaults() -> None:
    mod = _load_pulumi_module()
    plan = mod.build_resource_plan(mod.LandingZoneConfig(project="bdeip", environment="prod"))
    assert plan["resource_group"]["name"] == "rg-bdeip-prod"
    assert plan["storage_account"]["is_hns_enabled"] is True
    assert plan["storage_account"]["allow_blob_public_access"] is False
    assert plan["storage_account"]["allow_shared_key_access"] is False
    assert plan["key_vault"]["enable_rbac_authorization"] is True
    assert plan["key_vault"]["enable_purge_protection"] is True
    assert plan["key_vault"]["public_network_access"] == "Disabled"


@pytest.mark.unit
@pulumi.runtime.test
def test_pulumi_deploy_with_mocks() -> Any:
    mocks = _AzureMocks()
    pulumi.runtime.set_mocks(mocks, project="bdeip-test", stack="staging", preview=False)
    sys.modules["pulumi_azure_native"] = _build_fake_azure_native()
    try:
        mod = _load_pulumi_module()
        rg, storage = mod.deploy()
    finally:
        sys.modules.pop("pulumi_azure_native", None)
        sys.modules.pop("pulumi_azure_native.resources", None)
        sys.modules.pop("pulumi_azure_native.storage", None)

    def _assert_resources(_: Any) -> None:
        types = [typ for typ, _, _ in mocks.created_resources]
        assert "azure-native:resources:ResourceGroup" in types
        assert "azure-native:storage:StorageAccount" in types
        storage_inputs = next(
            inputs for typ, _, inputs in mocks.created_resources if typ.endswith("StorageAccount")
        )
        assert storage_inputs["allow_blob_public_access"] is False
        assert storage_inputs["allow_shared_key_access"] is False
        assert storage_inputs["is_hns_enabled"] is True

    return pulumi.Output.all(rg.urn, storage.urn).apply(_assert_resources)
