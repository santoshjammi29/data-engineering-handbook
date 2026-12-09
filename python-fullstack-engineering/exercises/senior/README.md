# Senior Tier Exercises (40 Hands-On Problems)

> **Navigation:** [Exercises Home](../README.md) · [Corresponding Solutions](../../solutions/senior/README.md) · [Track Home](../../README.md)

Stub module: [`exercises_senior.py`](exercises_senior.py) · Solution module: [`solutions_senior.py`](../../solutions/senior/solutions_senior.py)

| # | Exercise | Summary | Solution |
| ---: | :--- | :--- | :--- |
| 1 | `ex_sen_001` | Reconcile sub-ledger entries rolled up by account_type against General Ledger control totals. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 2 | `ex_sen_002` | Process prioritized payment queue (URGENT before STANDARD) respecting liquidity cap. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 3 | `ex_sen_003` | Build an append-only SQLite audit log with DELETE/UPDATE prevention triggers and verify tamper resistance. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 4 | `ex_sen_004` | Run an end-to-end Bronze -> Silver -> Gold medallion pipeline in Polars + DuckDB. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 5 | `ex_sen_005` | Apply an SCD Type 2 merge closing changed current rows and inserting new current versions. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 6 | `ex_sen_006` | Route streaming messages to processed, retry, or dlq based on validity and retry_count. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 7 | `ex_sen_007` | Flag accounts breaching either daily volume limit or transaction count limit. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 8 | `ex_sen_008` | Compute Population Stability Index (PSI) to detect feature/data drift. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 9 | `ex_sen_009` | Check backward compatibility of schema evolution (no removed fields, no type changes). | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 10 | `ex_sen_010` | Validate OAuth2/JWT token expiry and required scopes. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 11 | `ex_sen_011` | Assign Kafka partitions to consumers in balanced round-robin order. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 12 | `ex_sen_012` | Estimate FinOps query cost in USD from scanned gigabytes. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 13 | `ex_sen_013` | Schedule batch jobs into waves respecting max_slots concurrency. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 14 | `ex_sen_014` | Compute Delta-style table statistics (row count, min/max pk, null counts per column). | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 15 | `ex_sen_015` | Plan Delta Lake OPTIMIZE compaction bins to eliminate small-file proliferation. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 16 | `ex_sen_016` | Detect hot-key skew in a partition distribution (max_count / avg_count > 3.0). | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 17 | `ex_sen_017` | Apply deterministic salting (`<key>#<bucket>`) to mitigate join skew. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 18 | `ex_sen_018` | Deduplicate operational alerts by fingerprint keeping earliest first_seen and total count. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 19 | `ex_sen_019` | Evaluate multi-stage canary rollout deciding PROMOTE or ROLLBACK. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 20 | `ex_sen_020` | Score RAG chunks by keyword overlap and return top 3 chunk IDs. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 21 | `ex_sen_021` | Verify multi-currency trial balance ensuring every currency nets to 0.00 independently. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 22 | `ex_sen_022` | Compute per-tenant rate-limit allow/deny counts from a request stream. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 23 | `ex_sen_023` | Compute downstream blast radius (all transitive dependents) of a failed data asset. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 24 | `ex_sen_024` | Select the active non-expired secret version with the highest version number for zero-downtime rotation. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 25 | `ex_sen_025` | Enforce GDPR/regulatory retention policy separating retained vs. purged records. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 26 | `ex_sen_026` | Audit SBOM package licenses flagging any disallowed copyleft/restricted licenses. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 27 | `ex_sen_027` | Compute Kafka exactly-once transactional commit ledger over Polars DataFrame. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 28 | `ex_sen_028` | Compute DORA Change Failure Rate (%) and Mean Time to Restore (min). | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 29 | `ex_sen_029` | Upcast a v1 payment event payload to v2 canonical schema adding default currency='EUR' and schema_version=2. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 30 | `ex_sen_030` | Reconstruct the critical path (slowest root-to-leaf duration) from trace spans. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 31 | `ex_sen_031` | Apply Basel liquidity stress haircut factors to HQLA asset buckets. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 32 | `ex_sen_032` | Build a deterministic Merkle-like batch root hash over sorted canonical record hashes. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 33 | `ex_sen_033` | Scan a catalog of tables and classify columns matching PII naming patterns. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 34 | `ex_sen_034` | Compute LLM evaluation pass rate across faithfulness and grounding checks. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 35 | `ex_sen_035` | Enforce AI token/cost budget guardrail approving requests until budget is exhausted. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 36 | `ex_sen_036` | Compute 3-row moving average amount_cents per account using DuckDB window frame. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 37 | `ex_sen_037` | Validate Zero-Trust API posture: TLS required, auth required, no wildcard CORS. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 38 | `ex_sen_038` | Verify Disaster Recovery compliance against RTO and RPO targets. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 39 | `ex_sen_039` | Select least-loaded shard for balanced multi-tenant placement. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
| 40 | `ex_sen_040` | Compute regulatory release readiness gate across mandatory banking controls. | [`solutions_senior.py`](../../solutions/senior/solutions_senior.py) |
