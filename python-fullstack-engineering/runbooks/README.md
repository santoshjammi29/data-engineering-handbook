# Production Incident & Recovery Runbooks (`RB-01` – `RB-50`)

> 50 executable, banking-grade operational runbooks covering Python runtime, FastAPI, PostgreSQL/ACID ledgers, Kafka/Spark/Databricks/ADF pipelines, Zero-Trust security/CI-CD, DORA multi-region DR, FinOps, and Governed AI.

## Quick Symptom Lookup

- Need to map a live symptom directly to a runbook? Open [`../docs/troubleshooting/README.md`](../docs/troubleshooting/README.md).

## Runbook Volumes

| Volume | Range | Domain Coverage |
| :--- | :---: | :--- |
| [`01_python_runtime_and_api.md`](01_python_runtime_and_api.md) | `RB-01` – `RB-10` | Python Runtime, Asyncio, FastAPI & Frontend Runbooks |
| [`02_database_ledger_and_financial.md`](02_database_ledger_and_financial.md) | `RB-11` – `RB-20` | Database, Caching, Ledger & Financial Integrity Runbooks |
| [`03_data_pipelines_and_streaming.md`](03_data_pipelines_and_streaming.md) | `RB-21` – `RB-30` | Data Pipelines, Kafka, Spark, Databricks & ADF Runbooks |
| [`04_security_iam_and_cicd.md`](04_security_iam_and_cicd.md) | `RB-31` – `RB-40` | Security, IAM, Secrets, Networking & CI/CD Runbooks |
| [`05_banking_dr_and_governed_ai.md`](05_banking_dr_and_governed_ai.md) | `RB-41` – `RB-50` | Banking Security, Multi-Region DR, FinOps & Governed AI Runbooks |

## Mandatory Safety & Escalation Rules

1. **Read-Only Diagnostics First:** Always gather evidence (`logs`, `pg_stat_activity`, `DESCRIBE HISTORY`, `audit_events`) before mutating state.
2. **Never Mutate Posted Ledger Rows:** Financial corrections (`RB-15`, `RB-16`, `RB-18`) strictly use compensating reversal journals under Maker-Checker dual control.
3. **Privileged / Destructive Gates:** Any operation flagged **Privileged/Destructive** (PITR cutover, dropping CDC replication slots, `RESTORE TABLE`, purging logs, or break-glass IAM elevation) requires explicit Incident Commander / Dual Control sign-off.
4. **Blameless Postmortem:** Every SEV-1/SEV-2 incident must produce a blameless postmortem converting manual recovery steps into automated CI or runtime guardrails.

**Verified Runbook Count:** `50` numbered runbooks (`RB-01` – `RB-50`).
