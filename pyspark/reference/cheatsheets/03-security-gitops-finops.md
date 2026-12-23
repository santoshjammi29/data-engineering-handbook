# PySpark 4.0 Quick-Reference Cheat Sheet: Security, GitOps & FinOps

## 1. Security Baseline
- `spark.authenticate=true`
- `spark.io.encryption.enabled=true`
- `spark.network.crypto.enabled=true`
- `spark.ssl.enabled=true`
- `spark.redact.regex=(?i)secret|password|token|key|credential|authorization`
- Unity Catalog External Locations / Managed Identity (zero static SAS/PAT keys)

## 2. GitOps / DABs Commands
```bash
ruff check . && mypy src/ && pytest -q
databricks bundle validate -t prod
databricks bundle deploy -t prod
```

## 3. FinOps Quick Math
- **Waves**: `ceil(tasks / (executors * cores_per_executor))` — target `>= 85%` slot efficiency.
- **Photon**: enable when `speedup > photon_hourly_rate / jvm_hourly_rate`.
- **Compute tier**: use ephemeral Job clusters for scheduled ETL; keep **driver on-demand** even when executors are spot.
