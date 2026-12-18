# Troubleshooting Decision Matrix (Symptom to Runbook)

> Fast operational triage guide mapping live production symptoms to exact runbook IDs in [`../../runbooks/`](../../runbooks/README.md).

## 1. Python Runtime, API & Performance Symptoms

| Observed Symptom | First Signal to Check | Jump to Runbook |
| :--- | :--- | :--- |
| Container OOMKilled (`Exit 137`) or steady RSS climb | `tracemalloc` diff / `container_memory_working_set_bytes` | [RB-01: Memory Leak](../../runbooks/01_python_runtime_and_api.md#rb-01-python-memory-leak-and-container-oom-exit-137) |
| CPU pegged at 100% / throttling on API pods | `py-spy top` flamegraph / `container_cpu_cfs_throttled` | [RB-02: CPU Saturation](../../runbooks/01_python_runtime_and_api.md#rb-02-cpu-saturation-and-gil-contention) |
| Event loop frozen; health checks time out | Event loop lag metric `> 500ms` / `asyncio` task dump | [RB-03: Asyncio Deadlock](../../runbooks/01_python_runtime_and_api.md#rb-03-asyncio-deadlock-and-task-starvation) |
| Intermittent p99 spikes under concurrent requests | `py-spy` showing `requests`/`time.sleep`/sync SQL inside `async def` | [RB-04: Blocking Inside Async](../../runbooks/01_python_runtime_and_api.md#rb-04-blocking-io-inside-asyncio-event-loop) |
| Thread pool saturated; sync FastAPI routes queuing | `anyio` limiter wait queue / active thread count | [RB-05: Thread Exhaustion](../../runbooks/01_python_runtime_and_api.md#rb-05-thread-pool-exhaustion-in-asgi-workers) |
| Sustained API p95/p99 latency degradation | OTel trace waterfall (DB vs downstream vs serialization) | [RB-06: API Latency](../../runbooks/01_python_runtime_and_api.md#rb-06-api-p99-latency-degradation) |
| `502`/`504` / `ConnectTimeout` calling downstream APIs | HTTPX pool stats, DNS/TLS handshake timing | [RB-07: HTTP Connection Failures](../../runbooks/01_python_runtime_and_api.md#rb-07-upstream-http-connection-and-timeout-failures) |
| Streamlit UI sluggish or resetting user inputs | Widget rerun counts, missing `@st.cache_data`, session memory | [RB-10: Streamlit Session Exhaustion](../../runbooks/01_python_runtime_and_api.md#rb-10-streamlit-ui-session-and-cache-exhaustion) |

## 2. Database, Ledger & Financial Integrity Symptoms

| Observed Symptom | First Signal to Check | Jump to Runbook |
| :--- | :--- | :--- |
| `QueuePool limit of size X overflow Y reached` | Active vs idle-in-transaction DB connections | [RB-11: DB Pool Exhaustion](../../runbooks/02_database_ledger_and_financial.md#rb-11-database-connection-pool-exhaustion) |
| `deadlock detected` errors on transfer endpoints | `pg_stat_activity` / lock wait graph | [RB-12: DB Deadlocks](../../runbooks/02_database_ledger_and_financial.md#rb-12-database-deadlocks-on-ledger-transfers) |
| Deployment stuck or failing on `alembic upgrade` | Lock wait on `ALTER TABLE` / `alembic_version` | [RB-13: Failed Migrations](../../runbooks/02_database_ledger_and_financial.md#rb-13-failed-alembic-schema-migration-and-lock-timeout) |
| Cache miss storm / Redis `READONLY` or timeout | Redis hit ratio, memory fragmentation, fallback rate | [RB-14: Cache Failures](../../runbooks/02_database_ledger_and_financial.md#rb-14-redis-cache-outage-and-stampede-mitigation) |
| Duplicate payment postings detected | `idempotency_key` audit / duplicate journal legs | [RB-15: Duplicate Transactions](../../runbooks/02_database_ledger_and_financial.md#rb-15-duplicate-transaction-posting-remediation) |
| Trial balance out of balance or penny rounding drift | `SUM(debit) - SUM(credit) != 0` / float usage check | [RB-16: Financial Math Discrepancy](../../runbooks/02_database_ledger_and_financial.md#rb-16-incorrect-financial-math-and-rounding-discrepancy) |
| Daily GL-to-subledger reconciliation break | Recon break table & unmatched settlement batch | [RB-17: Failed Reconciliation](../../runbooks/02_database_ledger_and_financial.md#rb-17-failed-gl-to-subledger-reconciliation) |

## 3. Data Pipelines, Streaming, Spark & Cloud Symptoms

| Observed Symptom | First Signal to Check | Jump to Runbook |
| :--- | :--- | :--- |
| Kafka consumer lag growing monotonically | Consumer group offset lag / partition skew / DLQ rate | [RB-21: Kafka Consumer Lag](../../runbooks/03_data_pipelines_and_streaming.md#rb-21-kafka-consumer-lag-and-partition-skew) |
| Upstream JSON/Parquet schema broke ingestion | Data contract validator / quarantine table count | [RB-22: Schema Drift](../../runbooks/03_data_pipelines_and_streaming.md#rb-22-upstream-schema-drift-and-contract-violation) |
| Dashboard or regulatory table missing today's partition | Freshness SLA monitor / watermark timestamp | [RB-23: Missing/Stale Data](../../runbooks/03_data_pipelines_and_streaming.md#rb-23-missing-or-stale-data-sla-breach) |
| Spark executor lost (`Exit 137`) or Driver OOM | Spark UI storage/execution memory & `collect()` calls | [RB-24: Spark OOM](../../runbooks/03_data_pipelines_and_streaming.md#rb-24-spark-driver-and-executor-oom-exit-137) |
| Spark stage stalled at 99% with multi-GB spill | Task duration skew (max vs median) & shuffle spill bytes | [RB-25: Shuffle Spill & Skew](../../runbooks/03_data_pipelines_and_streaming.md#rb-25-spark-shuffle-spill-and-data-skew) |
| Databricks Lakeflow Job / SDP pipeline failed | Job run repair logs, cluster event log, UC permissions | [RB-26: Databricks Job Failure](../../runbooks/03_data_pipelines_and_streaming.md#rb-26-databricks-lakeflow-job-and-cluster-failure) |
| Structured Streaming query failing on restart | Checkpoint metadata / RocksDB state corruption | [RB-27: Streaming Checkpoint Failure](../../runbooks/03_data_pipelines_and_streaming.md#rb-27-structured-streaming-checkpoint-and-state-failure) |
| Azure Data Factory pipeline failed or timed out | ADF activity run error code & IR health | [RB-28: ADF Pipeline Failure](../../runbooks/03_data_pipelines_and_streaming.md#rb-28-azure-data-factory-pipeline-and-ir-failure) |

## 4. Security, IAM, CI/CD, DR & Governed AI Symptoms

| Observed Symptom | First Signal to Check | Jump to Runbook |
| :--- | :--- | :--- |
| `401 Unauthorized` / `AADSTS` token failures | Key Vault expiry, OIDC federation trust, clock skew | [RB-31: Expired Credentials](../../runbooks/04_security_iam_and_cicd.md#rb-31-expired-credentials-certificates-and-oidc-tokens) |
| `403 Forbidden` on ADLS Gen2 / Unity Catalog / DB | RBAC role assignment, UC grants, Private Link NSG | [RB-32: Bad Permissions](../../runbooks/04_security_iam_and_cicd.md#rb-32-misconfigured-iam-rbac-and-unity-catalog-permissions) |
| App fails immediately after secret rotation | Dual-version secret slot, cached connection strings | [RB-33: Secret Rotation Failure](../../runbooks/04_security_iam_and_cicd.md#rb-33-secret-rotation-failure-and-broken-reload) |
| CI pipeline blocked on SAST / SCA / Gitleaks | Security scan SARIF report / CVE severity | [RB-34: CI/CD Security Gate Failure](../../runbooks/04_security_iam_and_cicd.md#rb-34-cicd-build-test-and-security-scan-failure) |
| Canary error rate spike after release | Deployment diff, health probes, rollback trigger | [RB-35: Failed Deployment](../../runbooks/04_security_iam_and_cicd.md#rb-35-failed-deployment-and-canary-rollback) |
| Suspected unauthorized access to customer data | Audit log anomaly, impossible travel, bulk export | [RB-41: Unauthorized Data Access](../../runbooks/05_banking_dr_and_governed_ai.md#rb-41-unauthorized-data-access-and-containment) |
| Regional cloud outage affecting primary region | Azure/Databricks status, replication lag, RPO/RTO | [RB-42: DR Failover](../../runbooks/05_banking_dr_and_governed_ai.md#rb-42-multi-region-disaster-recovery-failover) |
| LLM copilot output contains injected instructions | Prompt guard telemetry, untrusted payload source | [RB-43: AI Prompt Injection](../../runbooks/05_banking_dr_and_governed_ai.md#rb-43-ai-prompt-injection-and-tool-abuse-containment) |
| Unmasked PAN/IBAN/PII spotted in logs or AI output | Redaction filter hit rate, log sink retention | [RB-44: Sensitive Data Exposure](../../runbooks/05_banking_dr_and_governed_ai.md#rb-44-sensitive-data-and-pii-exposure-response) |

---

**Full Runbook Library:** [`../../runbooks/README.md`](../../runbooks/README.md) (50 numbered runbooks `RB-01`–`RB-50`).
