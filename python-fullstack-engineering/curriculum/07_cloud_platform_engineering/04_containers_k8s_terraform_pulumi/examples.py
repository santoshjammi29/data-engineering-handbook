"""Level 07, Module 04: Containers, Kubernetes, Terraform, Pulumi, Private Networking & FinOps."""

from __future__ import annotations

from decimal import ROUND_HALF_EVEN, Decimal
from typing import Any


def example_dockerfile_security_linter() -> dict[str, Any]:
    """Lint a multi-stage Dockerfile for container hardening best practices."""
    dockerfile_lines = [
        "FROM python:3.12-slim AS builder",
        "WORKDIR /app",
        "COPY pyproject.toml uv.lock ./",
        "FROM python:3.12-slim AS runtime",
        "RUN useradd --uid 10001 --create-home appuser",
        "USER 10001",
        'CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]',
    ]
    has_non_root_user = any(line.startswith("USER ") and "root" not in line for line in dockerfile_lines)
    uses_latest = any(":latest" in line for line in dockerfile_lines)
    copies_dotenv = any(".env" in line for line in dockerfile_lines)
    assert has_non_root_user and not uses_latest and not copies_dotenv
    return {"non_root": has_non_root_user, "pinned_tags": not uses_latest, "no_dotenv_copy": not copies_dotenv}


def example_k8s_hardened_deployment_manifest() -> dict[str, Any]:
    """Generate a hardened Kubernetes Deployment manifest for a FastAPI service."""
    manifest = {
        "apiVersion": "apps/v1",
        "kind": "Deployment",
        "metadata": {"name": "ledger-api", "namespace": "banking-prod"},
        "spec": {
            "replicas": 3,
            "template": {
                "spec": {
                    "securityContext": {"runAsNonRoot": True, "runAsUser": 10001},
                    "containers": [
                        {
                            "name": "api",
                            "image": "acrbdeip.azurecr.io/ledger-api@sha256:abcdef123456",
                            "securityContext": {"readOnlyRootFilesystem": True, "allowPrivilegeEscalation": False},
                            "resources": {
                                "requests": {"cpu": "250m", "memory": "512Mi"},
                                "limits": {"cpu": "1000m", "memory": "1Gi"},
                            },
                            "readinessProbe": {"httpGet": {"path": "/health/ready", "port": 8000}},
                        }
                    ],
                }
            },
        },
    }
    container = manifest["spec"]["template"]["spec"]["containers"][0]
    assert container["securityContext"]["readOnlyRootFilesystem"] is True
    assert "@sha256:" in container["image"]
    return {"name": manifest["metadata"]["name"], "replicas": manifest["spec"]["replicas"]}


def example_terraform_private_endpoint_policy_check() -> dict[str, list[str]]:
    """Evaluate a Terraform plan against Zero Trust private-networking guardrails."""
    tf_plan_resources = [
        {"address": "azurerm_storage_account.lakehouse", "public_network_access_enabled": False},
        {"address": "azurerm_mssql_server.core", "public_network_access_enabled": True},  # violation!
    ]
    violations = [
        r["address"] for r in tf_plan_resources if r["public_network_access_enabled"]
    ]
    assert violations == ["azurerm_mssql_server.core"]
    return {"policy_violations": violations}


def example_pulumi_python_resource_graph() -> dict[str, Any]:
    """Simulate a Pulumi Python resource stack enforcing mandatory FinOps tags."""
    required_tags = {"owner", "cost_center", "environment"}
    resources = [
        {"name": "rg-bdeip", "type": "azure:core:ResourceGroup", "tags": {"owner": "platform", "cost_center": "CC-410", "environment": "prod"}},
        {"name": "kv-bdeip", "type": "azure:keyvault:Vault", "tags": {"owner": "platform", "cost_center": "CC-410", "environment": "prod"}},
    ]
    for res in resources:
        assert required_tags <= set(res["tags"].keys())
    return {"resource_count": len(resources), "all_tags_compliant": True}


def example_wif_oidc_and_finops_rightsizing() -> dict[str, Any]:
    """Verify OIDC Workload Identity subject claim and calculate FinOps monthly savings."""
    federated_subject = "repo:santoshjammi29/data-engineering-handbook:environment:production"
    assert federated_subject.startswith("repo:") and ":environment:production" in federated_subject

    current_hourly_usd = Decimal("4.80")
    rightsized_hourly_usd = Decimal("2.40")
    hours_per_month = Decimal("730")
    monthly_savings = ((current_hourly_usd - rightsized_hourly_usd) * hours_per_month).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_EVEN
    )
    assert monthly_savings == Decimal("1752.00")
    return {"oidc_subject": federated_subject, "monthly_savings_usd": monthly_savings}


def run_all() -> dict[str, Any]:
    return {
        "dockerfile_security_linter": example_dockerfile_security_linter(),
        "k8s_hardened_deployment_manifest": example_k8s_hardened_deployment_manifest(),
        "terraform_private_endpoint_policy_check": example_terraform_private_endpoint_policy_check(),
        "pulumi_python_resource_graph": example_pulumi_python_resource_graph(),
        "wif_oidc_and_finops_rightsizing": example_wif_oidc_and_finops_rightsizing(),
    }


if __name__ == "__main__":
    results = run_all()
    print(f"Executed {len(results)} examples successfully.")
