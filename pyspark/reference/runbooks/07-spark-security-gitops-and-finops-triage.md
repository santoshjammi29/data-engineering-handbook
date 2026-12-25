# Runbook 07: PySpark Security, GitOps & FinOps SEV-1 Triage

Rapid response decision playbook for credential exposure, failed DABs/CI deployments, and runaway Apache Spark compute spend.

## Emergency Decision Tree

```mermaid
flowchart TD
    A["SEV-1 Spark Alert"] --> B{"Alert Type?"}
    B -->|"Secret / Token Exposed"| C["Section 1: Rotate & Audit"]
    B -->|"Unencrypted Spill / Compliance"| D["Section 2: Harden Cluster Policy"]
    B -->|"Broken DABs Deploy"| E["Section 3: Validate & Rollback SHA"]
    B -->|"DBU Cost Spike above 2x"| F["Section 4: Kill Idle & Check Skew"]
```

## 1. Secret / Token Exposed in Spark UI or Event Logs
1. **Contain (0–5 min)**: Revoke/rotate the exposed token, PAT, or storage key in Key Vault / Entra ID immediately.
2. **Audit**: Query `system.access.audit` for unauthorized access using the compromised identity over the exposure window.
3. **Remediate**: Replace static key with Unity Catalog External Location / Managed Identity and verify `spark.redact.regex` is enabled.
4. **Prevent**: Enable `gitleaks` pre-commit/CI scanning and restrict Spark UI access behind Private Link + RBAC.

## 2. Unencrypted Shuffle Spill / Compliance Finding
1. Verify cluster policy enforces `spark.authenticate=true`, `spark.io.encryption.enabled=true`, and `spark.network.crypto.enabled=true`.
2. Restart affected shared/job clusters under the hardened policy — do not patch running executors manually.

## 3. Broken Databricks Asset Bundles (DABs) Production Deploy
1. **Stop**: Do not hot-edit jobs directly in the Databricks UI.
2. **Validate**: Run `databricks bundle validate -t prod` in CI to catch missing variables or `run_as` service principal mismatches.
3. **Rollback**: Redeploy the last known-good Git tag/SHA and, if data was corrupted, run `RESTORE TABLE catalog.schema.tbl TO VERSION AS OF <good_ver>`.

## 4. Sudden DBU / Cloud Cost Spike (>2x Baseline)
1. Check Spark UI & system billing tables (`system.billing.usage`) for:
   - Unbounded all-purpose cluster left running (missing auto-termination).
   - Accidental Cartesian join / skew tail wave (`max task time >> median`).
   - Photon enabled on Python-UDF-heavy workload (speedup < price uplift).
   - Unnecessary `.cache()` causing memory thrashing & spill loops.
2. Apply immediate fix: terminate idle clusters, enable AQE (`spark.sql.adaptive.enabled=true`), align shuffle partitions to core waves, and verify effective unit cost (`$/1M rows`).

## Remediation & Recovery Verification
- Confirm rotated credentials propagate cleanly and old tokens return `401`/`403`.
- Re-run `databricks bundle validate -t prod` and verify green CI checks before closing the incident.
- Monitor `system.billing.usage` for 24 hours post-recovery to confirm unit cost returns to baseline.
