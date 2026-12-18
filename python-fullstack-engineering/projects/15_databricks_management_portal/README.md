# Project 15: Databricks Management Portal

## Business Requirements
Model a Databricks job trigger contract with cluster profile selection and exact Decimal DBU FinOps cost estimation.

## Architecture

```mermaid
flowchart TB
    PORTAL["Job Trigger Spec"] --> SIM["Databricks Job Simulator"] --> FINOPS["Decimal DBU Cost<br/>Estimator"] --> OUT["Run + Cost Receipt"]
```

## Prerequisites
- Python `>=3.11` managed via `uv`
- Dependencies installed from `python-fullstack-engineering/pyproject.toml` (`uv sync --extra dev`)
- Synthetic datasets available under `datasets/synthetic/`

## Installation & Run Command

```bash
cd python-fullstack-engineering
uv run python projects/15_databricks_management_portal/databricks_management_portal.py
```

## Security Controls
- Uses RFC-compliant mock workspace hostnames and zero real PAT tokens or credentials.
- Uses deterministic synthetic data only (zero real PII, PANs, IBANs, or production credentials).

## Limitations
- Local simulator; swap in `databricks-sdk` `WorkspaceClient` for live workspaces.

## Troubleshooting
- Unknown cluster profiles fall back to the default `6.00` DBU/hour rate.

## Extension Exercises
- Integrate `databricks-sdk` with Azure Managed Identity OIDC authentication.

## Interview Defense Questions
1. Why should Databricks jobs authenticate via OIDC/Service Principals rather than personal access tokens (PATs)?
2. How do serverless SQL and Photon impact DBU burn vs wall-clock runtime?
