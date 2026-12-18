# Senior Python & Data Platform Engineer Interview Bank (`Q121` – `Q190`)

> 70 senior questions covering CPython/GIL, asyncio, profiling, ACID locking, Polars/DuckDB/PySpark, Kafka, Azure/Databricks, and security.

---

### Q121: How does CPython's Global Interpreter Lock (GIL) work and when does it NOT block parallelism?
- **Answer:** The GIL serializes execution of Python bytecode across threads in one process to protect reference counting. It is released during blocking I/O, `time.sleep`, and native C/Rust extensions (NumPy, Polars, DuckDB, cryptography).
- **Trade-Off / Production Note:** Use `asyncio` for high-fan-out I/O and `ProcessPoolExecutor` or Rust/C++ engines for CPU-bound Python work.

### Q122: How does CPython memory management combine reference counting with generational garbage collection?
- **Answer:** Objects are freed immediately when their reference count hits 0; a cyclic generational GC (Gen 0/1/2) periodically detects and collects reference cycles.
- **Trade-Off / Production Note:** Large long-lived caches push objects into Gen 2, increasing GC pause times if unbounded.

### Q123: What is PEP 703 (Free-Threaded Python) and what trade-offs does it introduce?
- **Answer:** PEP 703 makes the GIL optional (`python3.13t+`) using biased reference counting and per-object locks, enabling true multi-threaded Python CPU parallelism at the cost of ~5–15% single-thread overhead and C-extension thread-safety migration.
- **Trade-Off / Production Note:** Still prefer vectorized Arrow/Rust engines (Polars/DuckDB) for bulk data transforms.

### Q124: Explain how the `asyncio` event loop schedules coroutines and why a single blocking call stalls the entire worker.
- **Answer:** `asyncio` uses cooperative multitasking on a single thread via OS I/O multiplexing (`epoll`/`kqueue`). A coroutine yields control only at `await`; a synchronous blocking call never yields, freezing all other tasks on that loop.
- **Trade-Off / Production Note:** Monitor event-loop lag (`> 50ms`) and ban sync `requests`/`psycopg2` inside `async def`.

### Q125: How do you implement bounded concurrency and backpressure in `asyncio`?
- **Answer:** Combine `asyncio.Semaphore(limit)` or an `asyncio.Queue(maxsize=N)` with `asyncio.TaskGroup()` so producers slow down when downstream consumers saturate.
- **Trade-Off / Production Note:** Prevents socket exhaustion and downstream cascading outages.

### Q126: How do you diagnose a production Python memory leak vs a CPU hotspot without restarting the service?
- **Answer:** Attach `py-spy top`/`record` (sampling profiler with near-zero overhead) for CPU flamegraphs; use `tracemalloc` snapshot diffs or `memray` in staging/canary pods to pinpoint growing allocation sites.
- **Trade-Off / Production Note:** Always profile before rewriting hot paths.

### Q127: Explain Python descriptors and how they power `@property`, `@classmethod`, and SQLAlchemy columns.
- **Answer:** Any object defining `__get__`, `__set__`, or `__delete__` intercepts attribute access on an owner class. Data descriptors (`__set__`) take precedence over instance `__dict__`.
- **Trade-Off / Production Note:** Understanding descriptors explains why ORM attribute access can trigger lazy SQL queries.

### Q128: When are metaclasses justified vs `__init_subclass__` or class decorators?
- **Answer:** 95% of class-registration and validation needs are solved cleanly by `__init_subclass__` or class decorators. Metaclasses are justified only when customizing class creation itself (e.g., `Enum`, `ABC`, Pydantic `BaseModel`).
- **Trade-Off / Production Note:** Unnecessary metaclasses hurt readability and create metaclass-conflict errors.

### Q129: How do generators and `yield from` enable O(1) memory ETL pipelines?
- **Answer:** Chained generators pull one record/chunk at a time from source -> transform -> sink without materializing intermediate collections in RAM.
- **Trade-Off / Production Note:** Protects containers from `Exit 137` OOMs when daily file sizes spike 5x.

### Q130: Explain Python's `weakref` module and when it prevents memory leaks.
- **Answer:** Weak references point to an object without incrementing its reference count, allowing caches or observer registries to let unused objects be garbage-collected automatically.
- **Trade-Off / Production Note:** Useful for in-memory object registries tied to short-lived sessions.

### Q131: Explain PostgreSQL MVCC (Multi-Version Concurrency Control) and how `VACUUM` prevents bloat.
- **Answer:** MVCC creates new row versions on `UPDATE`/`DELETE` so readers never block writers and vice versa. `autovacuum` reclaims dead tuples and prevents transaction-ID wraparound.
- **Trade-Off / Production Note:** Long-running `idle in transaction` sessions block `autovacuum`, causing severe table bloat.

### Q132: Compare PostgreSQL isolation levels (`READ COMMITTED`, `REPEATABLE READ`, `SERIALIZABLE`) for a banking ledger.
- **Answer:** `READ COMMITTED` + explicit `SELECT ... FOR UPDATE` in deterministic PK order gives high throughput with zero lost updates; `SERIALIZABLE` (SSI) prevents write skew automatically but incurs serialization aborts requiring retries.
- **Trade-Off / Production Note:** Never rely on `READ COMMITTED` without `FOR UPDATE` when checking-then-debiting balances.

### Q133: How does deterministic lock ordering eliminate database deadlocks in transfer endpoints?
- **Answer:** If Transfer(A->B) and Transfer(B->A) both sort `[src_id, dst_id]` and lock `min` before `max`, circular wait becomes mathematically impossible.
- **Trade-Off / Production Note:** Centralize lock ordering in a single repository helper so no code path bypasses it.

### Q134: How do you tune SQLAlchemy connection pools + PgBouncer for 50 FastAPI pods?
- **Answer:** Keep per-pod SQLAlchemy pools small (e.g., `pool_size=5, max_overflow=5`) and place PgBouncer in **transaction pooling** mode in front of Postgres so total server connections stay near `2–4x CPU cores`.
- **Trade-Off / Production Note:** Disable server-side prepared statements in `asyncpg`/`psycopg` when using PgBouncer transaction pooling.

### Q135: What causes `ACCESS EXCLUSIVE` lock queues during Alembic migrations and how do you avoid them?
- **Answer:** An `ALTER TABLE` waiting for an active `SELECT` blocks all subsequent queries behind it. Always set `SET lock_timeout = '2s'`, use `CREATE INDEX CONCURRENTLY`, and follow Expand-and-Contract.
- **Trade-Off / Production Note:** Never rewrite a 50M-row table inline during business hours.

### Q136: How do B-Tree, GIN, BRIN, and partial indexes differ in PostgreSQL?
- **Answer:** B-Tree handles equality/range queries; GIN indexes JSONB/arrays/full-text; BRIN is tiny and ideal for append-only time-ordered ledger tables; partial indexes (`WHERE status = 'PENDING'`) keep hot queues small and fast.
- **Trade-Off / Production Note:** A partial index on `outbox_events WHERE published_at IS NULL` stays kilobytes in size.

### Q137: Explain how Polars outperforms Pandas by 10x–50x on single-node data pipelines.
- **Answer:** Polars is written in Rust over Apache Arrow columnar memory, executes multi-threaded without the GIL, and uses a Lazy query optimizer for predicate pushdown, projection pushdown, and streaming out-of-core execution.
- **Trade-Off / Production Note:** Avoid `.map_elements()` Python UDFs inside Polars to stay 100% vectorized.

### Q138: How does Apache Arrow enable zero-copy data interchange between Polars, DuckDB, and PyArrow?
- **Answer:** All three share the standardized Arrow columnar memory layout (C Data Interface / PyCapsule), allowing DuckDB to query a Polars DataFrame directly in RAM without copying or serializing bytes.
- **Trade-Off / Production Note:** Eliminates CSV/Pickle overhead between analytical stages.

### Q139: When should you use DuckDB vs Polars vs PySpark?
- **Answer:** Use **DuckDB** for SQL-first analytics/sandboxes (`< 500 GB`), **Polars** for Python DataFrame ETL (`< 100 GB`), and **PySpark/Photon** for distributed multi-TB lakehouse transforms and Unity Catalog enterprise governance.
- **Trade-Off / Production Note:** Starting single-node-first often cuts cloud compute cost by 80%+.

### Q140: How do you securely sandbox DuckDB for analyst ad-hoc SQL queries?
- **Answer:** Query only PII-masked Parquet snapshots, parse/allowlist single-statement `SELECT`/`WITH` queries, set `enable_external_access=false`, cap `memory_limit` and `threads`, enforce `LIMIT 1000`, and log every query.
- **Trade-Off / Production Note:** Prevents OLTP contention, filesystem exfiltration (`COPY TO`), and container OOMs.

### Q141: Explain Spark's Catalyst Optimizer and Adaptive Query Execution (AQE).
- **Answer:** Catalyst optimizes logical/physical plans (predicate pushdown, column pruning); AQE dynamically re-optimizes at runtime using real shuffle stats — coalescing small shuffle partitions, converting sort-merge joins to broadcast joins, and splitting skewed partitions.
- **Trade-Off / Production Note:** Enable AQE (`spark.sql.adaptive.enabled=true`) by default on all Spark 3.5+ jobs.

### Q142: How do you diagnose and fix Spark data skew causing 199/200 tasks to finish while 1 hangs?
- **Answer:** Inspect Spark UI task duration percentiles and shuffle spill; enable AQE skew join, isolate `NULL`/sentinel keys, broadcast small dimension tables, or apply key salting (`0..N-1`) for massive skewed joins.
- **Trade-Off / Production Note:** Skew on bank omnibus accounts or `NULL` customer IDs is a classic Spark failure mode.

### Q143: Explain Delta Lake's transaction log (`_delta_log`), ACID concurrency, and Deletion Vectors.
- **Answer:** Every commit writes an atomic JSON log entry listing added/removed Parquet files, giving snapshot isolation and Time Travel. Deletion Vectors mark deleted/updated rows in roaring bitmaps without rewriting entire Parquet files (Merge-on-Read).
- **Trade-Off / Production Note:** Run periodic `OPTIMIZE` and `VACUUM` (retaining `>= 7 days`) to maintain read performance.

### Q144: Why does Delta Lake Liquid Clustering beat Hive partitioning + Z-Ordering?
- **Answer:** Hive partitioning causes small-file explosions on high-cardinality keys and rigid layouts; Liquid Clustering clusters data incrementally across multiple keys without rewriting historical data and allows changing clustering keys live.
- **Trade-Off / Production Note:** Ideal for banking tables queried by both `business_date` and `account_id`.

### Q145: Explain PySpark `pandas_udf` (Arrow-vectorized UDF) vs standard Python UDF.
- **Answer:** Standard Python UDFs serialize one row at a time via Pickle across the JVM-Python socket (slow); Arrow `pandas_udf` transfers columnar batches via Arrow memory, running 10x–50x faster.
- **Trade-Off / Production Note:** Prefer native Spark SQL / Photon expressions whenever possible — zero Python worker hop.

### Q146: How does Kafka guarantee ordering, and how does partition key selection affect it?
- **Answer:** Kafka guarantees strict ordering **only within a single partition**. Keying payment events by `account_id` preserves per-account sequence while scaling horizontally across partitions.
- **Trade-Off / Production Note:** Watch for hot keys (omnibus accounts) skewing a single partition.

### Q147: Explain Kafka consumer rebalancing and how Cooperative Sticky Assignor reduces stop-the-world pauses.
- **Answer:** Eager rebalancing revokes all partitions across all consumers during scaling/crashes; Cooperative Sticky Assignor migrates only necessary partitions incrementally without halting unaffected partitions.
- **Trade-Off / Production Note:** Tune `max.poll.interval.ms` so heavy batch processing doesn't trigger false rebalances.

### Q148: How do you handle poison-pill messages in Kafka without stalling a partition?
- **Answer:** Catch deserialization/validation errors, emit the raw payload + exception metadata + offset to a Dead-Letter Queue (DLQ) topic, commit the offset, and alert on-call for audited replay.
- **Trade-Off / Production Note:** Never loop infinitely retrying a permanently malformed JSON message.

### Q149: Explain event-time watermarks and late-arriving data in stateful streaming.
- **Answer:** A watermark (`max_event_time - allowed_lateness`) tells the engine when to finalize windowed state and evict RocksDB keys. Without a watermark, streaming state grows unboundedly until executor OOM.
- **Trade-Off / Production Note:** Route events arriving after the watermark to a late-arrival audit/recon table.

### Q150: How does Debezium log-based CDC differ from query-based (`WHERE updated_at > ?`) polling?
- **Answer:** Debezium reads PostgreSQL WAL logical replication streams in real time, capturing every insert, update, and hard delete with minimal OLTP load; polling misses deletes and uncommitted long-running transactions.
- **Trade-Off / Production Note:** Always configure `max_slot_wal_keep_size` so a stalled connector cannot fill primary disk.

### Q151: Explain Write-Audit-Publish (WAP) with a Quarantine pattern in Medallion lakehouses.
- **Answer:** Write Bronze->Silver into a staging table/branch, run automated DQ & contract assertions, route bad rows to `quarantine` (or abort if threshold exceeded), and atomically publish verified rows to Silver/Gold.
- **Trade-Off / Production Note:** Enforces row conservation: `Bronze == Silver + Quarantine`.

### Q152: How do you design an idempotent batch backfill pipeline?
- **Answer:** Parameterize by `business_date`, read immutable Bronze inputs, write atomically with `replaceWhere` (Delta) or staging-table swap, and assert row counts + reconciliation totals before marking success.
- **Trade-Off / Production Note:** Re-running any historical date must produce identical results with zero duplicates.

### Q153: Explain Unity Catalog's three-level namespace, lineage, and ABAC/RLS/Column Masking.
- **Answer:** `catalog.schema.table` unifies governance across SQL, Python, Volumes, and ML models, automatically capturing column-level lineage and enforcing row filters and dynamic PII masks at query time.
- **Trade-Off / Production Note:** Eliminates scattered storage-account SAS tokens.

### Q154: How do Databricks Asset Bundles (DABs) standardize multi-environment CI/CD?
- **Answer:** DABs define jobs, pipelines, schemas, and permissions declaratively in `databricks.yml` with `dev`/`staging`/`prod` targets, `run_as` Service Principals, and GitHub Actions OIDC deployment.
- **Trade-Off / Production Note:** Zero manual UI click-ops in production workspaces.

### Q155: Explain Azure Private Link and VNet Injection for banking data platforms.
- **Answer:** Private Link maps PaaS services (ADLS Gen2, Postgres, Key Vault, Databricks) to private IP addresses inside your VNet, disabling public internet access completely.
- **Trade-Off / Production Note:** Requires proper Private DNS Zones and hub-spoke egress filtering.

### Q156: How does OIDC Workload Identity Federation (WIF) eliminate static cloud secrets in CI/CD?
- **Answer:** GitHub Actions/Azure Pipelines mints a short-lived signed OIDC JWT scoped to repo/branch/environment; Azure Entra ID exchanges it via federated trust for a temporary access token — zero client secrets stored.
- **Trade-Off / Production Note:** Eliminates leaked-key incidents and quarterly secret-rotation outages.

### Q157: How do you implement dual-slot secret rotation in Azure Key Vault without downtime?
- **Answer:** Maintain two active credential slots (A/B), rotate the inactive slot, reload applications onto the new version, verify traffic, and only then disable the old slot.
- **Trade-Off / Production Note:** Single-slot overwrite causes immediate `401` outages.

### Q158: Explain Redis cache stampede and how single-flight locking + jittered TTL mitigates it.
- **Answer:** When a hot key expires simultaneously for 500 workers, all 500 miss and hit Postgres at once. A Redis `SET NX PX` mutex lets one worker rebuild while others serve stale or wait briefly; jittered TTL spreads expirations.
- **Trade-Off / Production Note:** Never cache authoritative spendable ledger balances without strict invalidation.

### Q159: How do you harden a Python Docker container for banking production?
- **Answer:** Use multi-stage builds with `uv sync --locked`, minimal slim/distroless base, non-root `USER`, read-only root filesystem, dropped Linux capabilities, Trivy CVE scan, CycloneDX SBOM, and Cosign image signature.
- **Trade-Off / Production Note:** Blocks container escape and supply-chain tampering.

### Q160: Explain Kubernetes HPA, PDB, resource requests/limits, and NetworkPolicies for FastAPI.
- **Answer:** Set accurate CPU/memory requests & limits (avoiding OOMKill/throttling), scale replicas via HPA on CPU/request queue, protect availability with `PodDisruptionBudget`, and enforce deny-by-default `NetworkPolicy`.
- **Trade-Off / Production Note:** Never deploy production pods without liveness/readiness probes and `SIGTERM` drain.

### Q161: How do you protect against OWASP API Top 10 (BOLA/IDOR, Mass Assignment, SSRF) in FastAPI?
- **Answer:** Check object-level ownership (`account.owner_id == user.id` or RBAC scope) on every query (BOLA), set `extra='forbid'` in Pydantic (Mass Assignment), and allowlist outbound hosts/block metadata IPs `169.254.169.254` (SSRF).
- **Trade-Off / Production Note:** Never trust client-supplied `user_id` or `role` fields in request bodies.

### Q162: How does envelope encryption with KMS / Azure Key Vault work?
- **Answer:** Data is encrypted locally with a fast symmetric Data Encryption Key (DEK, e.g. AES-256-GCM), and the DEK itself is wrapped by a Customer-Managed Key (CMK) inside Key Vault/HSM.
- **Trade-Off / Production Note:** Allows fast bulk encryption and instant cryptographic revocation via CMK rotation.

### Q163: Explain OpenTelemetry traces, metrics, and correlated logs across FastAPI + Celery + Postgres.
- **Answer:** Propagate W3C `traceparent` headers across HTTP and message queues; auto-instrument FastAPI/HTTPX/SQLAlchemy; inject `trace_id` and `correlation_id` into `structlog` JSON logs.
- **Trade-Off / Production Note:** Turns 2-hour cross-service debugging into a 30-second trace waterfall.

### Q164: Why are multi-window SLO error-budget burn-rate alerts superior to static CPU threshold alerts?
- **Answer:** Burn-rate alerts page only when user-facing availability/latency error budget is draining rapidly (e.g., 2% budget burned in 1 hour), eliminating noisy false alarms from harmless CPU bursts.
- **Trade-Off / Production Note:** Pair API SLOs with data-freshness and reconciliation-break SLOs.

### Q165: How do you prevent high-cardinality metric explosions in Prometheus/Azure Monitor?
- **Answer:** Keep metric labels strictly bounded (`route_template`, `method`, `status_class`, `domain`). Put high-cardinality IDs (`account_id`, `transaction_id`, `trace_id`) in structured logs and traces, never metric labels.
- **Trade-Off / Production Note:** Unbounded labels crash time-series databases and blow up observability bills.

### Q166: Explain the Transactional Outbox pattern vs direct dual-write to Postgres + Kafka.
- **Answer:** Dual-writing `db.commit()` then `kafka.produce()` loses events if the process crashes in between. Writing the event to an `outbox_events` table inside the same DB transaction guarantees atomic commit + at-least-once relay.
- **Trade-Off / Production Note:** Consumers must still be idempotent (`event_id` deduplication).

### Q167: How do you design an automated GL-to-Subledger reconciliation engine in Python/Polars?
- **Answer:** Normalize currencies and `Decimal` scales, full-outer-join subledger postings against GL extracts on `(business_date, currency, journal_ref)`, classify breaks (`TIMING`, `MISSING_LEG`, `AMOUNT_MISMATCH`), and route adjustments through Maker-Checker.
- **Trade-Off / Production Note:** Assert `0.00` unexplained principal variance before EOD sign-off.

### Q168: Explain bitemporal data modeling (`valid_time` vs `system_time`) in banking.
- **Answer:** `valid_time` tracks when a fact was true in the business world (`business_date`); `system_time` tracks when the bank recorded/knew it (`recorded_at_utc`). Required to reproduce historical regulatory filings after late restatements.
- **Trade-Off / Production Note:** Add automated DQ tests asserting zero overlapping validity intervals per key.

### Q169: How do you handle Parquet small-file storms in object storage (ADLS Gen2 / S3)?
- **Answer:** Target 128 MB–512 MB Parquet files with ZSTD compression; schedule Delta `OPTIMIZE` / Polars compaction jobs after streaming micro-batches and avoid over-partitioning by high-cardinality columns.
- **Trade-Off / Production Note:** 10,000 tiny 50 KB files degrade listing and metadata read latency by 50x.

### Q170: Explain the difference between Airflow, Dagster, and Databricks Lakeflow Jobs.
- **Answer:** Airflow is task-centric DAG orchestration; Dagster is software-defined asset-centric (first-class lineage/partitions/data contracts); Lakeflow Jobs/SDP is Databricks-native declarative orchestration tightly integrated with Unity Catalog.
- **Trade-Off / Production Note:** Keep orchestrator schedulers thin — offload heavy compute to containers or Databricks.

### Q171: How do you design circuit breakers, bulkheads, and jittered retries for downstream banking rails?
- **Answer:** Isolate thread/connection pools per downstream dependency (bulkhead), trip circuit breaker on sustained 5xx/timeouts to fail fast, and retry idempotent calls with exponential backoff + full jitter.
- **Trade-Off / Production Note:** Prevents one degraded vendor from taking down the entire platform.

### Q172: What is `SELECT ... FOR UPDATE NOWAIT` vs `SKIP LOCKED`?
- **Answer:** `NOWAIT` immediately raises a lock error instead of waiting (good for fail-fast interactive conflicts); `SKIP LOCKED` skips locked rows and grabs the next available row (ideal for concurrent queue workers).
- **Trade-Off / Production Note:** Never use `SKIP LOCKED` for ledger balances where every row must be processed.

### Q173: How do you verify backward/forward compatibility in Schema Registry (Avro/Protobuf/JSON)?
- **Answer:** Enforce `BACKWARD` or `FULL` compatibility in CI: only add optional fields with defaults, never rename/delete required fields or change field types in place.
- **Trade-Off / Production Note:** Allows independent rolling upgrades of producers and consumers.

### Q174: How do you implement deterministic PII redaction across logs, API errors, and AI prompts?
- **Answer:** Run a centralized regex + schema-aware scrubber masking PANs (Luhn-checked 13–19 digits), IBANs, SSNs, emails, and auth headers at every egress boundary, verified by negative CI tests.
- **Trade-Off / Production Note:** Use opaque surrogate IDs (`account_id`) for support correlation.

### Q175: Explain the difference between RBAC and ABAC (Attribute-Based Access Control) in banking.
- **Answer:** RBAC grants permissions by static role (`recon_analyst`); ABAC evaluates dynamic attributes (`user.region == row.region AND data.classification != 'RESTRICTED'`), scaling better across multi-country banks.
- **Trade-Off / Production Note:** Unity Catalog and OPA/Kyverno support hybrid RBAC + ABAC cleanly.

### Q176: How do you benchmark Python code accurately without falling for micro-benchmark traps?
- **Answer:** Warm up caches/JITs, use `time.perf_counter()`, measure realistic data sizes, track both wall time and peak RSS (`tracemalloc`), run multiple iterations reporting median/p95, and never fabricate numbers.
- **Trade-Off / Production Note:** Always verify identical functional output (especially `Decimal` totals) across compared implementations.

### Q177: Explain how `asyncio.to_thread()` works and its pitfall under heavy load.
- **Answer:** `asyncio.to_thread(fn)` runs a sync function in the default `ThreadPoolExecutor` so the event loop stays responsive, but unbounded calls still saturate the threadpool and contend on the GIL for CPU-bound Python.
- **Trade-Off / Production Note:** Use `ProcessPoolExecutor` for CPU-heavy Python and bounded semaphores for sync I/O.

### Q178: How do you handle idempotency when a downstream payment rail times out (`504`)?
- **Answer:** A `504` is an **ambiguous outcome** (the rail may have committed the payment). Never immediately refund/reverse blindly — transition to `PENDING_RECONCILIATION` and query status by `idempotency_key` first.
- **Trade-Off / Production Note:** Prevents double-crediting or unrecoverable financial loss.

### Q179: Explain Delta Lake `VACUUM` safety and why `RETAIN 0 HOURS` is dangerous in production.
- **Answer:** `VACUUM` physically deletes unreferenced Parquet files older than the retention threshold. Running `RETAIN 0 HOURS` can delete files still being read by active queries or needed for Time Travel recovery (`RB-48`).
- **Trade-Off / Production Note:** Keep retention `>= 7 days` (168 hours) in production.

### Q180: How do you prevent SQLAlchemy ORM models from leaking into domain services and API responses?
- **Answer:** Map ORM entities to immutable domain DTOs (`@dataclass(frozen=True)`) at the repository boundary and serialize via dedicated Pydantic response schemas.
- **Trade-Off / Production Note:** Prevents accidental lazy-load queries during JSON serialization and stops leaking internal DB columns.

### Q181: Explain how PostgreSQL `EXPLAIN (ANALYZE, BUFFERS)` guides query tuning.
- **Answer:** It reveals actual vs estimated row counts, Seq Scans vs Index Scans, sort/hash spills to disk, and shared buffer hits/reads, exposing stale statistics (`ANALYZE`) or missing composite indexes.
- **Trade-Off / Production Note:** Always inspect `BUFFERS` and actual rows, not just estimated cost.

### Q182: How do you handle multi-currency FX conversion with auditability?
- **Answer:** Store `source_amount`, `source_currency`, `target_amount`, `target_currency`, `fx_rate` (`Decimal` 6–8 dp), `fx_rate_timestamp_utc`, and `rate_source`, quantizing target amount with `ROUND_HALF_EVEN`.
- **Trade-Off / Production Note:** Allows exact reproduction of every historical FX posting during audits.

### Q183: What is a Saga compensating transaction and why is it NOT a database rollback?
- **Answer:** Once an external service commits, it cannot be rolled back atomically; a compensating transaction posts a new semantic inverse operation (e.g., refund/reversal journal) while preserving full history.
- **Trade-Off / Production Note:** Compensations themselves must be idempotent and retryable until they succeed.

### Q184: How do you test disaster recovery and database backups reliably?
- **Answer:** Automate periodic restore drills into an ephemeral isolated environment, run schema + trial-balance + row-count checks, and measure real RTO/RPO rather than assuming backups work.
- **Trade-Off / Production Note:** An untested backup is not a backup.

### Q185: Explain how `selectinload` differs from `joinedload` in SQLAlchemy.
- **Answer:** `joinedload` uses a SQL `LEFT OUTER JOIN` (can cause Cartesian row multiplication on collections); `selectinload` issues a second `WHERE id IN (...)` query, avoiding row duplication for one-to-many collections.
- **Trade-Off / Production Note:** Prefer `selectinload` for one-to-many and `joinedload` for many-to-one.

### Q186: How do you detect and prevent drift in Terraform / IaC environments?
- **Answer:** Run scheduled `terraform plan` drift-detection workflows in CI, lock remote state (Azure Storage blob lease), restrict production portal write access (break-glass PIM only), and require PR review on plans.
- **Trade-Off / Production Note:** Click-ops drift breaks disaster recovery rebuildability.

### Q187: Explain how CycloneDX SBOMs and Sigstore Cosign harden Python deployments.
- **Answer:** SBOMs inventory every OS and Python dependency in a container for instant zero-day CVE lookup; Cosign signs container digests via OIDC so K8s Admission Controllers reject unsigned/tampered images.
- **Trade-Off / Production Note:** Core pillar of SLSA supply-chain security.

### Q188: How do you handle schema evolution in Parquet/Delta without breaking downstream readers?
- **Answer:** Use additive schema evolution (add nullable columns with defaults), enforce data contracts at Silver, and version Gold views rather than mutating existing column types or names in place.
- **Trade-Off / Production Note:** Explicit column projections protect readers from additive schema changes.

### Q189: Explain Python's `memoryview` and buffer protocol for zero-copy binary processing.
- **Answer:** `memoryview` slices `bytes`/`bytearray` buffers without copying underlying memory, cutting allocations during high-throughput binary protocol parsing or cryptographic streaming.
- **Trade-Off / Production Note:** Especially effective for fixed-width banking mainframe file parsers.

### Q190: How do you safely handle `SIGTERM` in a Kafka consumer or Celery worker?
- **Answer:** Catch `SIGTERM`, stop polling new batches, finish processing and committing the current batch/offset within the grace period, close DB/Kafka connections, and exit `0`.
- **Trade-Off / Production Note:** Prevents duplicate processing and rebalance storms during K8s rollouts.
