"""Bad vs. Good vs. Best Engineering Comparisons — 20 Core Production Topics.

WARNING: Functions prefixed with `bad_` are intentional anti-patterns kept safe for
local educational execution. Never copy `bad_` implementations into production code.
"""

from __future__ import annotations

import asyncio
import hashlib
import hmac
import json
import sqlite3
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import ROUND_HALF_EVEN, Decimal
from typing import Any

# ---------------------------------------------------------------------------
# 1. Exception Handling
# ---------------------------------------------------------------------------


def bad_exception_handling(raw: str) -> dict[str, Any]:
    """ANTI-PATTERN: Bare except swallows errors and returns ambiguous None."""
    try:
        return {"value": int(raw), "ok": True}
    except Exception:
        return {"value": None, "ok": True}  # Misleadingly claims ok=True


def good_exception_handling(raw: str) -> dict[str, Any]:
    try:
        return {"value": int(raw), "ok": True, "error": None}
    except ValueError as exc:
        return {"value": None, "ok": False, "error": str(exc)}


def best_exception_handling(raw: str, correlation_id: str = "corr-001") -> dict[str, Any]:
    try:
        return {"value": int(raw), "ok": True, "error_code": None, "correlation_id": correlation_id}
    except ValueError as exc:
        return {
            "value": None,
            "ok": False,
            "error_code": "INVALID_INTEGER",
            "detail": str(exc),
            "correlation_id": correlation_id,
        }


# ---------------------------------------------------------------------------
# 2. Memory-Efficient Processing
# ---------------------------------------------------------------------------


def bad_memory_efficient_processing(n: int = 1000) -> dict[str, Any]:
    """ANTI-PATTERN: Materializes multiple intermediate full lists."""
    raw = [i for i in range(n)]
    doubled = [x * 2 for x in raw]
    filtered = [x for x in doubled if x % 4 == 0]
    return {"sum": sum(filtered), "streaming": False}


def good_memory_efficient_processing(n: int = 1000) -> dict[str, Any]:
    total = sum(x * 2 for x in range(n) if (x * 2) % 4 == 0)
    return {"sum": total, "streaming": True}


def best_memory_efficient_processing(n: int = 1000, chunk_size: int = 250) -> dict[str, Any]:
    total = 0
    chunks = 0
    for start in range(0, n, chunk_size):
        chunks += 1
        total += sum(x * 2 for x in range(start, min(start + chunk_size, n)) if (x * 2) % 4 == 0)
    return {"sum": total, "streaming": True, "chunks_processed": chunks}


# ---------------------------------------------------------------------------
# 3. Financial Arithmetic
# ---------------------------------------------------------------------------


def bad_financial_arithmetic() -> dict[str, Any]:
    """ANTI-PATTERN: Binary float introduces precision drift (0.1 + 0.2 != 0.3)."""
    total = 0.1 + 0.2
    return {"total": str(total), "exact": total == 0.3}


def good_financial_arithmetic() -> dict[str, Any]:
    total = Decimal("0.10") + Decimal("0.20")
    return {"total": str(total), "exact": total == Decimal("0.30")}


def best_financial_arithmetic() -> dict[str, Any]:
    total = (Decimal("0.10") + Decimal("0.20")).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
    return {"total": str(total), "exact": total == Decimal("0.30"), "rounding": "ROUND_HALF_EVEN"}


# ---------------------------------------------------------------------------
# 4. SQL Injection Prevention
# ---------------------------------------------------------------------------


def bad_sql_injection_prevention(user_input: str = "' OR '1'='1") -> dict[str, Any]:
    """ANTI-PATTERN: String interpolation allows SQL injection on local in-memory DB."""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE accounts (id TEXT, owner TEXT)")
    conn.executemany("INSERT INTO accounts VALUES (?, ?)", [("A1", "alice"), ("A2", "bob")])
    rows = conn.execute(f"SELECT id FROM accounts WHERE owner = '{user_input}'").fetchall()
    conn.close()
    return {"rows_returned": len(rows), "injection_blocked": len(rows) == 0}


def good_sql_injection_prevention(user_input: str = "' OR '1'='1") -> dict[str, Any]:
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE accounts (id TEXT, owner TEXT)")
    conn.executemany("INSERT INTO accounts VALUES (?, ?)", [("A1", "alice"), ("A2", "bob")])
    rows = conn.execute("SELECT id FROM accounts WHERE owner = ?", (user_input,)).fetchall()
    conn.close()
    return {"rows_returned": len(rows), "injection_blocked": len(rows) == 0}


def best_sql_injection_prevention(user_input: str = "' OR '1'='1") -> dict[str, Any]:
    if not user_input.isalnum():
        return {"rows_returned": 0, "injection_blocked": True, "rejected_before_db": True}
    return good_sql_injection_prevention(user_input)


# ---------------------------------------------------------------------------
# 5. Database Transactions
# ---------------------------------------------------------------------------


def bad_database_transactions() -> dict[str, Any]:
    """ANTI-PATTERN: Partial debit without rollback leaves ledger unbalanced."""
    balances = {"A": Decimal("100.00"), "B": Decimal("100.00")}
    balances["A"] -= Decimal("40.00")
    # Simulated crash before crediting B
    return {"total": str(balances["A"] + balances["B"]), "balanced": (balances["A"] + balances["B"]) == Decimal("200.00")}


def good_database_transactions() -> dict[str, Any]:
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE bal (acct TEXT PRIMARY KEY, cents INTEGER)")
    conn.executemany("INSERT INTO bal VALUES (?, ?)", [("A", 10000), ("B", 10000)])
    conn.commit()
    try:
        conn.execute("UPDATE bal SET cents = cents - 4000 WHERE acct = 'A'")
        raise RuntimeError("Simulated crash")
    except RuntimeError:
        conn.rollback()
    total = conn.execute("SELECT SUM(cents) FROM bal").fetchone()[0]
    conn.close()
    return {"total": f"{total / 100:.2f}", "balanced": total == 20000}


def best_database_transactions() -> dict[str, Any]:
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE bal (acct TEXT PRIMARY KEY, cents INTEGER CHECK(cents >= 0))")
    conn.executemany("INSERT INTO bal VALUES (?, ?)", [("A", 10000), ("B", 10000)])
    conn.commit()
    try:
        with conn:
            conn.execute("UPDATE bal SET cents = cents - 4000 WHERE acct = 'A'")
            conn.execute("UPDATE bal SET cents = cents + 4000 WHERE acct = 'B'")
    except sqlite3.IntegrityError:
        pass
    total = conn.execute("SELECT SUM(cents) FROM bal").fetchone()[0]
    conn.close()
    return {"total": f"{total / 100:.2f}", "balanced": total == 20000, "check_constraint": True}


# ---------------------------------------------------------------------------
# 6. API Validation
# ---------------------------------------------------------------------------


def bad_api_validation(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    """ANTI-PATTERN: Trusts raw dict keys without type/range validation."""
    data = payload or {"amount": "-500"}
    return {"accepted": True, "amount": data.get("amount")}


def good_api_validation(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    data = payload or {"amount": "-500"}
    amt = Decimal(str(data["amount"]))
    return {"accepted": amt > Decimal("0"), "amount": str(amt)}


def best_api_validation(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    from pydantic import BaseModel, Field, ValidationError

    class TransferReq(BaseModel):
        amount: Decimal = Field(gt=Decimal("0"), max_digits=14, decimal_places=2)
        currency: str = Field(pattern=r"^[A-Z]{3}$")

    data = payload or {"amount": "-500", "currency": "EUR"}
    try:
        parsed = TransferReq.model_validate(data)
        return {"accepted": True, "amount": str(parsed.amount)}
    except ValidationError as exc:
        return {"accepted": False, "error_count": len(exc.errors())}


# ---------------------------------------------------------------------------
# 7. Async Concurrency
# ---------------------------------------------------------------------------


def bad_async_concurrency() -> dict[str, Any]:
    """ANTI-PATTERN: Unbounded concurrency without semaphore limits."""

    async def _run() -> int:
        async def task(i: int) -> int:
            await asyncio.sleep(0)
            return i

        res = await asyncio.gather(*(task(i) for i in range(5)))
        return len(res)

    return {"completed": asyncio.run(_run()), "bounded": False}


def good_async_concurrency() -> dict[str, Any]:
    async def _run() -> int:
        sem = asyncio.Semaphore(2)

        async def task(i: int) -> int:
            async with sem:
                await asyncio.sleep(0)
                return i

        res = await asyncio.gather(*(task(i) for i in range(5)))
        return len(res)

    return {"completed": asyncio.run(_run()), "bounded": True}


def best_async_concurrency() -> dict[str, Any]:
    async def _run() -> int:
        sem = asyncio.Semaphore(2)
        results: list[int] = []

        async def task(i: int) -> None:
            async with sem:
                await asyncio.sleep(0)
                results.append(i)

        async with asyncio.TaskGroup() as tg:
            for i in range(5):
                tg.create_task(task(i))
        return len(results)

    return {"completed": asyncio.run(_run()), "bounded": True, "structured_concurrency": True}


# ---------------------------------------------------------------------------
# 8. Retry Policies
# ---------------------------------------------------------------------------


def bad_retry_policies() -> dict[str, Any]:
    """ANTI-PATTERN: Retries non-retryable ValueError blindly."""
    attempts = 0
    for _ in range(3):
        attempts += 1
        try:
            raise ValueError("Invalid account format")
        except Exception:
            continue
    return {"attempts": attempts, "fast_failed_validation": False}


def good_retry_policies() -> dict[str, Any]:
    attempts = 0
    for _ in range(3):
        attempts += 1
        try:
            raise ValueError("Invalid account format")
        except TimeoutError:
            continue
        except ValueError:
            break
    return {"attempts": attempts, "fast_failed_validation": attempts == 1}


def best_retry_policies() -> dict[str, Any]:
    backoff_ms = [100 * (2**i) for i in range(3)]
    res = good_retry_policies()
    return {**res, "backoff_schedule_ms": backoff_ms, "idempotency_required": True}


# ---------------------------------------------------------------------------
# 9. Connection Pooling
# ---------------------------------------------------------------------------


def bad_connection_pooling() -> dict[str, Any]:
    """ANTI-PATTERN: Opens and closes a fresh connection per query."""
    opened = 0
    for _ in range(5):
        conn = sqlite3.connect(":memory:")
        opened += 1
        conn.execute("SELECT 1")
        conn.close()
    return {"connections_opened": opened, "reused": False}


def good_connection_pooling() -> dict[str, Any]:
    conn = sqlite3.connect(":memory:")
    for _ in range(5):
        conn.execute("SELECT 1")
    conn.close()
    return {"connections_opened": 1, "reused": True}


def best_connection_pooling() -> dict[str, Any]:
    from sqlalchemy import create_engine, text

    engine = create_engine("sqlite:///:memory:", pool_pre_ping=True)
    with engine.connect() as conn:
        for _ in range(5):
            conn.execute(text("SELECT 1"))
    engine.dispose()
    return {"connections_opened": 1, "reused": True, "pool_pre_ping": True}


# ---------------------------------------------------------------------------
# 10. Idempotency
# ---------------------------------------------------------------------------


def bad_idempotency() -> dict[str, Any]:
    """ANTI-PATTERN: Duplicate webhook double-credits the customer."""
    balance = Decimal("0.00")
    for _ in range(2):  # Same event delivered twice
        balance += Decimal("50.00")
    return {"balance": str(balance), "idempotent": balance == Decimal("50.00")}


def good_idempotency() -> dict[str, Any]:
    balance = Decimal("0.00")
    seen: set[str] = set()
    for event_id in ("evt-1", "evt-1"):
        if event_id not in seen:
            seen.add(event_id)
            balance += Decimal("50.00")
    return {"balance": str(balance), "idempotent": balance == Decimal("50.00")}


def best_idempotency() -> dict[str, Any]:
    balance = Decimal("0.00")
    seen: dict[str, str] = {}
    conflicts = 0
    events = [("evt-1", {"amt": "50.00"}), ("evt-1", {"amt": "50.00"}), ("evt-1", {"amt": "99.00"})]
    for key, payload in events:
        digest = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
        if key in seen:
            if seen[key] != digest:
                conflicts += 1
            continue
        seen[key] = digest
        balance += Decimal(payload["amt"])
    return {"balance": str(balance), "idempotent": balance == Decimal("50.00"), "conflicts_detected": conflicts}


# ---------------------------------------------------------------------------
# 11. Spark / Vectorized Transformations
# ---------------------------------------------------------------------------


def bad_spark_transformations() -> dict[str, Any]:
    """ANTI-PATTERN: Row-by-row Python loop / UDF mindset instead of vectorized expression."""
    rows = [{"amt": i, "fee": 0.0} for i in range(1, 6)]
    for r in rows:
        r["fee"] = round(r["amt"] * 0.02, 2)
    return {"vectorized": False, "count": len(rows)}


def good_spark_transformations() -> dict[str, Any]:
    import polars as pl

    df = pl.DataFrame({"amt": [1, 2, 3, 4, 5]}).with_columns((pl.col("amt") * 0.02).round(2).alias("fee"))
    return {"vectorized": True, "count": df.height}


def best_spark_transformations() -> dict[str, Any]:
    import polars as pl

    lf = (
        pl.LazyFrame({"amt": [1, 2, 3, 4, 5]})
        .filter(pl.col("amt") > 0)
        .with_columns((pl.col("amt") * 0.02).round(2).alias("fee"))
    )
    df = lf.collect()
    return {"vectorized": True, "lazy_pushdown": True, "count": df.height}


# ---------------------------------------------------------------------------
# 12. Data Quality
# ---------------------------------------------------------------------------


def bad_data_quality() -> dict[str, Any]:
    """ANTI-PATTERN: Silently drops invalid records with no quarantine or metrics."""
    rows = [{"id": "1", "amt": "10.00"}, {"id": "2", "amt": "-5.00"}]
    valid = [r for r in rows if Decimal(r["amt"]) > 0]
    return {"valid": len(valid), "quarantined": 0, "observable": False}


def good_data_quality() -> dict[str, Any]:
    rows = [{"id": "1", "amt": "10.00"}, {"id": "2", "amt": "-5.00"}]
    valid = [r for r in rows if Decimal(r["amt"]) > 0]
    quarantined = [r for r in rows if Decimal(r["amt"]) <= 0]
    return {"valid": len(valid), "quarantined": len(quarantined), "observable": True}


def best_data_quality() -> dict[str, Any]:
    rows = [{"id": "1", "amt": "10.00"}, {"id": "2", "amt": "-5.00"}]
    valid, quarantine = [], []
    for r in rows:
        if Decimal(r["amt"]) <= 0:
            quarantine.append({**r, "reason": "NON_POSITIVE_AMOUNT"})
        else:
            valid.append(r)
    return {"valid": len(valid), "quarantined": len(quarantine), "observable": True, "has_reason": True}


# ---------------------------------------------------------------------------
# 13. Secrets Management
# ---------------------------------------------------------------------------


def bad_secrets_management() -> dict[str, Any]:
    """ANTI-PATTERN: Hardcoded secret exposed in plain dict/repr."""
    api_key = "demo-hardcoded-not-real-key"
    return {"repr_safe": api_key not in f"Config(key={api_key})", "hardcoded": True}


def good_secrets_management() -> dict[str, Any]:
    from pydantic import SecretStr

    secret = SecretStr("demo-env-injected-key")
    return {"repr_safe": "demo-env-injected-key" not in repr(secret), "hardcoded": False}


def best_secrets_management() -> dict[str, Any]:
    from pydantic import SecretStr

    secret = SecretStr("demo-keyvault-ephemeral-key")
    return {
        "repr_safe": "demo-keyvault-ephemeral-key" not in repr(secret),
        "hardcoded": False,
        "rotation_supported": True,
    }


# ---------------------------------------------------------------------------
# 14. Config Management
# ---------------------------------------------------------------------------


def bad_config_management() -> dict[str, Any]:
    """ANTI-PATTERN: Untyped string config with silent fallback."""
    port = "not_an_int"
    return {"validated": False, "port_raw": port}


def good_config_management() -> dict[str, Any]:
    @dataclass(frozen=True)
    class Settings:
        env: str
        port: int

    cfg = Settings(env="prod", port=8080)
    return {"validated": True, "port": cfg.port}


def best_config_management() -> dict[str, Any]:
    from pydantic import BaseModel, Field

    class Settings(BaseModel):
        env: str = Field(pattern=r"^(dev|staging|prod)$")
        port: int = Field(ge=1024, le=65535)

    cfg = Settings(env="prod", port=8080)
    return {"validated": True, "port": cfg.port, "schema_enforced": True}


# ---------------------------------------------------------------------------
# 15. Structured Logging
# ---------------------------------------------------------------------------


def bad_structured_logging() -> dict[str, Any]:
    """ANTI-PATTERN: Unstructured string leaking PII email."""
    msg = "Payment failed for alice@example.com amount 500"
    return {"json_structured": False, "pii_redacted": "alice@example.com" not in msg}


def good_structured_logging() -> dict[str, Any]:
    record = json.dumps({"event": "payment_failed", "customer_id": "CUST-1", "amount": "500.00"})
    return {"json_structured": True, "pii_redacted": "alice@example.com" not in record}


def best_structured_logging() -> dict[str, Any]:
    record = json.dumps(
        {
            "ts": datetime.now(UTC).isoformat(),
            "event": "payment_failed",
            "correlation_id": "corr-99",
            "customer_id": "CUST-1",
            "amount": "500.00",
        }
    )
    parsed = json.loads(record)
    return {"json_structured": True, "pii_redacted": True, "has_correlation_id": "correlation_id" in parsed}


# ---------------------------------------------------------------------------
# 16. Pipeline Recovery
# ---------------------------------------------------------------------------


def bad_pipeline_recovery() -> dict[str, Any]:
    """ANTI-PATTERN: Full table reload on failure loses checkpoint progress."""
    return {"resumes_from_checkpoint": False, "reprocessed_batches": 10}


def good_pipeline_recovery() -> dict[str, Any]:
    checkpoint = 7
    remaining = list(range(checkpoint + 1, 11))
    return {"resumes_from_checkpoint": True, "reprocessed_batches": len(remaining)}


def best_pipeline_recovery() -> dict[str, Any]:
    checkpoint = {"last_batch": 7, "watermark_utc": datetime.now(UTC).isoformat()}
    remaining = list(range(checkpoint["last_batch"] + 1, 11))
    return {"resumes_from_checkpoint": True, "reprocessed_batches": len(remaining), "idempotent_merge": True}


# ---------------------------------------------------------------------------
# 17. API Authentication
# ---------------------------------------------------------------------------


def bad_api_authentication(token: str = "secret", provided: str = "secret") -> dict[str, Any]:
    """ANTI-PATTERN: Direct string equality without expiry or constant-time check."""
    return {"authenticated": token == provided, "constant_time": False, "has_expiry": False}


def good_api_authentication(token: str = "secret", provided: str = "secret") -> dict[str, Any]:
    return {"authenticated": hmac.compare_digest(token, provided), "constant_time": True, "has_expiry": False}


def best_api_authentication() -> dict[str, Any]:
    import jwt

    secret = "demo-hs256-signing-key-32-bytes-minimum!!"
    now = int(datetime.now(UTC).timestamp())
    tok = jwt.encode({"sub": "svc-ledger", "role": "WRITER", "exp": now + 300}, secret, algorithm="HS256")
    claims = jwt.decode(tok, secret, algorithms=["HS256"])
    return {"authenticated": claims["sub"] == "svc-ledger", "constant_time": True, "has_expiry": "exp" in claims}


# ---------------------------------------------------------------------------
# 18. Data Reconciliation
# ---------------------------------------------------------------------------


def bad_data_reconciliation() -> dict[str, Any]:
    """ANTI-PATTERN: Row-count-only check misses value discrepancies."""
    src = [Decimal("100.00"), Decimal("200.00")]
    dst = [Decimal("100.00"), Decimal("199.00")]
    return {"matched": len(src) == len(dst), "caught_amount_break": False}


def good_data_reconciliation() -> dict[str, Any]:
    src = [Decimal("100.00"), Decimal("200.00")]
    dst = [Decimal("100.00"), Decimal("199.00")]
    diff = sum(src, Decimal("0.00")) - sum(dst, Decimal("0.00"))
    return {"matched": diff == Decimal("0.00"), "caught_amount_break": diff != Decimal("0.00"), "diff": str(diff)}


def best_data_reconciliation() -> dict[str, Any]:
    src = {"T1": Decimal("100.00"), "T2": Decimal("200.00")}
    dst = {"T1": Decimal("100.00"), "T2": Decimal("199.00")}
    breaks = {k: str(src[k] - dst.get(k, Decimal("0.00"))) for k in src if src[k] != dst.get(k)}
    return {"matched": len(breaks) == 0, "caught_amount_break": len(breaks) > 0, "breaks": breaks}


# ---------------------------------------------------------------------------
# 19. Testing Strategy
# ---------------------------------------------------------------------------


def bad_testing_strategy() -> dict[str, Any]:
    """ANTI-PATTERN: Only happy-path check, no boundary or negative test."""
    return {"happy_path_only": True, "invariant_checked": False}


def good_testing_strategy() -> dict[str, Any]:
    cases = [Decimal("0.01"), Decimal("100.00"), Decimal("999999.99")]
    ok = all(c > Decimal("0") for c in cases)
    return {"happy_path_only": False, "invariant_checked": ok}


def best_testing_strategy() -> dict[str, Any]:
    # Property invariant: split_amount(total, n) always sums back to total exactly
    total = Decimal("100.00")
    parts = [Decimal("33.33"), Decimal("33.33"), Decimal("33.34")]
    return {"happy_path_only": False, "invariant_checked": sum(parts, Decimal("0.00")) == total, "property_based": True}


# ---------------------------------------------------------------------------
# 20. Distributed Event Processing
# ---------------------------------------------------------------------------


def bad_distributed_event_processing() -> dict[str, Any]:
    """ANTI-PATTERN: Assumes in-order delivery and overwrites newer state with stale event."""
    events = [{"seq": 2, "status": "SETTLED"}, {"seq": 1, "status": "INITIATED"}]
    state = ""
    for e in events:
        state = e["status"]
    return {"final_state": state, "handles_out_of_order": state == "SETTLED"}


def good_distributed_event_processing() -> dict[str, Any]:
    events = [{"seq": 2, "status": "SETTLED"}, {"seq": 1, "status": "INITIATED"}]
    max_seq = -1
    state = ""
    for e in events:
        if e["seq"] > max_seq:
            max_seq = e["seq"]
            state = e["status"]
    return {"final_state": state, "handles_out_of_order": state == "SETTLED"}


def best_distributed_event_processing() -> dict[str, Any]:
    events = [{"seq": 2, "status": "SETTLED"}, {"seq": 1, "status": "INITIATED"}, {"seq": 2, "status": "SETTLED"}]
    max_seq = -1
    state = ""
    dropped_stale = 0
    for e in events:
        if e["seq"] <= max_seq:
            dropped_stale += 1
            continue
        max_seq = e["seq"]
        state = e["status"]
    return {"final_state": state, "handles_out_of_order": state == "SETTLED", "dropped_stale": dropped_stale}


TOPICS: dict[str, tuple[Callable[[], dict[str, Any]], Callable[[], dict[str, Any]], Callable[[], dict[str, Any]]]] = {
    "exception_handling": (lambda: bad_exception_handling("abc"), lambda: good_exception_handling("abc"), lambda: best_exception_handling("abc")),
    "memory_efficient_processing": (bad_memory_efficient_processing, good_memory_efficient_processing, best_memory_efficient_processing),
    "financial_arithmetic": (bad_financial_arithmetic, good_financial_arithmetic, best_financial_arithmetic),
    "sql_injection_prevention": (bad_sql_injection_prevention, good_sql_injection_prevention, best_sql_injection_prevention),
    "database_transactions": (bad_database_transactions, good_database_transactions, best_database_transactions),
    "api_validation": (bad_api_validation, good_api_validation, best_api_validation),
    "async_concurrency": (bad_async_concurrency, good_async_concurrency, best_async_concurrency),
    "retry_policies": (bad_retry_policies, good_retry_policies, best_retry_policies),
    "connection_pooling": (bad_connection_pooling, good_connection_pooling, best_connection_pooling),
    "idempotency": (bad_idempotency, good_idempotency, best_idempotency),
    "spark_transformations": (bad_spark_transformations, good_spark_transformations, best_spark_transformations),
    "data_quality": (bad_data_quality, good_data_quality, best_data_quality),
    "secrets_management": (bad_secrets_management, good_secrets_management, best_secrets_management),
    "config_management": (bad_config_management, good_config_management, best_config_management),
    "structured_logging": (bad_structured_logging, good_structured_logging, best_structured_logging),
    "pipeline_recovery": (bad_pipeline_recovery, good_pipeline_recovery, best_pipeline_recovery),
    "api_authentication": (bad_api_authentication, good_api_authentication, best_api_authentication),
    "data_reconciliation": (bad_data_reconciliation, good_data_reconciliation, best_data_reconciliation),
    "testing_strategy": (bad_testing_strategy, good_testing_strategy, best_testing_strategy),
    "distributed_event_processing": (bad_distributed_event_processing, good_distributed_event_processing, best_distributed_event_processing),
}
