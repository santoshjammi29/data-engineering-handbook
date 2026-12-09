# 210 Active-Recall Flashcards (`FC-001` – `FC-210`)

> Rapid-fire active-recall deck covering Core Python, CPython/Asyncio, FastAPI/Frontend, ACID/Ledgers, Polars/DuckDB/PySpark, Kafka/Databricks, Zero-Trust Security, Banking Controls, SRE/FinOps, and Governed AI.

| ID | Domain | Prompt / Question | Concise Answer |
| :---: | :--- | :--- | :--- |
| FC-001 | Core Python | Why avoid `float` for money? | IEEE 754 binary floats cannot represent `0.1`/`0.2` exactly; use `Decimal('0.10')` or minor-unit `int`. |
| FC-002 | Core Python | What rounding mode prevents systematic bias? | `ROUND_HALF_EVEN` (banker's rounding) rounds `.5` ties to the nearest even digit. |
| FC-003 | Core Python | Why is `Decimal(0.1)` a bug? | It converts an already imprecise binary float; always initialize from string `Decimal('0.1')`. |
| FC-004 | Core Python | Correct UTC timestamp in Python 3.11+? | `datetime.now(UTC)` — timezone-aware, replacing deprecated naive `datetime.utcnow()`. |
| FC-005 | Core Python | Why separate `business_date` and `processed_at`? | Accounting/value date can differ from UTC ingestion timestamp across cutoffs and timezones. |
| FC-006 | Core Python | `is` vs `==` in Python? | `is` tests object identity (use only for `None`/`True`/`False`); `==` tests value equality. |
| FC-007 | Core Python | Why avoid `def f(x=[]):`? | Default mutable lists are evaluated once at function definition and shared across all calls. |
| FC-008 | Core Python | `list` vs `set` membership complexity? | `list` is `O(n)` linear scan; `set` and `dict` are `O(1)` average hash lookup. |
| FC-009 | Core Python | Generator expression vs list comprehension? | Generators yield lazily in `O(1)` RAM; list comprehensions materialize all items immediately. |
| FC-010 | Core Python | Why use `zip(a, b, strict=True)`? | Raises `ValueError` on mismatched lengths instead of silently truncating rows. |
| FC-011 | Core Python | Truthiness trap with `Decimal('0.00')`? | `bool(Decimal('0.00'))` is `False`; always test `if amount is None:` for missing balances. |
| FC-012 | Core Python | `@dataclass(frozen=True, slots=True)` benefit? | Immutability, hashability, and ~40% lower memory footprint by omitting `__dict__`. |
| FC-013 | Core Python | `typing.Protocol` vs `abc.ABC`? | `Protocol` provides structural duck typing without inheritance; `ABC` requires nominal subclassing. |
| FC-014 | Core Python | How does `typing.NewType` help in banking? | Zero-runtime-cost distinct static types (e.g., `AccountId` vs `CustomerId`) checked by `mypy`. |
| FC-015 | Core Python | Why never use `assert` for authorization? | `python -O` strips all `assert` statements; raise explicit `PermissionError`/`HTTPException`. |
| FC-016 | Core Python | Safe path traversal check with `pathlib`? | `target.resolve().is_relative_to(base_dir.resolve())`. |
| FC-017 | Core Python | `secrets` vs `random` for API tokens? | `secrets` uses OS CSPRNG; `random` uses predictable Mersenne Twister. |
| FC-018 | Core Python | Constant-time secret comparison function? | `hmac.compare_digest(a, b)` prevents timing side-channel attacks. |
| FC-019 | Core Python | Why avoid `f-strings` in `logger.debug()`? | Eagerly formats strings even when `DEBUG` is disabled; use `%s` or `structlog` kwargs. |
| FC-020 | Core Python | `collections.deque(maxlen=N)` use case? | O(1) append/pop sliding windows with automatic bounded memory. |
| FC-021 | Core Python | Why is `isinstance(True, int)` `True`? | `bool` subclasses `int` (`True == 1`); check `bool` before `int` in strict validators. |
| FC-022 | Core Python | Python `str` vs `bytes`? | `str` is Unicode code points; `bytes` is raw 8-bit octets; always specify `encoding='utf-8'`. |
| FC-023 | Core Python | Exception chaining syntax? | `raise DomainError('msg') from exc` preserves original root-cause traceback. |
| FC-024 | Core Python | Why `uv sync --locked` in CI? | Enforces deterministic hash-verified lockfile installs and prevents supply-chain drift. |
| FC-025 | Core Python | What does `field(repr=False)` prevent? | Stops sensitive dataclass attributes (tokens/PII) from leaking into logs and tracebacks. |
| FC-026 | Core Python | `dict.get(k, d)` vs `dict.setdefault(k, d)`? | `get` does not mutate the dict; `setdefault` inserts `d` when `k` is absent. |
| FC-027 | Core Python | `sort()` vs `sorted()`? | `list.sort()` mutates in place returning `None`; `sorted()` returns a new list for any iterable. |
| FC-028 | Core Python | What does `contextlib.ExitStack` solve? | Manages a dynamic number of context managers with guaranteed LIFO cleanup. |
| FC-029 | Core Python | Why `enum.StrEnum` (3.11+) in APIs? | Serializes cleanly as JSON strings while keeping `mypy` exhaustiveness checking. |
| FC-030 | Core Python | LEGB scope resolution order? | Local -> Enclosing -> Global -> Built-in. |
| FC-031 | Concurrency | When is the CPython GIL released? | During blocking I/O, `time.sleep`, and native C/Rust extensions (Polars, DuckDB, NumPy). |
| FC-032 | Concurrency | Best primitive for 500 concurrent HTTP calls? | `asyncio` + shared `httpx.AsyncClient` + `asyncio.Semaphore`. |
| FC-033 | Concurrency | Best primitive for CPU-bound pure Python? | `ProcessPoolExecutor` (or rewrite hot loop in Polars/Rust/C++). |
| FC-034 | Concurrency | Why never call `requests.get()` in `async def`? | Blocks the single-threaded event loop, stalling all concurrent requests on that worker. |
| FC-035 | Concurrency | How does FastAPI handle plain `def` routes? | Offloads them to AnyIO's bounded threadpool (default 40 threads) automatically. |
| FC-036 | Concurrency | `asyncio.TaskGroup` vs `asyncio.gather`? | `TaskGroup` (3.11+) cancels sibling tasks automatically on failure and raises `ExceptionGroup`. |
| FC-037 | Concurrency | Why `ContextVar` instead of `threading.local()`? | `ContextVar` isolates request context (`correlation_id`) per coroutine on one thread. |
| FC-038 | Concurrency | Best low-overhead live Python CPU profiler? | `py-spy` (sampling profiler attaching externally without restarting the process). |
| FC-039 | Concurrency | Built-in stdlib Python memory leak tracer? | `tracemalloc` snapshot diffs pinpointing allocation file/line growth. |
| FC-040 | Concurrency | What is PEP 703? | Optional free-threaded (no-GIL) CPython build (`3.13t+`) enabling multi-threaded CPU execution. |
| FC-041 | Concurrency | What happens on unbounded `asyncio.gather(*10k)`? | Ephemeral port/socket exhaustion, memory spike, and downstream cascading failures. |
| FC-042 | Concurrency | Memory leak trap with `@lru_cache` on methods? | Caches `self` reference indefinitely, preventing instance garbage collection. |
| FC-043 | Concurrency | How to bound concurrency in `asyncio`? | `async with asyncio.Semaphore(max_concurrent): ...`. |
| FC-044 | Concurrency | What is `asyncio.to_thread()`? | Runs a sync blocking function in the default threadpool without freezing the event loop. |
| FC-045 | Concurrency | How does CPython GC complement refcounting? | Generational cyclic GC (Gen 0/1/2) collects reference cycles refcounting alone cannot free. |
| FC-046 | Concurrency | Exit code `137` in Docker/Kubernetes? | `128 + 9 (SIGKILL)` — almost always container OOMKilled by kernel cgroup limit. |
| FC-047 | Concurrency | Why handle `SIGTERM` gracefully? | Drains in-flight requests and commits Kafka offsets before pod termination. |
| FC-048 | Concurrency | What is `PYTHONASYNCIODEBUG=1`? | Enables slow-callback warnings (>100ms) and unawaited coroutine detection in dev/staging. |
| FC-049 | Concurrency | What is `memoryview`? | Zero-copy sliceable view over binary buffers (`bytes`/`bytearray`). |
| FC-050 | Concurrency | What is backpressure? | Slowing upstream producers (via bounded queues/semaphores) when downstream consumers saturate. |
| FC-051 | Concurrency | Why avoid `asyncio.Lock` re-entry? | `asyncio.Lock` is non-reentrant; awaiting it twice in nested coroutines deadlocks the task. |
| FC-052 | Concurrency | Event-loop lag SLI threshold? | Healthy `< 10ms`; warning `> 50ms`; critical stall `> 500ms`. |
| FC-053 | Concurrency | Why use `uvloop` with Uvicorn? | Cython/libuv event loop drop-in delivering faster socket I/O than stdlib selector loop. |
| FC-054 | Concurrency | What is `faulthandler`? | Stdlib module that dumps Python stack traces of all threads on segfault or `SIGUSR1`. |
| FC-055 | Concurrency | How does `weakref` prevent cache leaks? | References objects without incrementing refcount so GC reclaims unused entries. |
| FC-056 | FastAPI | What does `ConfigDict(extra='forbid')` prevent? | Rejects undocumented extra JSON fields (HTTP 422), stopping mass-assignment bugs. |
| FC-057 | FastAPI | Why share one `httpx.AsyncClient` in `lifespan`? | Reuses TCP/TLS connection pools and prevents ephemeral port exhaustion. |
| FC-058 | FastAPI | RFC 7807 Problem Details content-type? | `application/problem+json` with `type`, `title`, `status`, `detail`, and `correlation_id`. |
| FC-059 | FastAPI | `/health/live` vs `/health/ready`? | Liveness checks process responsiveness only; readiness checks DB/cache dependencies. |
| FC-060 | FastAPI | `401 Unauthorized` vs `403 Forbidden`? | `401` = unauthenticated/invalid token; `403` = authenticated but lacks permission. |
| FC-061 | FastAPI | Why cursor pagination beats `OFFSET`? | Keyset pagination uses indexes in `O(log n)` and avoids row skips/dupes during writes. |
| FC-062 | FastAPI | How to safely retry `POST /payments`? | Only with a client-generated `Idempotency-Key` + exponential backoff + full jitter. |
| FC-063 | FastAPI | Why reject `allow_origins=['*']` with credentials? | Exposes authenticated cookies/sessions to cross-origin data theft. |
| FC-064 | FastAPI | What is FastAPI `BackgroundTasks` limitation? | In-process only — tasks are lost on pod crash/restart; use durable queues for critical work. |
| FC-065 | FastAPI | How to test FastAPI async without a real port? | `httpx.AsyncClient(transport=ASGITransport(app=app))` + `app.dependency_overrides`. |
| FC-066 | FastAPI | Why return `202 Accepted` for heavy jobs? | Avoids HTTP proxy timeouts and frees ASGI workers while clients poll job status. |
| FC-067 | FastAPI | Pydantic v2 `model_dump(mode='json')` benefit? | Serializes `Decimal`, `UUID`, and `datetime` to JSON-safe primitives in Rust. |
| FC-068 | FastAPI | How to handle `Idempotency-Key` payload mismatch? | Compare payload SHA-256 hash; return `409 Conflict` if same key is reused with different data. |
| FC-069 | FastAPI | Why version APIs via `/v1/` + `oasdiff`? | Prevents silent breaking changes for Streamlit UI and external partners. |
| FC-070 | FastAPI | How to prevent SSRF in outbound URL fetchers? | Allowlist permitted hosts/schemes and block RFC1918 + cloud metadata `169.254.169.254`. |
| FC-071 | Frontend | Streamlit execution model? | Reruns the Python script top-to-bottom on every widget interaction. |
| FC-072 | Frontend | Prevent Streamlit API storms? | Wrap reads in `@st.cache_data(ttl=30)` and batch inputs inside `st.form`. |
| FC-073 | Frontend | Should Streamlit hold direct OLTP DB credentials? | Never — route all reads/mutations through authenticated FastAPI endpoints (`ADR-001`). |
| FC-074 | Frontend | Streamlit-to-React migration threshold (`ADR-001`)? | Public customer-facing portal, `> 300` concurrent users/replica, or bespoke WCAG/SPA UX. |
| FC-075 | Frontend | When choose Plotly Dash over Streamlit? | Complex multi-chart cross-filtering requiring fine-grained reactive callback DAGs. |
| FC-076 | Frontend | How does Reflex differ from Streamlit? | Compiles Python state/UI to Next.js/React communicating over WebSockets. |
| FC-077 | Frontend | How does NiceGUI work? | Pairs FastAPI backend with Vue/Quasar components over WebSockets without full reruns. |
| FC-078 | Frontend | Why pair red/green UI badges with text? | WCAG 2.2 AA accessibility and color-blind safety during high-stress P1 ops triage. |
| FC-079 | Frontend | Why is hiding a UI button NOT security? | Any user with a valid JWT can call the FastAPI endpoint directly; enforce RBAC server-side. |
| FC-080 | Frontend | Why display `as_of_utc` on analytics dashboards? | Communicates bounded analytical snapshot freshness clearly to banking analysts. |
| FC-081 | FastAPI | What is BOLA / IDOR (OWASP API1)? | Broken Object Level Authorization — failing to verify user owns/can access requested `account_id`. |
| FC-082 | FastAPI | How to secure dynamic `ORDER BY` parameters? | Map user sort strings through an explicit Python `dict`/`Enum` allowlist to column objects. |
| FC-083 | FastAPI | What is `Annotated[Session, Depends(get_db)]`? | Modern FastAPI typed dependency injection avoiding repeated `Depends()` boilerplate. |
| FC-084 | FastAPI | How to avoid unbounded file upload OOM? | Stream `UploadFile` in fixed chunks enforcing max byte size and MIME magic-byte check. |
| FC-085 | FastAPI | Purpose of `X-Correlation-ID`? | Links UI clicks, FastAPI logs, worker jobs, and DB traces for a single end-to-end request. |
| FC-086 | Ledger | Fundamental double-entry ledger invariant? | `SUM(debits) == SUM(credits)` per journal batch and currency at all times. |
| FC-087 | Ledger | How do you correct a posted ledger error? | Never `UPDATE`/`DELETE`; append a compensating reversal journal linking `reverses_entry_id`. |
| FC-088 | Ledger | Best SQL column types for monetary amounts? | `NUMERIC(18, 4)` (exact decimal) or `BIGINT` minor units with explicit ISO currency scale. |
| FC-089 | Database | How to eliminate bidirectional transfer deadlocks? | Deterministic primary-key lock ordering (`sorted([src_id, dst_id])`) before `FOR UPDATE`. |
| FC-090 | Database | Never do WHAT inside an open DB transaction? | Never make external HTTP/RPC calls — holds row locks and exhausts connection pools. |
| FC-091 | Database | What is the Transactional Outbox pattern? | Insert domain event into `outbox_events` in the same ACID DB transaction as state mutation. |
| FC-092 | Database | Purpose of `FOR UPDATE SKIP LOCKED`? | Lets concurrent outbox/job workers claim distinct rows without blocking or duplicating. |
| FC-093 | Database | What causes SQLAlchemy N+1 queries? | Accessing lazy-loaded relationships inside a loop; fix with `selectinload`/`joinedload`. |
| FC-094 | Database | `selectinload` vs `joinedload`? | `selectinload` avoids row multiplication for one-to-many; `joinedload` uses `LEFT JOIN` for many-to-one. |
| FC-095 | Database | SQLAlchemy `flush()` vs `commit()`? | `flush()` sends SQL inside the open TX (assigns PKs, still rollback-able); `commit()` persists. |
| FC-096 | Database | Why use PgBouncer in transaction pooling mode? | Multiplexes hundreds of app pod connections onto a small pool of Postgres server backends. |
| FC-097 | Database | Expand-and-Contract migration phases? | 1) Add nullable col -> 2) Dual write -> 3) Backfill + concurrent index -> 4) Switch reads -> 5) Drop old. |
| FC-098 | Database | Why set `SET lock_timeout = '2s'` in Alembic? | Prevents `ALTER TABLE` from queuing behind slow reads and blocking all production writes. |
| FC-099 | Database | Why `CREATE INDEX CONCURRENTLY`? | Builds index without taking a write-blocking table lock on live production tables. |
| FC-100 | Database | How does Postgres MVCC handle readers/writers? | Creates row versions so readers never block writers; `autovacuum` reclaims dead tuples. |
| FC-101 | Database | What does `idle in transaction` harm? | Holds locks, consumes pool slots, and blocks `autovacuum` from reclaiming dead tuples. |
| FC-102 | Database | When to use a Partial Index? | Indexing only hot subset rows (e.g., `WHERE published_at IS NULL` on outbox table). |
| FC-103 | Database | When to use a BRIN index? | Huge append-only time-ordered ledger/audit tables where physical order matches timestamp. |
| FC-104 | Database | Optimistic vs Pessimistic locking? | Pessimistic locks up front (`FOR UPDATE`); optimistic checks `WHERE version = :v` and retries. |
| FC-105 | Database | How to solve hot omnibus account contention? | Shard omnibus account into `N` sub-accounts hashed by `transaction_id`, then sweep to GL. |
| FC-106 | Database | What is `pool_pre_ping=True` in SQLAlchemy? | Tests stale/dropped connections before checkout to avoid intermittent EOF errors. |
| FC-107 | Database | Why isolate OLAP from OLTP (`ADR-004`)? | Heavy analytical scans evict OLTP buffer pools and cause payment latency/lock spikes. |
| FC-108 | Caching | What is a Redis cache stampede? | Simultaneous expiry of a hot key sending hundreds of workers to hammer Postgres at once. |
| FC-109 | Caching | How to prevent cache stampede? | Single-flight `SET NX PX` mutex + jittered TTLs + stale-while-revalidate. |
| FC-110 | Caching | Should live spendable balances be cached in Redis? | No — stale balances risk overdrafts; read authoritative balances from OLTP. |
| FC-111 | Ledger | What is `business_date` vs `value_date` vs `processed_at`? | Accounting date vs settlement interest date vs UTC system recording timestamp. |
| FC-112 | Ledger | What is bitemporal modeling? | Tracking both business validity (`valid_from`/`valid_to`) and system knowledge (`recorded_at`). |
| FC-113 | Ledger | Why use `CHECK (approver_id <> creator_id)`? | Enforces Maker-Checker segregation of duties at the database engine layer. |
| FC-114 | Database | What does `EXPLAIN (ANALYZE, BUFFERS)` reveal? | Actual execution times, row-estimate skew, Seq vs Index scans, disk spills, and buffer hits. |
| FC-115 | Database | What is PostgreSQL `SQLSTATE 40P01`? | Deadlock detected — abort one transaction so the other can proceed. |
| FC-116 | Database | Why `NOT NULL NOT VALID` + `VALIDATE CONSTRAINT`? | Adds NOT NULL/CHECK constraints to huge tables without long `ACCESS EXCLUSIVE` locks. |
| FC-117 | Database | What is a Saga compensating transaction? | A new inverse posting (e.g., refund/reversal) that semantically undoes a committed step. |
| FC-118 | Database | What to do on ambiguous `504` payment timeout? | Enter `PENDING_RECONCILIATION` and query rail status by `idempotency_key` before reversing. |
| FC-119 | Database | Why avoid `SELECT *` in production repositories? | Breaks on schema drift, wastes memory/network, and blocks index-only scans. |
| FC-120 | Database | What is TOCTOU race in unique inserts? | Time-of-check-to-time-of-use; enforce DB `UNIQUE` constraint and catch `IntegrityError`. |
| FC-121 | Data Engines | Why is Polars faster than Pandas? | Multi-threaded Rust engine over Apache Arrow with lazy query optimization and no GIL. |
| FC-122 | Data Engines | Why prefer `pl.scan_parquet()` over `read_parquet()`? | Enables predicate pushdown, projection pushdown, and out-of-core streaming execution. |
| FC-123 | Data Engines | Why ban `.map_elements()` in Polars? | Drops back into single-threaded Python row-by-row, destroying 50x Rust vectorization. |
| FC-124 | Data Engines | How do Polars and DuckDB share data zero-copy? | Via the Apache Arrow C Data Interface / PyCapsule columnar memory layout. |
| FC-125 | Data Engines | Rule of thumb: Polars/DuckDB vs PySpark? | `< 100 GB` single-node Polars/DuckDB; `> 100 GB` or enterprise UC governance -> PySpark/Photon. |
| FC-126 | Data Engines | 4 controls for a Read-Only DuckDB Sandbox? | Masked Parquet only, `SELECT`-only AST allowlist, `enable_external_access=false`, memory/row caps. |
| FC-127 | Lakehouse | What is Write-Audit-Publish (WAP)? | Write to staging -> run DQ/contract gates -> publish atomically or quarantine/abort. |
| FC-128 | Lakehouse | Row-conservation invariant with Quarantine? | `Bronze_count == Silver_count + Quarantine_count` (zero silent drops). |
| FC-129 | Lakehouse | Optimal Parquet file size and compression? | 128 MB–512 MB target file size with ZSTD compression. |
| FC-130 | Lakehouse | Why Delta Liquid Clustering beats Hive partitioning? | Incremental multi-key clustering without small-file storms or full historical rewrites. |
| FC-131 | Lakehouse | What are Delta Deletion Vectors? | Roaring bitmaps marking deleted/updated rows (Merge-on-Read) without rewriting Parquet files. |
| FC-132 | Lakehouse | Why never run `VACUUM RETAIN 0 HOURS` in prod? | Deletes files needed by active readers and destroys Delta Time Travel recovery. |
| FC-133 | Lakehouse | What is Delta UniForm? | Generates Iceberg/Hudi metadata alongside Delta commits for zero-copy multi-engine reads. |
| FC-134 | Lakehouse | How to make batch backfills idempotent? | Overwrite single `business_date` partitions atomically using `replaceWhere`. |
| FC-135 | PySpark | What does Spark AQE optimize at runtime? | Coalesces small shuffle partitions, converts sort-merge to broadcast joins, splits skewed tasks. |
| FC-136 | PySpark | Classic cause of Spark Driver OOM? | Calling `.collect()` or `.toPandas()` on a large DataFrame. |
| FC-137 | PySpark | How to fix 199/200 Spark straggler task skew? | Enable AQE skew join, isolate `NULL`/sentinel keys, broadcast small tables, or salt join keys. |
| FC-138 | PySpark | Why prefer native Spark SQL over Python UDFs? | Native Catalyst/Photon runs in C++/JVM without JVM-to-Python serialization overhead. |
| FC-139 | PySpark | When to use Arrow `pandas_udf`? | Only when native Spark SQL cannot express logic; transfers columnar Arrow batches 10x–50x faster. |
| FC-140 | PySpark | What is Databricks Photon? | Vectorized C++ execution engine replacing JVM stages for SQL and DataFrame workloads. |
| FC-141 | Streaming | Where does Kafka guarantee strict ordering? | Strictly within a **single partition** (key by `account_id` for per-account order). |
| FC-142 | Streaming | Why assume at-least-once delivery everywhere? | Network/worker crashes after commit cause redelivery; make every consumer idempotent on `event_id`. |
| FC-143 | Streaming | How to handle a poison-pill Kafka message? | Route payload + error metadata to a Dead-Letter Queue (DLQ), commit offset, and alert. |
| FC-144 | Streaming | Why are event-time watermarks mandatory in stateful streaming? | Evict expired state keys from RocksDB; without watermarks, state grows until OOM. |
| FC-145 | Streaming | Debezium log-based CDC vs `updated_at` polling? | Debezium reads WAL in real time capturing hard deletes with minimal OLTP load. |
| FC-146 | Streaming | Critical Postgres safeguard for Debezium CDC? | Set `max_slot_wal_keep_size` so a stalled connector cannot fill primary disk with WAL. |
| FC-147 | Streaming | What does Schema Registry `BACKWARD` compatibility enforce? | New schema can read old data (additive optional fields only; no renames/type breaks). |
| FC-148 | Streaming | Benefit of Kafka Cooperative Sticky Assignor? | Incremental partition rebalancing without stop-the-world pauses across unaffected consumers. |
| FC-149 | Orchestration | Why keep Airflow schedulers/workers thin? | Offload heavy Polars/Spark compute to K8s/Databricks so scheduler stays stable. |
| FC-150 | Orchestration | How does Dagster differ from Airflow? | Asset-centric (tracks data assets, partitions, contracts, and lineage natively) vs task-centric. |
| FC-151 | Databricks | What are Databricks Asset Bundles (DABs)? | Declarative `databricks.yml` IaC for jobs, pipelines, apps, and targets promoted via Git CI/CD. |
| FC-152 | Databricks | Why run prod jobs under Service Principals (`run_as`)? | Offboarding an engineer must never break nightly production pipelines. |
| FC-153 | Databricks | What does Unity Catalog govern? | Tables, Volumes, Views, Functions, and ML Models with lineage, RBAC/ABAC, RLS, and masking. |
| FC-154 | Databricks | Where do FinOps DBU usage logs live? | `system.billing.usage` and `system.query.history` in Databricks System Tables. |
| FC-155 | Cloud | What does Azure Private Link guarantee? | PaaS data planes (ADLS, Postgres, Key Vault, Databricks) stay on private VNet IPs — zero public internet. |
| FC-156 | Cloud | What is Azure SHIR in ADF? | Self-Hosted Integration Runtime bridging on-prem/private networks to cloud ADLS; deploy 2+ nodes HA. |
| FC-157 | Lakehouse | What is SCD Type 2? | Tracks historical attribute changes via `valid_from`, `valid_to`, and `is_current` rows. |
| FC-158 | Lakehouse | What is a Quarantine table? | Holds rows failing DQ/contract gates with error reasons for triage and replay without blocking valid data. |
| FC-159 | Data Engines | Polars `collect(engine='streaming')` benefit? | Processes datasets larger than RAM in bounded chunks. |
| FC-160 | Lakehouse | How to recover from a bad Delta overwrite? | `RESTORE TABLE ... TO VERSION AS OF <good_version>` (verify `VACUUM` hasn't purged files). |
| FC-161 | Security | How does OIDC Workload Identity Federation (WIF) work? | Exchanges short-lived signed CI/workload JWT for cloud access token — zero static secrets. |
| FC-162 | Security | Why dual-slot secret rotation in Key Vault? | Slot A/B overlap lets pods reload new credentials before disabling old ones — zero outage. |
| FC-163 | Security | What is Envelope Encryption? | Fast local DEK encrypts data; KMS/Key Vault CMK wraps the DEK. |
| FC-164 | Security | First action when a secret is committed to Git? | **Revoke and rotate the secret immediately**, then audit logs and scrub history. |
| FC-165 | Security | What is PCI-DSS scope minimization? | Tokenize PANs at edge CDE vault so downstream APIs and lakehouse store only surrogate tokens. |
| FC-166 | Security | How to satisfy GDPR RTBF on immutable ledgers? | Store PII in segregated table or crypto-shred per-customer KMS key while retaining anonymized ledger. |
| FC-167 | Security | What is STRIDE threat modeling? | Spoofing, Tampering, Repudiation, Information Disclosure, Denial of Service, Elevation of Privilege. |
| FC-168 | Security | What is a CycloneDX SBOM? | Machine-readable dependency bill of materials enabling instant zero-day CVE blast-radius lookup. |
| FC-169 | Security | What does Sigstore Cosign provide? | Keyless OIDC cryptographic image signing verified by Kubernetes Admission Controllers. |
| FC-170 | Security | Why use non-root + read-only rootfs in Docker? | Limits blast radius if an attacker achieves RCE inside a container. |
| FC-171 | Security | What is WORM storage for audit logs? | Write-Once-Read-Many immutable storage preventing even compromised admins from deleting logs. |
| FC-172 | Security | What is Entra ID PIM break-glass access? | Time-boxed, peer-approved, fully audited just-in-time production elevation (zero standing access). |
| FC-173 | Banking | What is Maker-Checker dual control? | Segregation of duties requiring `approver_id != creator_id` for high-risk mutations. |
| FC-174 | Banking | 4 core pillars of BCBS 239? | Accuracy & Integrity, Completeness, Timeliness, and Adaptability/Lineage. |
| FC-175 | Banking | What does EU DORA mandate for data platforms? | ICT risk governance, tested RPO/RTO resilience, third-party concentration controls, and cloud exit plans. |
| FC-176 | Banking | What is SR 11-7? | Supervisory Guidance on Model Risk Management (validation, versioning, drift monitoring, governance). |
| FC-177 | Banking | What is a GL-to-Subledger reconciliation break? | Non-zero discrepancy between operational transaction subledger and General Ledger control totals. |
| FC-178 | Banking | What is a Strangler Fig mainframe migration? | Incremental domain cutover behind an API facade verified by a penny-exact Shadow Parity Harness. |
| FC-179 | SRE | Why alert on SLO burn rates instead of raw CPU? | Pages only when user/data error budgets drain rapidly, eliminating noisy false alarms. |
| FC-180 | SRE | What are the 4 Golden Signals? | Latency, Traffic, Errors, and Saturation (plus Data Freshness & Recon Breaks for data platforms). |
| FC-181 | SRE | Why avoid high-cardinality Prometheus labels? | Labels like `user_id`/`account_id` explode time-series counts and crash/overbill metric stores. |
| FC-182 | SRE | What is tail-based trace sampling? | Buffers traces briefly to keep 100% of errors and slow p99 requests while sampling routine 200s. |
| FC-183 | SRE | What is a Bulkhead pattern? | Isolating thread/connection pools per workload so reporting spikes cannot starve payments. |
| FC-184 | SRE | What is a Circuit Breaker? | Fails fast when a downstream dependency is degraded, preventing thread exhaustion and retry storms. |
| FC-185 | SRE | Why add Full Jitter to exponential backoff? | Spreads retry attempts randomly so clients don't synchronize into thundering herds. |
| FC-186 | SRE | Why cap retries across multi-hop APIs? | 3 retries across 4 hops amplifies outage load by `4^4 = 256x`. |
| FC-187 | SRE | What is a PodDisruptionBudget (PDB)? | Guarantees minimum available replicas during voluntary K8s node drains and upgrades. |
| FC-188 | SRE | RPO vs RTO in Disaster Recovery? | RPO = max acceptable data loss window; RTO = max acceptable downtime to recover. |
| FC-189 | SRE | Why fence the old primary before DR failover? | Prevents split-brain dual writes if the primary region partially recovers. |
| FC-190 | SRE | Active-Passive vs Active-Active for ledgers? | Warm Active-Passive avoids cross-region write conflicts and 2x+ cost while hitting strict RPO/RTO. |
| FC-191 | SRE | Why run quarterly backup restore drills? | An untested backup is not a backup — verifies keys, permissions, and schema integrity. |
| FC-192 | FinOps | 4 mandatory cloud/Databricks resource tags? | `domain`, `env`, `cost_center`, and `owner` enforced by CI/Azure Policy. |
| FC-193 | FinOps | Fastest Databricks FinOps quick win? | 15-minute idle auto-termination on all-purpose clusters + right-sizing to Serverless/Polars. |
| FC-194 | FinOps | How to apportion shared SQL Warehouse costs? | Proportionally by query execution time per user/group from `system.query.history`. |
| FC-195 | Architecture | Modular Monolith extraction triggers (`ADR-002`)? | Independent scaling (e.g., 50x Fraud ML), PCI blast-radius isolation, or `> 3` squads contending. |
| FC-196 | Architecture | What is CQRS? | Command Query Responsibility Segregation — separate OLTP write models from optimized read models. |
| FC-197 | Architecture | CAP / PACELC choice for a banking ledger? | CP during partitions (prevent overdrafts); PC/EC trades cross-region latency for consistency. |
| FC-198 | Architecture | Federated Data Mesh core balance? | Decentralize domain data-product ownership; centralize governance metadata/policies in Unity Catalog. |
| FC-199 | Architecture | What is an ADR? | Immutable 1-page Architecture Decision Record capturing context, options, decision, and reversal triggers. |
| FC-200 | Architecture | What are Paved Roads (IDP)? | Golden self-serve repo templates with built-in CI, OIDC, OTel, and controls so compliant = fastest. |
| FC-201 | Governed AI | 5 pillars of Governed AI (`ADR-005`)? | PII redaction gateway, prompt-injection guard, ACL-grounded citations, zero write tools, mandatory HITL. |
| FC-202 | Governed AI | Why grant ZERO write tools to banking LLMs? | Indirect prompt injection in transaction memos could hijack autonomous write tools. |
| FC-203 | Governed AI | How does a pre-inference PII gateway work? | Deterministically masks PANs, IBANs, SSNs, and emails before any prompt reaches an LLM. |
| FC-204 | Governed AI | What must an AI MRM audit log record? | `model_id`, `prompt_version`, `retrieval_doc_ids`, `redaction_count`, `citations`, and `human_decision`. |
| FC-205 | Governed AI | Why pin immutable model snapshot IDs + `temp=0`? | Prevents silent upstream model drift and maximizes reproducibility for SR 11-7 audits. |
| FC-206 | Governed AI | What belongs in a Governed AI CI Golden Eval? | Citation faithfulness (`>= 98%`), PII leak rate (`0%`), injection refusal (`100%`), schema validity (`100%`). |
| FC-207 | Governed AI | What is indirect prompt injection? | Adversarial instructions hidden inside untrusted data (wire memos, PDFs, emails) retrieved into context. |
| FC-208 | Governed AI | Why use an internal AI Gateway? | Centralizes PII redaction, token budgets, audit logging, and DORA multi-model fallback routing. |
| FC-209 | Architecture | Clean Architecture dependency rule? | Inner domain logic has zero imports of outer frameworks (FastAPI, SQLAlchemy, Streamlit). |
| FC-210 | Architecture | Single most important banking engineering rule? | Verify invariants continuously via automated tests, reconciliation, and rehearsed failure drills. |
