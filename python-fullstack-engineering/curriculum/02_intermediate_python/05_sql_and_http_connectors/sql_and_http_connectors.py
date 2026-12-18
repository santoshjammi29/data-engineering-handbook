"""Level 02, Module 05: SQL & HTTP Connectors, Parameterized Queries & Retries.

Demonstrates parameterized sqlite3 queries, SQL injection prevention, atomic
double-entry transactions, HTTP client abstractions, bounded retry policies,
and clean separation between repository/transport adapters and domain logic.
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from decimal import Decimal
from typing import Protocol


def _create_in_memory_ledger_db() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.execute(
        """
        CREATE TABLE ledger (
            txn_id TEXT PRIMARY KEY,
            account_id TEXT NOT NULL,
            amount_cents INTEGER NOT NULL CHECK (amount_cents != 0)
        )
        """
    )
    return conn


def example_parameterized_sqlite_queries() -> dict[str, object]:
    """Insert and aggregate synthetic postings via parameterized SQLite queries."""
    conn = _create_in_memory_ledger_db()
    rows = [
        ("TXN-1", "ACC-SYN-01", 25000),
        ("TXN-2", "ACC-SYN-01", -5000),
        ("TXN-3", "ACC-SYN-02", 10000),
    ]
    conn.executemany(
        "INSERT INTO ledger (txn_id, account_id, amount_cents) VALUES (?, ?, ?)",
        rows,
    )
    cur = conn.execute(
        "SELECT COALESCE(SUM(amount_cents), 0) FROM ledger WHERE account_id = ?",
        ("ACC-SYN-01",),
    )
    balance_cents = int(cur.fetchone()[0])
    conn.close()

    balance = Decimal(balance_cents) / Decimal(100)
    assert balance == Decimal("200.00")
    return {"account_id": "ACC-SYN-01", "balance": str(balance)}


def example_sql_injection_defense() -> dict[str, object]:
    """Prove parameterized queries treat SQL injection payloads as literal strings."""
    conn = _create_in_memory_ledger_db()
    conn.execute(
        "INSERT INTO ledger (txn_id, account_id, amount_cents) VALUES (?, ?, ?)",
        ("TXN-1", "ACC-SYN-01", 10000),
    )
    hostile_input = "' OR '1'='1"
    cur = conn.execute(
        "SELECT txn_id FROM ledger WHERE account_id = ?",
        (hostile_input,),
    )
    matched = cur.fetchall()
    conn.close()

    assert matched == []
    return {"hostile_input": hostile_input, "rows_returned": len(matched)}


def example_atomic_transaction_rollback() -> dict[str, object]:
    """Roll back both legs of a transfer if the second SQL statement fails."""
    conn = _create_in_memory_ledger_db()
    rolled_back = False
    try:
        with conn:
            conn.execute(
                "INSERT INTO ledger (txn_id, account_id, amount_cents) VALUES (?, ?, ?)",
                ("TXN-LEG-1", "ACC-SYN-01", -5000),
            )
            # Duplicate primary key forces IntegrityError -> rolls back TXN-LEG-1 too
            conn.execute(
                "INSERT INTO ledger (txn_id, account_id, amount_cents) VALUES (?, ?, ?)",
                ("TXN-LEG-1", "ACC-SYN-02", 5000),
            )
    except sqlite3.IntegrityError:
        rolled_back = True

    remaining = int(conn.execute("SELECT COUNT(*) FROM ledger").fetchone()[0])
    conn.close()
    assert rolled_back is True and remaining == 0
    return {"rolled_back": rolled_back, "remaining_rows": remaining}


@dataclass(frozen=True, slots=True)
class HttpResponse:
    status_code: int
    body: dict[str, str]


class HttpTransport(Protocol):
    def post(self, path: str, payload: dict[str, str], headers: dict[str, str]) -> HttpResponse: ...


class FlakyClearingTransport:
    """Offline fake HTTP transport that fails transiently before succeeding."""

    def __init__(self, fail_times: int) -> None:
        self._remaining_failures = fail_times
        self.attempts = 0

    def post(self, path: str, payload: dict[str, str], headers: dict[str, str]) -> HttpResponse:
        self.attempts += 1
        if self._remaining_failures > 0:
            self._remaining_failures -= 1
            return HttpResponse(status_code=503, body={"error": "upstream_busy"})
        return HttpResponse(
            status_code=200,
            body={"status": "ACCEPTED", "idem": headers["Idempotency-Key"]},
        )


def example_http_client_abstraction_and_idempotency() -> dict[str, str]:
    """Submit a synthetic payment via an abstracted HTTP transport with Idempotency-Key."""
    transport = FlakyClearingTransport(fail_times=0)
    resp = transport.post(
        "/v1/transfers",
        payload={"account_id": "ACC-SYN-01", "amount": "150.00"},
        headers={"Idempotency-Key": "IDEM-SYN-5001"},
    )
    assert resp.status_code == 200 and resp.body["idem"] == "IDEM-SYN-5001"
    return resp.body


def example_bounded_retry_with_backoff_schedule() -> dict[str, object]:
    """Retry transient 503 responses up to max_attempts and compute backoff delays."""

    def post_with_retries(transport: HttpTransport, max_attempts: int = 4) -> tuple[HttpResponse, list[float]]:
        backoff_delays: list[float] = []
        last_resp = HttpResponse(status_code=500, body={"error": "uninitialized"})
        for attempt in range(1, max_attempts + 1):
            last_resp = transport.post(
                "/v1/transfers",
                payload={"account_id": "ACC-SYN-01", "amount": "75.00"},
                headers={"Idempotency-Key": "IDEM-SYN-5002"},
            )
            if last_resp.status_code < 500:
                return last_resp, backoff_delays
            if attempt < max_attempts:
                backoff_delays.append(0.1 * (2 ** (attempt - 1)))
        return last_resp, backoff_delays

    transport = FlakyClearingTransport(fail_times=2)
    response, delays = post_with_retries(transport, max_attempts=4)
    assert response.status_code == 200
    assert transport.attempts == 3
    assert delays == [0.1, 0.2]
    return {"status_code": response.status_code, "attempts": transport.attempts, "delays": delays}


def example_repository_separation_of_concerns() -> dict[str, object]:
    """Separate pure SQL persistence from business-rule balance checks."""

    class LedgerRepository:
        def __init__(self, conn: sqlite3.Connection) -> None:
            self._conn = conn

        def record_entry(self, txn_id: str, account_id: str, amount_cents: int) -> None:
            with self._conn:
                self._conn.execute(
                    "INSERT INTO ledger (txn_id, account_id, amount_cents) VALUES (?, ?, ?)",
                    (txn_id, account_id, amount_cents),
                )

        def account_balance_cents(self, account_id: str) -> int:
            row = self._conn.execute(
                "SELECT COALESCE(SUM(amount_cents), 0) FROM ledger WHERE account_id = ?",
                (account_id,),
            ).fetchone()
            return int(row[0])

    conn = _create_in_memory_ledger_db()
    repo = LedgerRepository(conn)
    repo.record_entry("TXN-10", "ACC-SYN-09", 45000)
    repo.record_entry("TXN-11", "ACC-SYN-09", -12500)
    bal = repo.account_balance_cents("ACC-SYN-09")
    conn.close()
    assert bal == 32500
    return {"account_id": "ACC-SYN-09", "balance_cents": bal}


def main() -> None:
    """Execute all module examples and print deterministic summaries."""
    examples = [
        example_parameterized_sqlite_queries,
        example_sql_injection_defense,
        example_atomic_transaction_rollback,
        example_http_client_abstraction_and_idempotency,
        example_bounded_retry_with_backoff_schedule,
        example_repository_separation_of_concerns,
    ]
    for fn in examples:
        print(f"[{fn.__name__}] -> {fn()}")


if __name__ == "__main__":
    main()
