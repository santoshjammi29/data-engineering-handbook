# Intermediate Tier Solutions (45 Verified Implementations)

> **Navigation:** [Solutions Home](../README.md) · [Corresponding Exercises](../../exercises/intermediate/README.md) · [Track Home](../../README.md)

Solution module: [`solutions_intermediate.py`](solutions_intermediate.py) · Stub module: [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py)

| # | Solution | Summary | Exercise |
| ---: | :--- | :--- | :--- |
| 1 | `ex_int_001` | Validate an IBAN using ISO-7064 Mod-97 checksum. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 2 | `ex_int_002` | Validate a synthetic card number using the Luhn algorithm. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 3 | `ex_int_003` | Perform key-level ledger reconciliation returning missing, extra, and amount breaks. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 4 | `ex_int_004` | Deduplicate (idempotency_key, payload) pairs and detect payload hash conflicts. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 5 | `ex_int_005` | Query an in-memory SQLite table safely using parameterized SQL to block injection. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 6 | `ex_int_006` | Execute an atomic SQLite transfer with CHECK(bal >= 0) rollback on overdraft. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 7 | `ex_int_007` | Use Polars LazyFrame to deduplicate by txn_id, filter amount_cents > 0, and sum by currency. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 8 | `ex_int_008` | Use DuckDB over Polars Arrow table to compute running balance per account. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 9 | `ex_int_009` | Verify an HMAC-SHA256 webhook signature using constant-time comparison. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 10 | `ex_int_010` | Build a SHA-256 hash-chained audit trail starting from 'GENESIS'. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 11 | `ex_int_011` | Verify integrity of a SHA-256 hash-chained audit log. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 12 | `ex_int_012` | Detect whether event timestamps exceed `limit` events within any `window_sec` sliding window. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 13 | `ex_int_013` | Aggregate (timestamp_sec, amount) pairs into tumbling windows of `window_size`. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 14 | `ex_int_014` | Process out-of-order versioned events keeping only strictly newer sequence numbers. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 15 | `ex_int_015` | Topologically sort a DAG of ETL tasks using Kahn's algorithm. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 16 | `ex_int_016` | Decode a URL-safe base64 keyset pagination cursor formatted as 'date\|id'. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 17 | `ex_int_017` | Encode a (date_str, row_id) pair into a URL-safe base64 pagination cursor. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 18 | `ex_int_018` | Classify SCD Type 2 changes between previous and incoming dimension snapshots. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 19 | `ex_int_019` | Apply FX conversion with basis-point spread subtracted from mid_rate. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 20 | `ex_int_020` | Flag potential AML structuring if >= 3 deposits fall in [low, high). | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 21 | `ex_int_021` | Compute IFRS-9 Expected Credit Loss: ECL = PD * LGD * EAD. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 22 | `ex_int_022` | Compute nearest-rank percentile (e.g., 0.95 for p95) from latency samples. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 23 | `ex_int_023` | Calculate SLO error-budget burn rate = observed_error_rate / (1 - slo). | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 24 | `ex_int_024` | Compute capped exponential backoff delay in milliseconds. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 25 | `ex_int_025` | Parse a W3C traceparent header ('00-<32hex>-<16hex>-<2hex>'). | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 26 | `ex_int_026` | Split tokens into overlapping RAG chunks. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 27 | `ex_int_027` | Compute cosine similarity between two equal-length float vectors. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 28 | `ex_int_028` | Detect common prompt-injection phrases (case-insensitive). | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 29 | `ex_int_029` | Compute Precision@K for RAG retrieval evaluation. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 30 | `ex_int_030` | Combine vector and BM25 rankings using Reciprocal Rank Fusion (RRF). | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 31 | `ex_int_031` | Compute total consumer lag across all partitions. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 32 | `ex_int_032` | Group sorted event timestamps into session windows separated by > gap_sec. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 33 | `ex_int_033` | Deterministically assign a string partition key to [0, num_partitions). | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 34 | `ex_int_034` | Evaluate a data-quality quarantine circuit breaker. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 35 | `ex_int_035` | Detect schema drift returning sorted added and missing columns. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 36 | `ex_int_036` | Enforce combined RBAC + BOLA (tenant isolation) authorization. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 37 | `ex_int_037` | Generate a deterministic 16-char HMAC-SHA256 pseudonym token for PII tokenization. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 38 | `ex_int_038` | Evaluate a DevSecOps CVE gate returning True if pipeline passes (no blocked severities). | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 39 | `ex_int_039` | Deterministically evaluate a percentage feature flag rollout for a tenant. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 40 | `ex_int_040` | Group a list of dicts by a key field preserving order within each group. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 41 | `ex_int_041` | Validate allowed payment lifecycle state transitions. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 42 | `ex_int_042` | Compute net position from double-entry journal rows ({'side': 'DR'\|'CR', 'amount': str}). | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 43 | `ex_int_043` | Return a paginated slice with total_items and total_pages metadata. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 44 | `ex_int_044` | Check dataset freshness SLA comparing latest timestamp against now_utc. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
| 45 | `ex_int_045` | Validate batch file control trailer count and exact Decimal sum. | [`exercises_intermediate.py`](../../exercises/intermediate/exercises_intermediate.py) |
