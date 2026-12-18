# Quick Reference Cheat Sheets

> Production-grade cheat sheets for Python 3.11+, FastAPI + Pydantic v2, Polars & DuckDB, SQLAlchemy 2 + Alembic, and Banking Engineering Controls.

---

## 1. Python 3.11+ Core & Financial Hygiene

| Topic | Production Pattern | Avoid |
| :--- | :--- | :--- |
| **Money / Rates** | `Decimal("1250.50").quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)` | `1250.50` (`float`) or `Decimal(0.1)` |
| **UTC Timestamps** | `datetime.now(UTC)` (`from datetime import UTC, datetime`) | `datetime.utcnow()` (naive, deprecated) |
| **Business vs Event Date** | Separate `business_date: date` from `processed_at: datetime` | Truncating UTC timestamp to local date silently |
| **Immutable DTOs** | `@dataclass(frozen=True, slots=True)` or Pydantic `ConfigDict(frozen=True)` | Mutable dicts passed across layers |
| **Structural Typing** | `class LedgerRepo(Protocol): ...` | Deep inheritance hierarchies |
| **Exception Context** | `raise PostingError("unbalanced") from exc` | Bare `except:` or swallowing tracebacks |
| **Safe File Paths** | `Path(base_dir).resolve()` + `target.is_relative_to(base_dir)` | `os.path.join` with unsanitized user filenames |
| **Concurrency** | `asyncio.TaskGroup()` + `asyncio.Semaphore(n)` for I/O; `ProcessPoolExecutor` for CPU | Calling blocking `requests.get()` inside `async def` |
| **Context Managers** | `with contextlib.ExitStack() as stack:` for dynamic resources | Relying on `__del__` for file/socket cleanup |
| **Packaging** | `uv sync --locked`, `pyproject.toml`, pinned lockfiles | Unpinned `pip install` in CI/Docker |

---

## 2. FastAPI & Pydantic v2

```python
from decimal import Decimal
from typing import Annotated
from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field

class TransferRequest(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", str_strip_whitespace=True)

    source_account_id: str = Field(min_length=6, max_length=32)
    target_account_id: str = Field(min_length=6, max_length=32)
    currency: str = Field(pattern=r"^[A-Z]{3}$")
    amount: Decimal = Field(gt=Decimal("0.00"), max_digits=18, decimal_places=2)

router = APIRouter(prefix="/v1/transfers", tags=["transfers"])

@router.post("", status_code=status.HTTP_201_CREATED)
async def create_transfer(
    payload: TransferRequest,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key", min_length=8)],
) -> dict[str, str]:
    if payload.source_account_id == payload.target_account_id:
        raise HTTPException(status_code=422, detail="Source and target accounts must differ")
    return {"status": "accepted", "idempotency_key": idempotency_key}
```

**Checklist:**
- Use `extra="forbid"` on request schemas to reject unknown fields.
- Never use `async def` for blocking sync DB drivers (`psycopg2`, `sqlite3`, heavy `pandas`); use `def` (threadpool) or an async driver (`asyncpg`, `aiosqlite`).
- Propagate `X-Correlation-ID` via ASGI middleware into structured JSON logs (`structlog`).
- Enforce `Idempotency-Key` backed by a DB unique constraint on all state-mutating payment/ledger endpoints.

---

## 3. Polars & DuckDB Vectorized Analytics

### Polars Lazy Execution (Preferred over Eager)
```python
import polars as pl

summary = (
    pl.scan_parquet("datasets/synthetic/transactions.parquet")
    .filter(pl.col("status") == "POSTED")
    .group_by(["currency", "business_date"])
    .agg(
        pl.len().alias("tx_count"),
        pl.col("amount_minor").sum().alias("total_minor"),
    )
    .sort(["business_date", "currency"])
    .collect(engine="streaming")
)
```

### DuckDB Read-Only Sandboxed Query
```python
import duckdb

with duckdb.connect(":memory:", read_only=False) as con:
    con.execute("SET memory_limit = '512MB'")
    con.execute("SET threads = 2")
    con.execute("CREATE VIEW tx AS SELECT * FROM read_parquet('transactions.parquet')")
    con.execute("SET enable_external_access = false")
    rows = con.execute("SELECT currency, COUNT(*) AS n FROM tx GROUP BY currency LIMIT 100").fetchall()
```

**Rules:**
- Prefer `scan_parquet` + `.collect(engine="streaming")` over `read_parquet` for predicate/projection pushdown.
- Avoid Python UDFs (`map_elements`) inside Polars expressions; compose native expressions (`pl.when().then().otherwise()`).
- Always cap `memory_limit`, `threads`, and `LIMIT` in DuckDB sandboxes.

---

## 4. SQLAlchemy 2.0 & ACID Transactions

```python
from sqlalchemy import select
from sqlalchemy.orm import Session

def debit_account(session: Session, account_id: str, amount_minor: int) -> None:
    # Deterministic lock ordering prevents deadlocks across multi-account transfers
    stmt = select(Account).where(Account.id == account_id).with_for_update()
    account = session.execute(stmt).scalar_one()
    if account.balance_minor < amount_minor:
        raise InsufficientFundsError(account_id)
    account.balance_minor -= amount_minor
```

**Checklist:**
- Always acquire `SELECT ... FOR UPDATE` in deterministic primary-key order (`sorted([src_id, dst_id])`) to eliminate circular deadlocks.
- Configure `pool_size`, `max_overflow`, `pool_timeout`, and `pool_pre_ping=True`.
- Never hold a DB transaction open across external HTTP calls; commit local state + Transactional Outbox row first, then dispatch asynchronously.
- Use Alembic migrations with expand-and-contract steps (add nullable column -> backfill -> add constraint -> switch code -> drop old column) for zero-downtime releases.

---

## 5. Banking Controls & Security Quick Checklist

| Control | Implementation Requirement |
| :--- | :--- |
| **Double-Entry Invariant** | `SUM(debit_amount) == SUM(credit_amount)` per journal batch & currency |
| **Immutability** | Append-only ledger & audit log; reversals reference `reverses_entry_id` |
| **Maker-Checker** | `approver_id != creator_id` enforced in service layer and DB check constraint |
| **RBAC + Least Privilege** | Deny-by-default scopes checked on every FastAPI route; UI checks are cosmetic only |
| **PII Redaction** | Mask PAN, IBAN, SSN, email, phone in logs, metrics, traces, and LLM prompts |
| **Zero-Trust Auth** | OIDC / Workload Identity Federation (no long-lived static cloud secrets) |
| **CI/CD Gates** | `ruff` + `mypy` + `pytest` + `bandit` + `pip-audit` + `gitleaks` + SBOM |

---

**See Also:** [Production Runbooks](../../runbooks/README.md) · [Architecture Case Studies](../architecture/case_studies.md) · [ADRs](../adr/README.md)
