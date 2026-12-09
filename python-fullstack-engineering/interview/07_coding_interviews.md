# Coding, Debugging, Code-Review & Output-Prediction Drills (`Q321` – `Q375`)

> 55 hands-on technical drills testing real Python semantics, `Decimal` finance, FastAPI/SQLAlchemy bugs, Polars/PySpark tuning, and security code review.

---

### Q321: [Output Prediction] What does `Decimal(0.1) == Decimal('0.1')` evaluate to and why?
- **Expected Solution / Analysis:** `False`. `Decimal(0.1)` converts the imprecise IEEE 754 binary float (`0.10000000000000000555...`), whereas `Decimal('0.1')` is exact.
- **Key Takeaway:** Always initialize `Decimal` from strings or integers.

### Q322: [Debugging] Spot the bug: `def add_leg(leg, legs=[]): legs.append(leg); return legs`.
- **Expected Solution / Analysis:** Mutable default list `[]` is shared across all calls, leaking legs from previous journals into subsequent ones.
- **Key Takeaway:** Fix: `legs: list[Leg] | None = None; items = [] if legs is None else list(legs)`.

### Q323: [Coding] Write a pure Python function to split `Decimal('100.00')` evenly across 3 accounts without losing or inventing a penny.
- **Expected Solution / Analysis:** Compute `base = (total / n).quantize(Decimal('0.01'), ROUND_DOWN)` and distribute `remainder_cents = int((total - base * n) * 100)` across the first `remainder_cents` buckets (`33.34, 33.33, 33.33`).
- **Key Takeaway:** Assert `sum(parts) == total` as an invariant.

### Q324: [Code Review] Review: `if not account.balance: raise ValueError('Missing balance')`.
- **Expected Solution / Analysis:** Critical bug: `Decimal('0.00')` is falsy! A valid zero-balance account raises `ValueError`.
- **Key Takeaway:** Fix: `if account.balance is None:`.

### Q325: [Debugging] Why does `async def get_rate(): return requests.get(URL).json()` cause p99 latency spikes on `/health/live`?
- **Expected Solution / Analysis:** `requests.get()` is blocking synchronous I/O inside `async def`, freezing the single asyncio event loop for all concurrent requests.
- **Key Takeaway:** Fix: use shared `httpx.AsyncClient` with `await client.get(URL)`.

### Q326: [Coding] Implement deterministic lock ordering for transferring funds between two accounts `(src_id, dst_id)` in SQLAlchemy.
- **Expected Solution / Analysis:** `first, second = sorted((src_id, dst_id))`; query `select(Account).where(Account.id.in_([first, second])).order_by(Account.id).with_for_update()`.
- **Key Takeaway:** Eliminates circular deadlocks (`SQLSTATE 40P01`).

### Q327: [Output Prediction] What is the length of `{1: 'a', True: 'b', 1.0: 'c'}`?
- **Expected Solution / Analysis:** `1`. Because `1 == True == 1.0` and all three hash identically (`hash(1) == hash(True) == hash(1.0)`), the dict ends up as `{1: 'c'}`.
- **Key Takeaway:** Check `isinstance(x, bool)` before `isinstance(x, int)` in validators.

### Q328: [Code Review] Review: `query = f"SELECT * FROM accounts ORDER BY {sort_col}"`.
- **Expected Solution / Analysis:** SQL injection vulnerability via dynamic column identifier. Parameterization cannot bind column names.
- **Key Takeaway:** Fix: map `sort_col` through an allowlist `ALLOWED_SORTS = {'created_at': Account.created_at, 'id': Account.id}`.

### Q329: [Coding] Write a generator that streams a 5 GB CSV file and yields `(currency, Decimal)` sums in `O(number_of_currencies)` memory.
- **Expected Solution / Analysis:** Open with `csv.DictReader`, accumulate `totals[row['currency']] += Decimal(row['amount'])` into `defaultdict(Decimal)` without calling `list(reader)`.
- **Key Takeaway:** Constant memory regardless of row count.

### Q330: [Debugging] Why does `@lru_cache(maxsize=1024)` on `class FxService: def get_rate(self, pair): ...` leak memory?
- **Expected Solution / Analysis:** `lru_cache` holds strong references to `self` in its cache key tuple, preventing `FxService` instances from ever being garbage-collected.
- **Key Takeaway:** Cache pure module-level functions or use `weakref` / explicit TTL cache.

### Q331: [Output Prediction] What does `[f() for f in [lambda: i for i in range(3)]]` return?
- **Expected Solution / Analysis:** `[2, 2, 2]` due to late binding of loop variable `i` in closures.
- **Key Takeaway:** Fix: bind default arg `lambda i=i: i` or use `functools.partial`.

### Q332: [Coding] Implement a constant-time HMAC-SHA256 webhook signature verifier in Python.
- **Expected Solution / Analysis:** Compute `expected = hmac.new(secret, raw_body, hashlib.sha256).hexdigest()` and verify with `hmac.compare_digest(expected, header_sig)` plus timestamp skew `< 300s`.
- **Key Takeaway:** Prevents timing attacks and replay attacks.

### Q333: [Code Review] Review: `open(Path('/exports') / user_filename).read()`.
- **Expected Solution / Analysis:** Path traversal vulnerability: `user_filename = '../../etc/passwd'` or `'/etc/passwd'` escapes `/exports`!
- **Key Takeaway:** Fix: `target = (BASE / user_filename).resolve(); if not target.is_relative_to(BASE.resolve()): raise PermissionError()`.

### Q334: [Coding] Implement a Polars lazy pipeline to aggregate posted transactions by `(business_date, currency)` with streaming collect.
- **Expected Solution / Analysis:** `pl.scan_parquet(path).filter(pl.col('status') == 'POSTED').group_by(['business_date', 'currency']).agg(pl.col('amount_minor').sum()).collect(engine='streaming')`.
- **Key Takeaway:** Pushes filter/projection down to Parquet row groups.

### Q335: [Debugging] Why does `assert user.role == 'checker'` fail as a security check in production?
- **Expected Solution / Analysis:** Running Python with `-O` strips all `assert` statements completely, silently disabling the authorization check!
- **Key Takeaway:** Always raise explicit `PermissionError` or FastAPI `HTTPException(403)`.

### Q336: [Coding] Write an idempotent double-entry journal validator that rejects unbalanced or empty journals.
- **Expected Solution / Analysis:** Verify `len(legs) >= 2`, all amounts `> 0`, group by currency, and assert `sum(debit) == sum(credit)` per currency using `Decimal`.
- **Key Takeaway:** Core banking ledger invariant.

### Q337: [Output Prediction] What does `round(2.5), round(3.5), round(2.675, 2)` return in Python 3?
- **Expected Solution / Analysis:** `(2, 4, 2.67)` — `round()` uses half-to-even, and binary float `2.675` is stored slightly below `2.675`.
- **Key Takeaway:** Use `Decimal('2.675').quantize(Decimal('0.01'), ROUND_HALF_EVEN)` -> `Decimal('2.68')`.

### Q338: [Code Review] Review: `logger.info(f'Processed card {card.pan} for {customer.email}')`.
- **Expected Solution / Analysis:** Two issues: (1) PCI-DSS / GDPR violation logging raw PAN and email; (2) eager f-string formatting.
- **Key Takeaway:** Fix: log opaque `card_token` and `customer_id` via `structlog` with PII redaction processor.

### Q339: [Coding] Implement a bounded concurrency `asyncio` batch fetcher using `TaskGroup` and `Semaphore(10)`.
- **Expected Solution / Analysis:** Wrap each coroutine in `async with sem: return await client.get(url)` and spawn all inside `async with asyncio.TaskGroup() as tg:`.
- **Key Takeaway:** Enforces structured cancellation and backpressure.

### Q340: [Debugging] Why does `for k in d: if d[k] == 0: del d[k]` crash at runtime?
- **Expected Solution / Analysis:** `RuntimeError: dictionary changed size during iteration`.
- **Key Takeaway:** Fix: build a new dict `{k: v for k, v in d.items() if v != 0}` or iterate over `list(d.keys())`.

### Q341: [Coding] Write a Pydantic v2 model for `TransferRequest` that forbids extra fields, rejects `float` amounts, and enforces `source != target`.
- **Expected Solution / Analysis:** Use `model_config = ConfigDict(frozen=True, extra='forbid')`, `amount: Decimal = Field(gt=0)`, `@field_validator('amount', mode='before')` rejecting `isinstance(v, float)`, and `@model_validator(mode='after')` checking `source != target`.
- **Key Takeaway:** Blocks mass assignment and float drift at the API edge.

### Q342: [Code Review] Review: `with db.begin(): ledger.debit(a); httpx.post('https://fx.bank/lock'); ledger.credit(b)`.
- **Expected Solution / Analysis:** Severe anti-pattern: holding a PostgreSQL transaction and row locks open across an external network call exhausts DB connection pools.
- **Key Takeaway:** Fix: use Saga or Transactional Outbox pattern.

### Q343: [Coding] Implement a SQL AST allowlist check for a Read-Only DuckDB sandbox.
- **Expected Solution / Analysis:** Reject semicolons/multi-statements, strip comments, verify query starts with `SELECT` or `WITH`, and reject forbidden keywords (`COPY`, `ATTACH`, `PRAGMA`, `INSERT`, `UPDATE`, `DELETE`, `DROP`, `INSTALL`, `LOAD`).
- **Key Takeaway:** Pair with `SET enable_external_access = false`, `memory_limit`, and `LIMIT 1000`.

### Q344: [Output Prediction] What happens when `zip([1, 2, 3], ['a', 'b'])` vs `zip([1, 2, 3], ['a', 'b'], strict=True)` executes?
- **Expected Solution / Analysis:** Plain `zip` silently drops `3`; `strict=True` raises `ValueError: zip() argument 2 is shorter than argument 1`.
- **Key Takeaway:** Use `strict=True` whenever arrays must align 1-to-1.

### Q345: [Debugging] Why does `df.apply(lambda row: calc_fee(row['amt']), axis=1)` in Pandas take 45s on 1M rows?
- **Expected Solution / Analysis:** Row-wise `.apply(..., axis=1)` invokes Python bytecode 1M times with per-row Series construction overhead.
- **Key Takeaway:** Fix: vectorize with NumPy/Polars native expressions (`pl.when(...).then(...).otherwise(...)`), running in `< 50ms`.

### Q346: [Coding] Implement a Maker-Checker approval check that enforces `approver_id != creator_id` and rejects expired requests.
- **Expected Solution / Analysis:** Verify `req.status == ApprovalStatus.PENDING`, `now_utc <= req.expires_at_utc`, `approver_id != req.creator_id`, and transition atomically with `SELECT ... FOR UPDATE`.
- **Key Takeaway:** Back with DB `CHECK (approver_id <> creator_id)` constraint.

### Q347: [Code Review] Review: `try: process_payment(tx) except Exception: pass`.
- **Expected Solution / Analysis:** Silent exception swallowing hides payment failures, corrupts reconciliation, and destroys debuggability.
- **Key Takeaway:** Fix: catch specific errors, log with `correlation_id`, route to DLQ or propagate RFC 7807 error.

### Q348: [Coding] Write a deterministic PII redactor masking 16-digit PANs (preserving last 4) and emails in text.
- **Expected Solution / Analysis:** Compile regexes for PAN (`\b(?:\d[ -]*?){13,19}\b` with Luhn check -> `****-****-****-1234`) and email (`[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}` -> `[REDACTED_EMAIL]`).
- **Key Takeaway:** Run pre-logging and pre-LLM inference.

### Q349: [Output Prediction] What does `a = [[]]*3; a[0].append(1); print(a)` output?
- **Expected Solution / Analysis:** `[[1], [1], [1]]` because `* 3` duplicates references to the exact same inner list object.
- **Key Takeaway:** Fix: `[[] for _ in range(3)]`.

### Q350: [Debugging] Why did a FastAPI endpoint returning SQLAlchemy ORM objects suddenly trigger 200 SQL queries during JSON serialization?
- **Expected Solution / Analysis:** Pydantic accessed lazy-loaded ORM relationships while serializing the response (classic N+1).
- **Key Takeaway:** Fix: use `selectinload`/`joinedload`, set `lazy='raise'`, and map to frozen DTOs before returning.

### Q351: [Coding] Implement cursor (keyset) pagination SQL for `(created_at DESC, id DESC)`.
- **Expected Solution / Analysis:** `WHERE (created_at, id) < (:cursor_ts, :cursor_id) ORDER BY created_at DESC, id DESC LIMIT :limit + 1` (extra row detects `has_next`).
- **Key Takeaway:** O(log n) index seek with zero drift under concurrent inserts.

### Q352: [Code Review] Review: `datetime.utcnow().strftime('%Y-%m-%d')` used as `business_date`.
- **Expected Solution / Analysis:** Two bugs: deprecated naive `utcnow()`, and silently deriving accounting `business_date` from UTC processing time (breaks backdated/cross-timezone EOD).
- **Key Takeaway:** Accept explicit `business_date: date` and record `processed_at = datetime.now(UTC)`.

### Q353: [Coding] Implement a single-flight cache helper using `asyncio.Lock` per key to prevent cache stampedes.
- **Expected Solution / Analysis:** Maintain a dict of `asyncio.Lock` keyed by cache key; double-check cache after acquiring lock so only the first coroutine fetches upstream while waiters read the freshly populated value.
- **Key Takeaway:** Use Redis `SET NX PX` when coordinating across multiple pods.

### Q354: [Debugging] Why does `df.collect()` in PySpark crash the driver with `OutOfMemoryError` when executors have 100 GB free?
- **Expected Solution / Analysis:** `.collect()` pulls every partition from all executors into the single Driver JVM heap.
- **Key Takeaway:** Fix: write to Delta/Parquet or aggregate first; use `.take(20)` for debugging.

### Q355: [Output Prediction] What does `(-5 // 2, int(-5 / 2))` return?
- **Expected Solution / Analysis:** `(-3, -2)`. Floor division `//` rounds toward negative infinity, while `int()` truncates toward zero.
- **Key Takeaway:** Be explicit about rounding mode for negative debit/credit adjustments.

### Q356: [Coding] Write a decorator `@retry_transient(max_attempts=3)` with exponential backoff and full jitter.
- **Expected Solution / Analysis:** Catch only specified transient exceptions, sleep `random.uniform(0, base * 2**attempt)` (or `asyncio.sleep` for async), and re-raise on final attempt.
- **Key Takeaway:** Never retry non-idempotent mutations without an idempotency key.

### Q357: [Code Review] Review: `client = httpx.AsyncClient()` created inside every FastAPI route call.
- **Expected Solution / Analysis:** Leaks sockets/file descriptors if unclosed and defeats TCP/TLS connection pooling.
- **Key Takeaway:** Fix: create one shared `AsyncClient` in FastAPI `lifespan` and close via `await client.aclose()`.

### Q358: [Coding] Implement a Polars GL-to-Subledger reconciliation diff classifying `MATCHED`, `MISSING_IN_GL`, `MISSING_IN_SUB`, and `AMOUNT_MISMATCH`.
- **Expected Solution / Analysis:** Full-outer-join on `['journal_ref', 'currency']`, compute `delta = sub_minor.fill_null(0) - gl_minor.fill_null(0)`, and classify with `pl.when(...).then(...).otherwise(...)`.
- **Key Takeaway:** Vectorized and runs over millions of rows in sub-second time.

### Q359: [Debugging] Why did `git filter-repo` alone fail to resolve a leaked AWS/Azure key committed yesterday?
- **Expected Solution / Analysis:** Git history rewrite does NOT invalidate an already-exposed credential (bots scrape public pushes in seconds).
- **Key Takeaway:** Always revoke and rotate the credential FIRST, then audit access logs.

### Q360: [Coding] Implement a `Protocol` for `LedgerRepository` and an in-memory fake for fast `pytest` unit tests.
- **Expected Solution / Analysis:** Define `class LedgerRepository(Protocol): def post_journal(self, j: Journal) -> Receipt: ...` and a simple dict-backed `FakeLedgerRepository` with zero SQLAlchemy dependency.
- **Key Takeaway:** Keeps domain tests running in milliseconds.

### Q361: [Output Prediction] What does `all([])` and `any([])` return?
- **Expected Solution / Analysis:** `all([])` is `True` (vacuous truth); `any([])` is `False`.
- **Key Takeaway:** Guard `if checks and all(checks):` so an empty DQ rule list never falsely passes!

### Q362: [Code Review] Review: `pickle.loads(redis_client.get(key))` for session/cache data.
- **Expected Solution / Analysis:** Critical Remote Code Execution (RCE) vulnerability if Redis is compromised or untrusted bytes are deserialized.
- **Key Takeaway:** Fix: serialize strictly with JSON / Pydantic / MessagePack — never `pickle`.

### Q363: [Coding] Implement an atomic file write in Python so a crashed process never leaves a half-written JSON/CSV artifact.
- **Expected Solution / Analysis:** Write to `tmp = target.with_suffix('.tmp')`, `flush()` + `os.fsync()`, then `os.replace(tmp, target)` (atomic POSIX rename).
- **Key Takeaway:** Prevents downstream readers from ingesting truncated files.

### Q364: [Debugging] Why did `SELECT * FROM events WHERE processed = false` get slower every week despite an index on `processed`?
- **Expected Solution / Analysis:** A low-cardinality boolean B-Tree index becomes bloated when 99.9% of rows are `true`. Replace with a **partial index** `CREATE INDEX idx_unprocessed ON events (id) WHERE processed = false`.
- **Key Takeaway:** Partial index stays tiny and fast indefinitely.

### Q365: [Coding] Write a Hypothesis property-based test proving conservation of money across arbitrary sequences of valid transfers.
- **Expected Solution / Analysis:** Generate random account balances and valid transfer sequences with `@given(...)`, execute all transfers, and assert `sum(final_balances) == sum(initial_balances)` and no account goes negative.
- **Key Takeaway:** Catches edge cases unit examples miss.

### Q366: [Code Review] Review: `app.add_middleware(CORSMiddleware, allow_origins=['*'], allow_credentials=True)`.
- **Expected Solution / Analysis:** Security misconfiguration allowing any malicious origin to make credentialed cross-origin requests.
- **Key Takeaway:** Fix: specify explicit trusted origins list.

### Q367: [Coding] Implement a sliding-window rate limiter check in Redis using a Lua script or sorted set (`ZREMRANGEBYSCORE` + `ZCARD` + `ZADD`).
- **Expected Solution / Analysis:** Atomically prune timestamps older than `now - window`, check count `< limit`, add current timestamp with `EXPIRE`, and return remaining quota.
- **Key Takeaway:** Lua script guarantees atomicity across concurrent API pods.

### Q368: [Debugging] Why did adding `NOT NULL DEFAULT 0` in Postgres 10 block writes, whereas Postgres 11+ is instant?
- **Expected Solution / Analysis:** Postgres 11+ stores fast constant defaults in catalog metadata without rewriting the table; volatile defaults (e.g., `random()`) still trigger a full table rewrite!
- **Key Takeaway:** Always verify with `lock_timeout` in staging.

### Q369: [Output Prediction] What happens when two `TaskGroup` tasks fail concurrently in Python 3.11+?
- **Expected Solution / Analysis:** `TaskGroup` raises an `ExceptionGroup` containing both exceptions; handle selectively using `except* ValueError as eg:`.
- **Key Takeaway:** Avoids losing the second exception as `gather()` does.

### Q370: [Coding] Implement a safe `dict` deep-redactor that recursively masks any key matching `password`, `token`, `secret`, `pan`, or `iban`.
- **Expected Solution / Analysis:** Recursively traverse dicts/lists; if `key.lower()` matches sensitive patterns, replace value with `'[REDACTED]'` without mutating the caller's original dict.
- **Key Takeaway:** Used in `structlog` and API audit middleware.

### Q371: [Code Review] Review: `os.system(f'trivy image {image_tag}')` in a Python DevSecOps wrapper.
- **Expected Solution / Analysis:** Command injection vulnerability if `image_tag` contains shell metacharacters (`; rm -rf /`).
- **Key Takeaway:** Fix: `subprocess.run(['trivy', 'image', image_tag], check=True, shell=False)`.

### Q372: [Coding] Implement a Kafka consumer deduplication guard using a PostgreSQL `processed_events(event_id PRIMARY KEY)` table.
- **Expected Solution / Analysis:** Inside the same DB transaction as the business write, `INSERT INTO processed_events (event_id) VALUES (:eid) ON CONFLICT DO NOTHING RETURNING event_id`; if no row returned, skip duplicate.
- **Key Takeaway:** Provides exact idempotent processing over at-least-once Kafka.

### Q373: [Debugging] Why did a Streamlit dashboard's memory grow by 100 MB per user session until OOM?
- **Expected Solution / Analysis:** Large Polars/Pandas DataFrames were stored per user in `st.session_state` and never pruned, plus uncached API calls duplicated buffers.
- **Key Takeaway:** Fix: keep only filter IDs in `session_state`, paginate server-side, and use `@st.cache_data(ttl=30, max_entries=50)`.

### Q374: [Coding] Write a Python function checking that a list of SCD2 `(valid_from, valid_to)` date intervals for an account has zero overlaps and zero gaps.
- **Expected Solution / Analysis:** Sort intervals by `valid_from` and assert `prev.valid_to == curr.valid_from` (or `prev.valid_to + timedelta(days=1) == curr.valid_from` for inclusive dates) for every adjacent pair.
- **Key Takeaway:** Core BCBS 239 temporal data-quality invariant.

### Q375: [Code Review] Review: `spark.sql('VACUUM prod.gold.ledger RETAIN 0 HOURS')` in a nightly cleanup notebook.
- **Expected Solution / Analysis:** Dangerous production hazard: deletes active files needed by concurrent readers and wipes out Delta Time Travel disaster recovery.
- **Key Takeaway:** Fix: enforce minimum `RETAIN 168 HOURS` (7 days) and block `retentionDurationCheck.enabled = false` in prod.
