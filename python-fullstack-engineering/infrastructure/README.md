# Infrastructure-as-Code & Runtime Packaging

Production-hardened infrastructure blueprints for deploying the **Banking Data Engineering & Intelligence Platform (BDEIP)** across local containers, Kubernetes (AKS), Azure PaaS, and Databricks.

## Modules

| Directory | Stack | Key Controls & Hardening |
| :--- | :--- | :--- |
| [`docker/`](docker/README.md) | Docker Multi-Stage | Pinned slim base images, non-root UID `10001`, read-only filesystem readiness, `uv` frozen lockfile |
| [`terraform/`](terraform/README.md) | Terraform (AzureRM) | Azure Key Vault (RBAC + purge protection), ADLS Gen2 (HNS + TLS 1.2), Private Endpoints, cost/cleanup notes |
| [`pulumi/`](pulumi/README.md) | Pulumi (Python) | Python-native IaC alternative with typed resource configuration |
| [`kubernetes/`](kubernetes/README.md) | Kubernetes / AKS | Non-root `securityContext`, `readOnlyRootFilesystem`, default-deny `NetworkPolicy`, HPA |
| [`azure/`](azure/README.md) | Azure Bicep & Networking | Bicep reference architecture & Private Link / DNS / NSG checklist |
| [`databricks/`](databricks/README.md) | Databricks Asset Bundles | `databricks.yml` targeting `dev`/`staging`/`prod` with Service Principal `run_as`, linking `../../../databricks/` |

## Security Baseline

- **Zero static cloud keys**: Use Entra ID Managed Identity / OIDC workload federation everywhere.
- **No public data-plane access**: Disable public blob/vault access in staging/prod; route over Azure Private Link.
- **Cost & cleanup**: Always tag resources with `environment`, `owner`, and `cost_center`, and run `terraform destroy` / `pulumi destroy` for ephemeral sandboxes.
