# Python Runtime, Asyncio, FastAPI & Frontend Runbooks (`RB-01` – `RB-10`)

> Incident triage and recovery procedures for CPython memory/CPU anomalies, asyncio event-loop stalls, FastAPI latency, HTTPX failures, and Streamlit control-centre saturation.

---

## RB-01: Python Memory Leak and Container OOM (Exit 137)

- **Severity:** SEV-1 / SEV-2 | **Domain:** Python Runtime
- **Symptoms:** Pod restarts with `OOMKilled` (`Exit 137`); container RSS climbs monotonically over hours without returning to baseline after GC.
- **Detection Signals:** `container_memory_working_set_bytes > 85%` limit; Kubernetes `OOMKilled` events; rising Python GC Gen2 object counts.
- **Impact:** Abrupt termination of in-flight API requests or batch workers; elevated 502/503 error rates.
- **Likely Causes:** Unbounded `@lru_cache` on user-scoped methods; global dict/list accumulation; retaining DataFrames/large HTTP responses in closure references; reference cycles with `__del__`.
- **Safe Diagnostic Commands:**
  ```bash
  kubectl top pods -n banking-prod
kubectl describe pod <pod-name> -n banking-prod | grep -A5 'Last State'
python -X tracemalloc=10 -m banking_platform.diagnostics.mem_snapshot
  ```
- **Mitigation:** Increase replica count temporarily or raise memory limit as a short-term stopgap; cordon leaking pod and recycle via rolling restart (`kubectl rollout restart`).
- **Recovery:** Deploy fix replacing unbounded caches with TTL/bounded caches (`maxsize`), streaming large files via generators, and calling `del` / explicit context managers on large buffers.
- **Validation:** Run 30-minute soak test under synthetic load and confirm flat RSS curve (`tracemalloc` top-10 diff stable) with zero OOMKills.
- **Escalation Criteria:** Escalate to Staff Python Engineer if RSS grows inside C/Rust extensions (`polars`, `pyarrow`, `psycopg`) requiring `jemalloc`/`memray` native profiling. **Privileged/Destructive:** Modifying production K8s resource limits or forcing pod eviction requires Change Lead approval.
- **Prevention:** Enforce `maxsize` on all caches, stream file/Parquet reads, run nightly memory soak tests in staging, and alert on 6-hour RSS slope.

---

## RB-02: CPU Saturation and GIL Contention

- **Severity:** SEV-2 | **Domain:** Python Runtime
- **Symptoms:** API pods pegged at 100% CPU; severe p99 latency spikes despite modest request concurrency; CFS CPU throttling alerts.
- **Detection Signals:** `container_cpu_cfs_throttled_periods_total > 20%`; `py-spy` flamegraph dominated by pure-Python loops, regex backtracking, or JSON/Pydantic parsing.
- **Impact:** Slow request throughput, worker health-check timeouts, cascading downstream retries.
- **Likely Causes:** CPU-bound hashing, regex catastrophic backtracking (ReDoS), Pandas row-wise `.apply()`, or synchronous crypto running inside ASGI event-loop workers.
- **Safe Diagnostic Commands:**
  ```bash
  py-spy top --pid <uvicorn-worker-pid> --duration 15
py-spy record -o /tmp/profile.svg --pid <pid> --duration 30
  ```
- **Mitigation:** Horizontally scale HPA minReplicas immediately; shed non-critical reporting traffic via rate-limit tier.
- **Recovery:** Offload CPU-bound work to `ProcessPoolExecutor`, Celery workers, or vectorized Polars/Rust expressions; fix ReDoS patterns and tune Uvicorn worker count to `CPU cores`.
- **Validation:** Verify p99 latency returns below SLO (`< 150ms`) and CFS throttling drops below `2%` under peak load.
- **Escalation Criteria:** Escalate to Performance Engineering if saturation persists after horizontal scaling or indicates kernel/cgroup noisy neighbors.
- **Prevention:** Benchmark hot endpoints with `py-spy` in CI performance gates; ban pure-Python row loops on large payloads.

---

## RB-03: Asyncio Deadlock and Task Starvation

- **Severity:** SEV-1 | **Domain:** Asyncio Runtime
- **Symptoms:** FastAPI worker stops responding completely; `/health/live` times out; zero CPU usage while active request count stays pinned.
- **Detection Signals:** Event-loop lag metric `> 1000ms`; Uvicorn worker heartbeat timeout; `asyncio.all_tasks()` shows tasks waiting indefinitely on `asyncio.Lock` or `Semaphore`.
- **Impact:** Complete outage of affected worker processes; traffic blackholing until K8s kills the pod.
- **Likely Causes:** Non-reentrant `asyncio.Lock` acquired twice in nested coroutines; circular lock wait between two tasks; `Queue.put()` waiting on full queue whose consumer is blocked on the producer.
- **Safe Diagnostic Commands:**
  ```bash
  kill -USR1 <pid>  # trigger faulthandler / asyncio task dump
python -c 'import asyncio; print("Verify PYTHONASYNCIODEBUG=1 in staging")'
  ```
- **Mitigation:** Recycle hung pods via rolling restart; route traffic to healthy replicas.
- **Recovery:** Eliminate nested lock acquisition, enforce `asyncio.wait_for(..., timeout=...)` around lock/queue awaits, and adopt `asyncio.TaskGroup` for structured cancellation.
- **Validation:** Run concurrency stress tests (`pytest -k async_stress`) verifying zero stuck tasks and clean cancellation under timeouts.
- **Escalation Criteria:** Escalate to Principal Backend Engineer if deadlocks span external C-extension event loops. **Privileged/Destructive:** Killing active payment worker pods requires verifying idempotency safety first.
- **Prevention:** Enable `PYTHONASYNCIODEBUG=1` in CI/staging; mandate timeouts on all locks, semaphores, and queues.

---

## RB-04: Blocking I/O Inside Asyncio Event Loop

- **Severity:** SEV-2 | **Domain:** Asyncio Runtime
- **Symptoms:** Periodic 200ms–5s latency stalls affecting unrelated fast endpoints (including `/health/ready`) whenever a specific route is called.
- **Detection Signals:** Event-loop lag spikes correlating with specific route invocations; `py-spy` shows `requests.get`, `time.sleep`, `psycopg2`, or `open()` inside `async def`.
- **Impact:** Head-of-line blocking across all concurrent requests sharing the worker event loop.
- **Likely Causes:** Developer called a synchronous SDK (`requests`, `azure-storage-blob` sync client, `psycopg2`, `duckdb.execute`) directly inside an `async def` FastAPI endpoint.
- **Safe Diagnostic Commands:**
  ```bash
  git grep -n 'requests\.' flagship-platform/apps/api/
py-spy dump --pid <uvicorn-worker-pid>
  ```
- **Mitigation:** Temporarily increase Uvicorn worker count to reduce blast radius per loop while hotfix is prepared.
- **Recovery:** Switch to true async clients (`httpx.AsyncClient`, `asyncpg`, `aiohttp`) or change the FastAPI route from `async def` to `def` (or wrap with `asyncio.to_thread`).
- **Validation:** Confirm event-loop lag stays `< 10ms` p99 while load-testing the fixed route alongside `/health/ready`.
- **Escalation Criteria:** Escalate to Staff Backend Engineer if a vendor SDK lacks an async interface and requires dedicated worker isolation.
- **Prevention:** Enable Ruff `ASYNC` lint rules (`ruff check --select ASYNC`) in CI to catch `time.sleep` and blocking calls in `async def`.

---

## RB-05: Thread Pool Exhaustion in ASGI Workers

- **Severity:** SEV-2 | **Domain:** FastAPI / ASGI
- **Symptoms:** Sync `def` FastAPI endpoints queue indefinitely while `async def` health checks still succeed; sudden latency cliff at ~40 concurrent requests.
- **Detection Signals:** AnyIO default threadpool limiter (`40` tokens) at 100% saturation; rising request queue wait times in OTel spans.
- **Impact:** Severe degradation or 504 timeouts on all synchronous DB/analytics endpoints.
- **Likely Causes:** Slow synchronous SQL queries or un-timed external HTTP calls holding all 40 AnyIO worker threads simultaneously.
- **Safe Diagnostic Commands:**
  ```bash
  kubectl logs -l app=banking-api --tail=200 | grep -i 'timeout\|pool'
python -c 'import anyio; print(anyio.to_thread.current_default_thread_limiter().total_tokens)'
  ```
- **Mitigation:** Terminate slow DB queries via read-only inspection + DBA kill; scale API pods horizontally.
- **Recovery:** Enforce strict SQL `statement_timeout`, migrate hot routes to async drivers, and isolate slow reporting routes into dedicated bulkheaded workers.
- **Validation:** Load-test concurrent sync routes and confirm active thread usage remains `< 60%` of limiter capacity.
- **Escalation Criteria:** Escalate to DBA if thread exhaustion is driven by database lock contention (see `RB-12`).
- **Prevention:** Never allow unbounded synchronous waits; set explicit timeouts on every DB and HTTP call.

---

## RB-06: API p99 Latency Degradation

- **Severity:** SEV-2 | **Domain:** FastAPI / Backend
- **Symptoms:** API p95/p99 latency breaches SLO (`> 300ms`) while error rate remains low.
- **Detection Signals:** OTel trace waterfall highlights N+1 SQL queries, slow JSON serialization, or downstream dependency slowdown.
- **Impact:** Poor analyst UX, client timeouts, and potential retry storms.
- **Likely Causes:** SQLAlchemy lazy-loading N+1 queries; missing DB index after recent deploy; large unpaginated responses; downstream API degradation.
- **Safe Diagnostic Commands:**
  ```bash
  kubectl logs -l app=banking-api --tail=100 | grep 'duration_ms'
# Inspect slowest OTel traces by route in Tempo / App Insights
  ```
- **Mitigation:** Enable response caching for read-heavy reference endpoints; roll back recent release if regression aligns with deploy timestamp.
- **Recovery:** Replace lazy loads with `selectinload`/`joinedload`, add missing composite index `CONCURRENTLY`, and enforce cursor pagination.
- **Validation:** Verify p99 latency returns below SLO across 3 consecutive 5-minute windows.
- **Escalation Criteria:** Escalate to DBA for query-plan regressions (`EXPLAIN ANALYZE`) or Network Engineering for Private Link latency.
- **Prevention:** Enforce SQL query-count assertions in integration tests and run automated latency regression gates in staging.

---

## RB-07: Upstream HTTP Connection and Timeout Failures

- **Severity:** SEV-2 | **Domain:** HTTPX / Integrations
- **Symptoms:** Spike in `httpx.ConnectTimeout`, `ReadTimeout`, `PoolTimeout`, or `502`/`504` responses when calling FX, payment rail, or Entra ID endpoints.
- **Detection Signals:** HTTPX client pool exhaustion metrics; elevated DNS resolution times; circuit breaker state transitioning to `OPEN`.
- **Impact:** Failed external payment lookups, FX quote delays, or auth JWKS refresh failures.
- **Likely Causes:** Creating a new `httpx.AsyncClient` per request (ephemeral port exhaustion); missing timeouts; downstream provider outage; firewall/Private DNS misconfiguration.
- **Safe Diagnostic Commands:**
  ```bash
  curl -svo /dev/null -w 'dns:%{time_namelookup} tcp:%{time_connect} tls:%{time_appconnect} total:%{time_total}\n' https://status.example.com/health
nslookup <upstream-host>
  ```
- **Mitigation:** Trip circuit breaker to serve cached/degraded responses where safe (e.g., cached JWKS); enable jittered exponential backoff.
- **Recovery:** Ensure a single lifespan-managed `httpx.AsyncClient` with explicit `Timeout(connect=3.0, read=10.0, pool=5.0)` and `Limits(max_connections=100)`.
- **Validation:** Confirm zero `PoolTimeout` errors and healthy downstream HTTP 2xx rate over 15 minutes.
- **Escalation Criteria:** Escalate to Network Engineering / Cloud Ops for Azure Firewall/Private DNS issues, or Vendor Support for third-party rail outages.
- **Prevention:** Mandate shared lifespan HTTPX clients, circuit breakers, and chaos timeout tests in CI.

---

## RB-08: Serialization Overhead and Unbounded JSON Payloads

- **Severity:** SEV-3 | **Domain:** FastAPI / Pydantic
- **Symptoms:** Single API request consumes >500 MB RAM and 3+ seconds of CPU returning a massive JSON list.
- **Detection Signals:** HTTP response body sizes `> 10 MB`; OTel serialization span dominates total request latency.
- **Impact:** Memory spikes, pod OOMs, and browser tab freezes in Streamlit/web clients.
- **Likely Causes:** Endpoint missing mandatory `limit` cap or returning full historical ledger/audit arrays without cursor pagination.
- **Safe Diagnostic Commands:**
  ```bash
  kubectl logs -l app=banking-api --tail=200 | awk '/response_bytes/ && $0 ~ /[0-9]{7,}/'
  ```
- **Mitigation:** Enforce API gateway max response/request body limits and rate-limit offending client.
- **Recovery:** Enforce Pydantic `limit: int = Field(default=50, ge=1, le=500)` and cursor pagination; stream bulk exports as NDJSON/Parquet via async job.
- **Validation:** Verify max JSON response size stays `< 1 MB` and p99 serialization time `< 20ms`.
- **Escalation Criteria:** Escalate to Product/API Owner if an external consumer relies on unpaginated bulk pulls.
- **Prevention:** Lint all collection endpoints in OpenAPI CI checks to require pagination parameters.

---

## RB-09: Background Worker Queue Backlog and Poison Tasks

- **Severity:** SEV-2 | **Domain:** Async Workers / Celery
- **Symptoms:** Task queue depth grows continuously; reconciliation or notification jobs delayed by >30 minutes; workers repeatedly crash-loop on the same task ID.
- **Detection Signals:** Redis/Broker queue depth alert; task retry count hitting max retries; worker `OOMKilled` or unhandled exception loop.
- **Impact:** Delayed customer notifications, stale analytical snapshots, or missed EOD recon SLA.
- **Likely Causes:** Poison-pill message with malformed payload triggering infinite retries; downstream outage slowing worker throughput; undersized worker replica count.
- **Safe Diagnostic Commands:**
  ```bash
  kubectl get pods -l app=banking-worker -n banking-prod
# Inspect dead-letter queue and top failing task names
  ```
- **Mitigation:** Route failing poison tasks to Dead-Letter Queue (DLQ) with max retry cap; scale healthy worker pods to drain backlog.
- **Recovery:** Fix payload parser/validator bug, deploy worker patch, and replay DLQ messages safely with idempotency keys.
- **Validation:** Confirm queue depth returns to `< 10` and DLQ ingress rate drops to `0`.
- **Escalation Criteria:** Escalate to Domain Owner before purging or replaying financial DLQ tasks. **Privileged/Destructive:** Purging a production queue is strictly prohibited without Incident Commander sign-off.
- **Prevention:** Configure bounded retries with exponential backoff, explicit `acks_late=True` with idempotent tasks, and automated DLQ alerting.

---

## RB-10: Streamlit UI Session and Cache Exhaustion

- **Severity:** SEV-3 | **Domain:** Python Frontend
- **Symptoms:** Streamlit Control Centre becomes sluggish, disconnects WebSockets, or resets analyst filter selections unexpectedly.
- **Detection Signals:** Streamlit container memory `> 85%`; high rate of duplicate FastAPI calls per analyst click; WebSocket 1006 disconnect errors.
- **Impact:** Degraded internal banking operations dashboard; analysts unable to triage recon breaks smoothly.
- **Likely Causes:** Missing `@st.cache_data(ttl=...)` causing full API refetch on every widget rerun; storing huge DataFrames in `st.session_state`; missing sticky sessions across multiple replicas.
- **Safe Diagnostic Commands:**
  ```bash
  kubectl top pods -l app=banking-ui -n banking-prod
kubectl logs -l app=banking-ui --tail=100 | grep -i 'websocket\|memory\|error'
  ```
- **Mitigation:** Enable sticky sessions on ingress, recycle memory-saturated UI pod, and temporarily cap table display rows to 500.
- **Recovery:** Wrap API reads with `@st.cache_data(ttl=30, max_entries=100)`, batch filter inputs inside `st.form`, and move heavy aggregations to FastAPI/DuckDB.
- **Validation:** Simulate 50 concurrent analyst sessions and verify steady memory usage and `< 500ms` rerun latency.
- **Escalation Criteria:** Escalate to Platform Architect to evaluate React/TypeScript migration (per `ADR-001`) if concurrent users exceed 300.
- **Prevention:** Enforce server-side pagination, TTL caching, and zero direct DB queries in UI code reviews.

---
