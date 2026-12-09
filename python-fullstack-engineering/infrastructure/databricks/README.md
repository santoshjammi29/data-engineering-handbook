# Databricks Asset Bundles (DABs)

Declarative Databricks bundle configuration ([`databricks.yml`](databricks.yml)) integrating this Python full-stack track with the sibling [`../../../databricks/`](../../../databricks/) track.

## Key Governance Invariants

1. **Three-tier promotion**: `dev` (development mode) -> `staging` -> `prod` (production mode).
2. **Service Principal `run_as`**: Staging and production jobs execute under an Entra ID / Databricks Service Principal, never a human user identity.
3. **Serverless Compute**: Uses versioned serverless Python environments (`client: "2"`) with `max_concurrent_runs: 1` to prevent overlapping batch cutovers.

## Validation & Deployment

```bash
databricks bundle validate --target dev
databricks bundle deploy --target staging
```
