# 07.04 — Containers, Kubernetes, Terraform, Pulumi, Private Networking & FinOps

> **Navigation:** [Level 07](../README.md) · [← Kafka, Airflow & Dagster](../03_kafka_debezium_airflow_dagster_dlt/README.md) · [Level 08 →](../../08_production_engineering/README.md)

## Cloud Prerequisites, RBAC, Cost & Cleanup
- **Prerequisites**: Docker Desktop / OrbStack, `kubectl`, `terraform` >= 1.9 or `pulumi` CLI with Python runtime.
- **Security Controls**: Non-root container user (`UID >= 10001`), read-only root filesystem, Workload Identity Federation (OIDC — zero static cloud keys), Azure Private Link / Private Endpoints (`public_network_access_enabled = false`).
- **FinOps & Cleanup**: Enforce mandatory cost tags (`owner`, `cost_center`, `environment`), scale non-prod AKS/ACA to 0 outside business hours, and run `terraform destroy` / `pulumi destroy` for ephemeral sandboxes.

## Runnable Local Simulations (`containers_k8s_terraform_pulumi.py`)

```bash
uv run python curriculum/07_cloud_platform_engineering/04_containers_k8s_terraform_pulumi/containers_k8s_terraform_pulumi.py
```

Functions in [`containers_k8s_terraform_pulumi.py`](containers_k8s_terraform_pulumi.py):
1. `example_dockerfile_security_linter` — Audits a multi-stage Dockerfile for non-root `USER`, pinned base tags, and absence of `COPY .env`.
2. `example_k8s_hardened_deployment_manifest` — Generates a hardened Kubernetes `Deployment` spec with `runAsNonRoot`, resource limits, and liveness/readiness probes.
3. `example_terraform_private_endpoint_policy_check` — Evaluates Terraform plan JSON to block public storage/DB exposure (`public_network_access_enabled`).
4. `example_pulumi_python_resource_graph` — Simulates a Pulumi Python resource dependency graph with mandatory FinOps tags.
5. `example_wif_oidc_and_finops_rightsizing` — Verifies keyless OIDC trust policy and calculates monthly compute savings from right-sizing (`Decimal`).
