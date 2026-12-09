# Mid-Level Python Full-Stack Engineer Interview Bank (`Q061` – `Q120`)

> 60 mid-level questions covering OOP, protocols, generics, `pytest`, FastAPI, Pydantic v2, SQLAlchemy 2, Streamlit/Dash, and HTTPX.

---

### Q061: How does `typing.Protocol` differ from `abc.ABC` in Python?
- **Answer:** `Protocol` enables structural subtyping (static duck typing) without requiring subclasses to inherit from a base class; `ABC` enforces nominal inheritance and runtime `@abstractmethod` checks.
- **Production / Banking Note:** Use `Protocol` for repository/client interfaces in Clean Architecture.

### Q062: What is the benefit of `@dataclass(frozen=True, slots=True)`?
- **Answer:** `frozen=True` enforces immutability and generates `__hash__`; `slots=True` eliminates per-instance `__dict__`, cutting memory ~40% and speeding up attribute access.
- **Production / Banking Note:** Ideal for high-volume domain events and ledger postings.

### Q063: Explain `TypeVar`, `Generic[T]`, and PEP 695 generic syntax (`class Repo[T]:`).
- **Answer:** Generics parameterize containers and repositories by type so `mypy` verifies return types statically (e.g., `Page[Transaction]`). Python 3.12+ adds concise `[T]` syntax.
- **Production / Banking Note:** Avoid raw `Any` wherever a `TypeVar` or `Protocol` preserves type safety.

### Q064: How does `typing.NewType` prevent financial domain mixups?
- **Answer:** `AccountId = NewType('AccountId', str)` and `CustomerId = NewType('CustomerId', str)` have zero runtime cost while making `mypy` reject passing a `CustomerId` where an `AccountId` is expected.
- **Production / Banking Note:** Prevents catastrophic cross-entity ID bugs in ledger transfers.

### Q065: Explain `pytest` fixtures, scopes (`function`, `module`, `session`), and `yield` teardown.
- **Answer:** Fixtures inject reusable test dependencies; code before `yield` sets up state (e.g., test DB transaction) and code after `yield` cleans it up deterministically.
- **Production / Banking Note:** Use `function`-scoped DB transaction rollbacks for fast, isolated integration tests.

### Q066: When should you use `pytest.mark.parametrize` vs `hypothesis` property-based testing?
- **Answer:** `parametrize` tests known boundary examples; `hypothesis` generates hundreds of randomized edge cases (huge decimals, negative amounts, unicode, leap days) to prove invariants like `SUM(debits) == SUM(credits)`.
- **Production / Banking Note:** Property-based testing catches financial rounding edge cases humans miss.

### Q067: What is the danger of over-mocking in unit tests?
- **Answer:** Mocking SQL queries or HTTP contracts hides real schema mismatches and SQL syntax errors. Test pure domain logic without mocks, and use real SQLite/Testcontainers Postgres for repository integration tests.
- **Production / Banking Note:** Verify behavior and invariants, not private method call counts.

### Q068: How does FastAPI resolve dependencies with `Depends()` and `Annotated`?
- **Answer:** FastAPI builds a dependency graph per request, caches sub-dependency results within that request by default, and executes `yield` dependencies as cleanup wrappers (e.g., DB session close).
- **Production / Banking Note:** Use `Annotated[Session, Depends(get_db)]` for reusable, clean route signatures.

### Q069: Explain FastAPI `lifespan` context managers vs deprecated `@app.on_event` hooks.
- **Answer:** `lifespan` is an async context manager that initializes shared resources (DB engine, `httpx.AsyncClient`, OTel tracer) before `yield` and closes them cleanly on shutdown.
- **Production / Banking Note:** Prevents leaked sockets and ensures graceful `SIGTERM` drain.

### Q070: How does Pydantic v2 (`pydantic-core` in Rust) improve over v1, and what does `extra='forbid'` do?
- **Answer:** Pydantic v2 runs validation in Rust (5x–20x faster) with strict type modes; `ConfigDict(extra='forbid')` rejects unexpected JSON fields with HTTP 422, stopping mass-assignment bugs.
- **Production / Banking Note:** Use `field_validator` and `model_validator` for cross-field invariants (e.g., `source != target`).

### Q071: How do you implement RFC 7807 Problem Details error handling in FastAPI?
- **Answer:** Register `@app.exception_handler(DomainError)` returning `application/problem+json` with `type`, `title`, `status`, `detail`, and `correlation_id`, never exposing raw stack traces.
- **Production / Banking Note:** Gives clients consistent, machine-readable error envelopes.

### Q072: Explain `def` vs `async def` route handlers in FastAPI.
- **Answer:** `async def` runs directly on the main asyncio event loop; plain `def` is automatically dispatched by Starlette to AnyIO's threadpool. Never call blocking I/O inside `async def`!
- **Production / Banking Note:** If using sync SQLAlchemy or `requests`, declare the route `def` or switch to async drivers.

### Q073: Why must you share a single `httpx.AsyncClient` instead of creating one per request?
- **Answer:** Creating a client per request skips TCP/TLS connection pooling, adds handshake latency, and can exhaust ephemeral OS ports under load.
- **Production / Banking Note:** Always configure explicit `Timeout(connect=..., read=..., pool=...)`.

### Q074: How do you implement retry with exponential backoff and jitter in HTTPX?
- **Answer:** Retry only on idempotent methods (or requests with an `Idempotency-Key`) for transient `502`/`503`/`504`/`ConnectTimeout` errors using `tenacity` with `wait_exponential_jitter`.
- **Production / Banking Note:** Never blindly retry non-idempotent `POST /payments` without an idempotency key!

### Q075: Explain SQLAlchemy 2.0's Unit of Work pattern and `Session` lifecycle.
- **Answer:** The `Session` tracks loaded objects in an identity map, batches SQL `INSERT`/`UPDATE`/`DELETE` on `flush()`, and commits atomically on `commit()`. Always scope one `Session` per HTTP request or job unit.
- **Production / Banking Note:** Never share a `Session` across threads or asyncio tasks.

### Q076: What is the N+1 query problem in SQLAlchemy and how do you fix it?
- **Answer:** Loading 100 accounts then accessing `account.entries` lazily fires 101 SQL queries. Fix with eager loading (`selectinload` for one-to-many, `joinedload` for many-to-one) and set `lazy='raise'` in strict models.
- **Production / Banking Note:** Assert maximum query counts in integration tests.

### Q077: How do `Session.flush()` and `Session.commit()` differ?
- **Answer:** `flush()` sends pending SQL to the DB inside the current transaction (assigning PKs/defaults while still rollback-able); `commit()` durably finalizes the transaction and releases locks.
- **Production / Banking Note:** Call `flush()` to get a generated `journal_id` before inserting child legs in the same transaction.

### Q078: How do you run safe schema migrations with Alembic?
- **Answer:** Generate revision scripts (`alembic revision --autogenerate`), manually review every DDL statement, set `lock_timeout`, use Expand-and-Contract steps, and test both `upgrade` and `downgrade`.
- **Production / Banking Note:** Never rely blindly on autogenerate without inspecting index and constraint diffs.

### Q079: Why is cursor (keyset) pagination superior to `OFFSET/LIMIT` for banking ledgers?
- **Answer:** `OFFSET 50000` scans and discards 50k rows (`O(n)`) and drifts when new rows arrive; keyset pagination (`WHERE (created_at, id) < (:ts, :id) ORDER BY ... LIMIT 50`) uses an index in `O(log n)`.
- **Production / Banking Note:** Encode the cursor as an opaque base64 token in API responses.

### Q080: How do you prevent SQL injection when supporting dynamic `ORDER BY` or filter columns?
- **Answer:** Never interpolate user strings into SQL. Map user sort keys through a strict `dict`/`Enum` allowlist to SQLAlchemy column objects.
- **Production / Banking Note:** Parameterization protects values, not column/table identifiers — allowlists protect identifiers.

### Q081: How does OAuth2 / OIDC JWT validation work in a FastAPI resource server?
- **Answer:** Verify JWT cryptographic signature against cached IdP JWKS keys, validate `exp`, `nbf`, `iss`, and `aud` claims, extract roles/scopes, and enforce deny-by-default RBAC via FastAPI dependencies.
- **Production / Banking Note:** Never trust `jwt.decode(..., verify_signature=False)` or `alg: none`.

### Q082: Explain `Idempotency-Key` implementation in a payment API.
- **Answer:** Require an `Idempotency-Key` header, store `(key, request_hash, status, response_json)` with a DB unique constraint, return the stored response on exact retry, and return `409 Conflict` if the same key is reused with a different payload.
- **Production / Banking Note:** Prevents double charges when mobile/partner clients retry after network timeouts.

### Q083: How does Streamlit's execution model work and how do you prevent redundant API calls?
- **Answer:** Streamlit reruns the Python script top-to-bottom on every widget interaction. Use `@st.cache_data(ttl=30)` for API reads, `@st.cache_resource` for shared clients, `st.form` to batch inputs, and `st.session_state` for UI state.
- **Production / Banking Note:** Never give Streamlit direct OLTP DB credentials; route through FastAPI.

### Q084: When should you choose Plotly Dash over Streamlit?
- **Answer:** Choose Dash when you need fine-grained reactive callback DAGs, cross-filtered multi-chart risk dashboards, or partial component updates without full-script reruns.
- **Production / Banking Note:** Choose React/TypeScript when building public customer-facing banking portals.

### Q085: How do Reflex and NiceGUI differ from Streamlit?
- **Answer:** Reflex compiles Python UI/state definitions into a Next.js/React frontend over WebSockets; NiceGUI pairs FastAPI with Vue/Quasar components for event-driven async UIs without full-page reruns.
- **Production / Banking Note:** Evaluate ecosystem maturity and Node.js build overhead before adopting in regulated banks.

### Q086: What is HTMX + Jinja2 + FastAPI and why is it appealing for Python teams?
- **Answer:** HTMX lets server-rendered HTML fragments swap dynamically via HTTP attributes (`hx-get`, `hx-post`) with zero JS bundler complexity, keeping validation and RBAC 100% server-side.
- **Production / Banking Note:** Always enable Jinja2 autoescaping and CSRF tokens for browser-cookie auth.

### Q087: How do you implement CORS safely in FastAPI?
- **Answer:** Explicitly allowlist trusted origins (`allow_origins=['https://ops.bank.example']`). Never combine `allow_origins=['*']` with `allow_credentials=True`.
- **Production / Banking Note:** Overly broad CORS with credentials exposes authenticated endpoints to cross-origin abuse.

### Q088: Explain ASGI middleware and how `X-Correlation-ID` propagation works.
- **Answer:** ASGI middleware wraps every request/response, reading or generating `X-Correlation-ID`, binding it to a `contextvars.ContextVar` (for `structlog` and outgoing HTTPX calls), and echoing it in response headers.
- **Production / Banking Note:** ContextVars stay isolated per asyncio coroutine, unlike thread-locals.

### Q089: What is `contextvars.ContextVar` and why does it replace `threading.local()` in async Python?
- **Answer:** `threading.local()` leaks state across coroutines running on the same event-loop thread; `ContextVar` isolates request-scoped context (`correlation_id`, `actor_id`) per async task.
- **Production / Banking Note:** Essential for accurate structured logging in FastAPI.

### Q090: How do you structure a clean multi-package Python project with `src/` layout?
- **Answer:** Place installable code under `src/<pkg>/` so `pytest` tests the installed package rather than accidentally importing unbuilt local folders, configured cleanly in `pyproject.toml`.
- **Production / Banking Note:** Prevents false-green tests that break after packaging.

### Q091: What is the difference between `@staticmethod`, `@classmethod`, and instance methods?
- **Answer:** Instance methods bind `self`; `@classmethod` binds `cls` (ideal for alternative constructors like `Money.from_minor_units(...)`); `@staticmethod` receives neither (prefer module-level functions unless tightly scoped).
- **Production / Banking Note:** Classmethods preserve subclass types during inheritance.

### Q092: How do Python properties (`@property`) and descriptors support encapsulation?
- **Answer:** `@property` exposes computed attributes or validated setters without breaking caller syntax; descriptors (`__get__`, `__set__`) power properties, methods, and ORM column mappings.
- **Production / Banking Note:** Avoid expensive I/O inside `@property` getters — callers expect fast attribute access.

### Q093: Explain `__repr__` vs `__str__` in Python classes.
- **Answer:** `__repr__` is an unambiguous developer/debug representation; `__str__` is human-readable display text. Always redact secrets/PII in custom `__repr__` (or set `repr=False` on sensitive dataclass fields).
- **Production / Banking Note:** `field(repr=False)` prevents accidental secret leakage in tracebacks!

### Q094: How does `functools.lru_cache` work and what memory leak trap must you avoid?
- **Answer:** `lru_cache` memoizes calls by hashable args. Applying it directly to an instance method caches `self` forever, preventing garbage collection of instances! Cache pure functions or use bounded TTL caches.
- **Production / Banking Note:** Always specify `maxsize` (never `maxsize=None` on unbounded keys).

### Q095: What is `contextlib.ExitStack` and when is it useful?
- **Answer:** `ExitStack` programmatically enters a dynamic number of context managers (e.g., opening N partitioned files or acquiring multiple locks) and guarantees LIFO cleanup even on partial failure.
- **Production / Banking Note:** Cleaner and safer than deeply nested `with` blocks.

### Q096: Explain `enum.StrEnum` (Python 3.11+) and why it fits FastAPI/Pydantic APIs.
- **Answer:** `StrEnum` members are both enums and `str` instances, serializing cleanly to JSON strings while providing static exhaustiveness checking in `mypy` and `match/case`.
- **Production / Banking Note:** Ideal for `TransactionStatus`, `CurrencyCode`, and `ApprovalState`.

### Q097: How do you implement structured JSON logging with PII redaction in Python?
- **Answer:** Configure `structlog` processors to attach ISO UTC timestamp, log level, `correlation_id`, and a custom redaction processor that masks PANs, IBANs, emails, and `authorization` headers before JSON rendering.
- **Production / Banking Note:** Verify redaction with automated unit tests asserting zero raw PANs in captured log output.

### Q098: What is the difference between `401 Unauthorized` and `403 Forbidden`?
- **Answer:** `401` means missing, invalid, or expired authentication credentials (who are you?); `403` means authenticated identity lacks permission for the resource/action (you are not allowed).
- **Production / Banking Note:** Never reveal whether a restricted resource ID exists if unauthorized (`403` or `404` per policy).

### Q099: How do you handle file uploads securely in FastAPI?
- **Answer:** Stream `UploadFile` in chunks to enforce max byte size, validate magic bytes/content type (not just extension), store outside web root with generated UUID filenames, and scan for malware.
- **Production / Banking Note:** Never read an unbounded upload with `await file.read()` into RAM.

### Q100: Explain `BackgroundTasks` in FastAPI vs a durable worker queue (Celery / Dramatiq / Kafka).
- **Answer:** FastAPI `BackgroundTasks` runs in-process after response; if the pod crashes or restarts, the task is lost. Use a durable broker/outbox queue for any task that must survive restarts (audit, payments, emails).
- **Production / Banking Note:** Use `BackgroundTasks` only for truly best-effort fire-and-forget work.

### Q101: How do you test FastAPI endpoints without spinning up a live network port?
- **Answer:** Use `fastapi.testclient.TestClient` (sync) or `httpx.AsyncClient(transport=ASGITransport(app=app))` (async) with `app.dependency_overrides` for test DB sessions and mock auth principals.
- **Production / Banking Note:** Clear `app.dependency_overrides` in fixture teardown to prevent test pollution.

### Q102: What is `ruff` and why has it replaced `flake8`, `isort`, `pyupgrade`, and `black` in modern repos?
- **Answer:** `ruff` is a Rust-based linter and formatter implementing hundreds of rules (`E`, `F`, `W`, `B`, `UP`, `S`, `ASYNC`) in milliseconds with a single `pyproject.toml` config.
- **Production / Banking Note:** Fast local feedback makes strict CI linting frictionless.

### Q103: How does `mypy --strict` help catch real production bugs in Python?
- **Answer:** It rejects implicit `Any`, unchecked `Optional` (`None`) dereferences, incompatible return types, and untyped function definitions before code ever executes.
- **Production / Banking Note:** Especially valuable in large banking codebases refactored by multiple teams.

### Q104: Explain SQLAlchemy `select(...).with_for_update(skip_locked=True)` for worker queues.
- **Answer:** `FOR UPDATE SKIP LOCKED` lets multiple concurrent workers claim distinct pending outbox/job rows without blocking each other or double-processing the same row.
- **Production / Banking Note:** Foundation of safe PostgreSQL-backed transactional outbox relays.

### Q105: How do you handle database connection health checks in SQLAlchemy?
- **Answer:** Enable `pool_pre_ping=True` (validates stale connections before checkout) and set `pool_recycle=1800` so load balancers or firewalls don't silently drop idle TCP sockets.
- **Production / Banking Note:** Prevents intermittent `SSL SYSCALL error: EOF detected` failures.

### Q106: What is the difference between optimistic locking and pessimistic locking?
- **Answer:** Pessimistic locking (`SELECT ... FOR UPDATE`) locks rows up front to prevent conflicts; optimistic locking checks a `version` column on `UPDATE ... WHERE version = :v` and retries on 0 rows affected.
- **Production / Banking Note:** Use pessimistic locking on high-contention account balances; optimistic locking on low-contention UI edits.

### Q107: How do you implement health probes (`/health/live` vs `/health/ready`) in FastAPI?
- **Answer:** `/health/live` returns `200` if the Python process event loop is responsive (no external DB calls); `/health/ready` checks critical dependencies (DB `SELECT 1`, Redis ping) with short timeouts.
- **Production / Banking Note:** Prevents K8s from crash-looping healthy pods during a brief DB failover.

### Q108: Why is `Decimal` stored as `NUMERIC(18, 4)` or `BIGINT` minor units in PostgreSQL?
- **Answer:** `NUMERIC` preserves exact base-10 precision in SQL aggregations (`SUM`, `AVG`) without float drift; `BIGINT` minor units offer compact storage and ultra-fast integer arithmetic when currency scale is explicit.
- **Production / Banking Note:** Never store money in `REAL` or `DOUBLE PRECISION`.

### Q109: How do you expose Prometheus metrics or OpenTelemetry spans from FastAPI?
- **Answer:** Instrument FastAPI, HTTPX, and SQLAlchemy with OpenTelemetry auto/manual instrumentation exporting OTLP traces/metrics to an OTel Collector, keeping metric labels low-cardinality (route template, status class).
- **Production / Banking Note:** Never put `account_id` or `user_id` into Prometheus metric labels (cardinality explosion).

### Q110: What is contract testing for APIs and how do you automate it in CI?
- **Answer:** Export FastAPI's OpenAPI JSON schema, diff it against the committed baseline (`oasdiff`) to flag breaking changes, and verify consumer Pydantic models against producer fixtures.
- **Production / Banking Note:** Prevents backend refactors from silently breaking Streamlit or external partners.

### Q111: How do you implement Maker-Checker authorization cleanly in FastAPI?
- **Answer:** Require distinct roles (`maker`, `checker`), persist `created_by` on submission, and enforce `current_user.id != request.created_by` in both the FastAPI service and a PostgreSQL `CHECK` constraint.
- **Production / Banking Note:** Never rely solely on frontend button visibility.

### Q112: What is the difference between `asyncio.gather()` and `asyncio.TaskGroup()` (Python 3.11+)?
- **Answer:** `TaskGroup` enforces structured concurrency: if one task raises an exception, remaining sibling tasks are automatically cancelled and exceptions are bundled in an `ExceptionGroup` (`except*`).
- **Production / Banking Note:** Prevents orphaned background tasks leaking connections.

### Q113: How do you handle graceful shutdown in Uvicorn/Gunicorn containers?
- **Answer:** Handle `SIGTERM` via FastAPI `lifespan` teardown, stop accepting new connections, drain in-flight requests within Kubernetes `terminationGracePeriodSeconds`, and close DB/HTTP pools cleanly.
- **Production / Banking Note:** Eliminates dropped requests during rolling deployments.

### Q114: Explain `functools.singledispatch` and when it beats long `if isinstance(...)` chains.
- **Answer:** `singledispatch` registers type-specific handlers cleanly (e.g., serializing `Decimal`, `date`, `UUID`, or domain events), making code open for extension without modifying a central switch.
- **Production / Banking Note:** Very clean for event-serialization and domain-command routers.

### Q115: How do you safely handle timezones when displaying UTC timestamps to regional banking analysts?
- **Answer:** Store and compute everything in UTC (`datetime.now(UTC)`), transmit ISO-8601 UTC over APIs, and convert to the analyst's local `zoneinfo.ZoneInfo('Europe/London')` strictly at the UI presentation layer.
- **Production / Banking Note:** Avoids DST transition ambiguity in backend calculations.

### Q116: What is the difference between `dataclasses.asdict()` and Pydantic `model_dump(mode='json')`?
- **Answer:** `asdict()` deep-copies to plain Python types (leaving `Decimal`/`datetime` raw); Pydantic `model_dump(mode='json')` converts `Decimal`, `UUID`, and `datetime` directly into JSON-safe primitives.
- **Production / Banking Note:** Pydantic `model_dump_json()` serializes directly in Rust for maximum speed.

### Q117: How do you prevent race conditions in FastAPI when checking-then-inserting a unique record?
- **Answer:** Never rely solely on `SELECT` followed by `INSERT` (TOCTOU race). Enforce a database `UNIQUE` constraint and catch `IntegrityError` cleanly to return `409 Conflict` or replay idempotently.
- **Production / Banking Note:** Database constraints are the final arbiter of uniqueness under concurrency.

### Q118: What is `pyproject.toml` optional dependencies (`[project.optional-dependencies]`) used for?
- **Answer:** Separates runtime production dependencies from `dev` (`pytest`, `ruff`, `mypy`), `ui` (`streamlit`, `plotly`), or `spark` extras so production containers stay minimal and secure.
- **Production / Banking Note:** Smaller images mean fewer CVEs and faster K8s cold starts.

### Q119: How do you verify a Python dependency tree for known security vulnerabilities?
- **Answer:** Run `uv run pip-audit` (checks PyPA Advisory DB / OSV) and generate a CycloneDX SBOM in CI, failing builds on exploitable `HIGH`/`CRITICAL` CVEs.
- **Production / Banking Note:** Pin transitive versions in `uv.lock` so scans match exact deployed artifacts.

### Q120: Why should `SELECT *` be avoided in production SQLAlchemy/SQL queries?
- **Answer:** `SELECT *` breaks when columns are reordered/added, wastes network/memory fetching large unneeded text/blob columns, and prevents index-only scans.
- **Production / Banking Note:** Always project explicit columns in repositories and Polars/DuckDB scans.
