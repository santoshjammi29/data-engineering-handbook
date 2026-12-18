# Advanced Tier Exercises (40 Hands-On Problems)

> **Navigation:** [Exercises Home](../README.md) · [Corresponding Solutions](../../solutions/advanced/README.md) · [Track Home](../../README.md)

Stub module: [`exercises_advanced.py`](exercises_advanced.py) · Solution module: [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py)

| # | Exercise | Summary | Solution |
| ---: | :--- | :--- | :--- |
| 1 | `ex_adv_001` | Mint and verify an HS256 JWT with expiry and return decoded claims. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 2 | `ex_adv_002` | Perform authenticated symmetric encryption/decryption roundtrip with Fernet. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 3 | `ex_adv_003` | Process items asynchronously with a bounded asyncio.Semaphore preserving order. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 4 | `ex_adv_004` | Run Polars LazyFrame + DuckDB top-account aggregation returning top 3 accounts. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 5 | `ex_adv_005` | Perform an ASOF join in Polars matching each transaction to the latest prior FX rate. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 6 | `ex_adv_006` | Implement SQLite optimistic concurrency update returning whether version matched. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 7 | `ex_adv_007` | Execute a Saga with reverse-order compensations on step failure. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 8 | `ex_adv_008` | Project an event-sourced ledger stream into current balances per account. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 9 | `ex_adv_009` | Simulate a circuit breaker transitioning CLOSED -> OPEN after `threshold` consecutive failures. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 10 | `ex_adv_010` | Simulate a fixed token-bucket rate limiter without refill. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 11 | `ex_adv_011` | Partition reconciliation breaks into auto_cleared (<= tolerance) and escalated (> tolerance). | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 12 | `ex_adv_012` | Enforce tiered maker-checker approval: >= 100000 needs 2 distinct non-maker checkers, else 1. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 13 | `ex_adv_013` | Evaluate weighted data-quality rules returning pass rate and critical block flag. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 14 | `ex_adv_014` | Classify streaming events into on_time, late_accepted, and dropped_dlq. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 15 | `ex_adv_015` | Implement a transactional outbox buffer committing entries and outbox events atomically. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 16 | `ex_adv_016` | Allocate a total Decimal proportionally by weights ensuring penny-exact sum parity. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 17 | `ex_adv_017` | Generate a fixed-principal loan amortization schedule with monthly interest. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 18 | `ex_adv_018` | Apply CDC compaction (c/u/d operations) to compute the final active record count and state. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 19 | `ex_adv_019` | Group a DAG into parallel execution levels (layers). | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 20 | `ex_adv_020` | Verify numeric grounding of an LLM answer against allowed source numbers. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 21 | `ex_adv_021` | Pack retrieved RAG documents greedily within a character budget. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 22 | `ex_adv_022` | Enforce governed AI agent tool execution policy. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 23 | `ex_adv_023` | Validate read-only SQL query safety: must start with SELECT, no mutating keywords, table allowlisted. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 24 | `ex_adv_024` | Attach a deterministic 16-char SHA-256 surrogate key to each record. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 25 | `ex_adv_025` | Process micro-batches with checkpointing, resuming from last committed batch index. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 26 | `ex_adv_026` | Aggregate portfolio exposure hierarchically by desk and overall bank total. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 27 | `ex_adv_027` | Pivot currency totals per account using Polars. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 28 | `ex_adv_028` | Parse JSONL structured logs and count occurrences per log level. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 29 | `ex_adv_029` | Triangulate FX conversion through USD when direct pair is unavailable. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 30 | `ex_adv_030` | Evict expired idempotency records older than ttl_sec. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 31 | `ex_adv_031` | Detect statistical anomalies where \|x - mean\| / std > z_threshold. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 32 | `ex_adv_032` | Categorize Conventional Commits into feat, fix, sec, and other. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 33 | `ex_adv_033` | Aggregate dependency health checks into HEALTHY, DEGRADED, or DOWN. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 34 | `ex_adv_034` | Redact emails and synthetic IBANs from free-form text prior to LLM invocation. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 35 | `ex_adv_035` | Validate a record against a typed schema contract returning list of error messages. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 36 | `ex_adv_036` | Route events across partitions preserving per-key ordering. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 37 | `ex_adv_037` | Evaluate batch pipeline SLA attainment percentage and breach count. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 38 | `ex_adv_038` | Enrich payment rows with fee tier (LOW/MED/HIGH) using DuckDB CASE expression. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 39 | `ex_adv_039` | Compute next tamper-evident SHA-256 audit link from canonical payload JSON. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
| 40 | `ex_adv_040` | Execute a batch of transfers atomically: commit all or rollback all on any overdraft. | [`solutions_advanced.py`](../../solutions/advanced/solutions_advanced.py) |
