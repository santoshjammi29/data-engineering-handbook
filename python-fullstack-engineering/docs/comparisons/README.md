# Engineering Comparisons: Bad vs. Good vs. Best & Stack Matrices

> Side-by-side comparisons covering 20 high-impact Python/data-engineering idioms, Python frontend frameworks, and analytical compute engines.

---

## 1. 20 Bad vs. Good vs. Best Engineering Comparisons

| # | Pattern / Domain | Bad (Production Hazard) | Good (Safe Baseline) | Best (Staff / Banking Standard) |
| :-: | :--- | :--- | :--- | :--- |
| **01** | **Monetary Math** | `balance = 0.1 + 0.2` (`float` drift) | `Decimal("0.1") + Decimal("0.2")` | `Decimal` + ISO 4217 currency scale + `ROUND_HALF_EVEN` + minor-unit storage |
| **02** | **Timestamps** | `datetime.utcnow()` (naive local/UTC mix) | `datetime.now(UTC)` | Separate `business_date: date` and `processed_at: datetime` (UTC, ISO-8601) |
| **03** | **Mutable Defaults** | `def add(item, items=[]):` | `def add(item, items=None):` | `items: Sequence[T] \| None = None` returning immutable tuple/copy |
| **04** | **Ledger Mutations** | `UPDATE ledger SET amount = ...` | Soft-delete flag + update log | Append-only double-entry journal + compensating reversal linked by `reverses_entry_id` |
| **05** | **API Idempotency** | Blind `POST /payments` inserts duplicate on retry | Check in-memory dict before insert | `Idempotency-Key` DB unique constraint + stored response replay + payload hash check |
| **06** | **SQL Construction** | `f"SELECT * FROM accounts WHERE id = '{uid}'"` | Parameterized `?` / `:uid` query | SQLAlchemy 2 typed bound statements + allowlisted sort/filter columns |
| **07** | **Async I/O** | `requests.get()` inside `async def` | `httpx.AsyncClient()` per request | Shared lifespan-managed `httpx.AsyncClient` with timeouts, retries, and circuit breaker |
| **08** | **DB Locking** | Unordered `FOR UPDATE` on `(src, dst)` | Catch deadlock and fail request | Deterministic PK-ordered `FOR UPDATE` + bounded retry with jitter |
| **09** | **DataFrame Transforms** | Row-by-row `df.iterrows()` in Pandas | Vectorized Pandas column ops | Polars `scan_parquet()` lazy query with predicate pushdown & streaming collect |
| **10** | **Error Handling** | `except Exception: pass` | Log error string and return `None` | Narrow exception types, `raise DomainError(...) from exc`, structured logs + correlation ID |
| **11** | **Configuration & Secrets** | Hardcoded API key or committed `.env` | `os.getenv("DB_URL")` scattered in code | Pydantic `BaseSettings` + Managed Identity / Key Vault + secret-rotation reload |
| **12** | **Logging** | `print(f"Paid {pan} {amount}")` | `logging.info(...)` plain text | `structlog` JSON logs with PII scrubber, `correlation_id`, `trace_id`, and log level hygiene |
| **13** | **Concurrency Scaling** | Unbounded `asyncio.gather(*10_000_tasks)` | Manual chunking loop | `asyncio.TaskGroup` + `asyncio.Semaphore` + backpressure queue + DLQ |
| **14** | **Analytics Isolation** | Ad-hoc `GROUP BY` on live OLTP Postgres | Read replica without statement timeout | Read-only DuckDB/Databricks SQL sandbox over PII-masked Silver/Gold Parquet |
| **15** | **Maker-Checker** | Hide "Approve" button in frontend only | Check role in FastAPI endpoint | Enforce `approver_id != creator_id` in service layer, DB constraint, and immutable audit log |
| **16** | **Schema Evolution** | Drop/rename column directly in prod | Add column manually via psql | Expand-and-contract Alembic migrations + versioned Pydantic/Avro data contracts |
| **17** | **File Handling** | `open(f"/data/{user_file}")` (path traversal) | Strip `../` with string replace | `Path.resolve()` + `is_relative_to(allowed_root)` + MIME/size validation |
| **18** | **Caching** | Unbounded `@lru_cache` on user-scoped methods | `@lru_cache(maxsize=1024)` | Bounded TTL cache / Redis with tenant-scoped keys, stampede lock, and explicit invalidation |
| **19** | **Testing** | Manual curl checks after deploy | Unit tests mocking everything | Test pyramid: fast unit + property-based (`hypothesis`) + real SQLite/Postgres integration + contract tests |
| **20** | **AI / LLM Integration** | Send raw customer rows to LLM + auto-execute SQL | Redact emails only + print SQL | Deterministic PII gateway + grounded RAG citations + read-only tools + mandatory HITL approval |

---

## 2. Python Frontend Framework Comparison

| Dimension | Streamlit | Plotly Dash | Reflex | NiceGUI | React + TypeScript |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Execution Model** | Top-to-bottom script rerun + session state | Declarative callback DAG over React | Python compiled to Next.js/React + WS | FastAPI + Vue/Quasar + WebSocket | Native browser SPA / SSR (Next.js) |
| **Time to MVP** | Fastest (hours) | Fast (1–2 days) | Moderate | Fast | Slower (separate FE team) |
| **Data/Chart Ergonomics** | Excellent (native DataFrames, Plotly, Altair) | Best-in-class interactive financial charts | Good | Good | Requires manual chart/table wiring |
| **Concurrency Ceiling** | ~50–300 active users/replica | ~200–1,000 active users/replica | Moderate (WS state per client) | Moderate (WS state per client) | 100k+ via CDN/edge |
| **Custom UX & WCAG 2.2 AA** | Constrained by widget primitives | Moderate customization | High | Moderate-High | Complete control |
| **Best Fit** | Internal ops control centres, DQ/recon dashboards, Databricks Apps | Quant/risk analytics desks, complex linked charts | Python teams needing custom SPA layouts | Async admin tools tightly coupled to FastAPI | External customer banking portals |

> See [ADR-001: Frontend Framework Selection](../adr/ADR-001-frontend-framework-selection.md) for the exact migration threshold from Streamlit to React/TypeScript.

---

## 3. Python Data Engine Comparison: Pandas vs. Polars vs. DuckDB vs. PySpark

| Dimension | Pandas 2.x | Polars | DuckDB | PySpark (Spark 3.5+ / Photon) |
| :--- | :--- | :--- | :--- | :--- |
| **Execution Engine** | Single-threaded NumPy/PyArrow | Multi-threaded Rust + Apache Arrow | Multi-threaded C++ vectorized SQL | Distributed JVM / Photon cluster |
| **Query Optimization** | Eager only | Lazy query optimizer (predicate & projection pushdown) | Cost-based vectorized SQL optimizer | Catalyst optimizer + AQE |
| **Memory Profile** | High (2x–5x dataset size) | Low (zero-copy Arrow + streaming engine) | Low (out-of-core disk spilling) | Horizontally scalable across nodes |
| **Sweet-Spot Data Size** | `< 1 GB` | `100 MB – 100 GB` (single node) | `100 MB – 500 GB` (single node) | `100 GB – 100+ TB` (distributed) |
| **SQL First vs DataFrame First** | DataFrame | Expression-based DataFrame | ANSI SQL (+ Python/Arrow zero-copy) | Both SQL and DataFrame |
| **Best Fit in Banking** | Small notebook prototyping, legacy ML libs | High-speed ETL, reconciliation, Parquet transforms | Ad-hoc SQL sandbox, local lakehouse queries, BI | Enterprise Medallion lakehouse, Delta/Iceberg at TB scale |

---

**See Also:** [Cheat Sheets](../cheat_sheets/README.md) · [Architecture Case Studies](../architecture/case_studies.md) · [ADRs](../adr/README.md)
