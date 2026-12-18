"""Databases & SQL Engineering Recipes (22 runnable SQLite/SQLAlchemy/DuckDB recipes)."""

from __future__ import annotations

import sqlite3
from typing import Any

import duckdb
from sqlalchemy import create_engine, text


def recipe_sqlite_parameterized_query() -> dict[str, Any]:
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE acct (id TEXT, bal INTEGER)")
    con.execute("INSERT INTO acct VALUES (?, ?)", ("A1", 1000))
    row = con.execute("SELECT bal FROM acct WHERE id = ?", ("A1",)).fetchone()
    con.close()
    return {"balance": row[0]}


def recipe_sqlite_atomic_transfer() -> dict[str, Any]:
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE acct (id TEXT PRIMARY KEY, bal INTEGER CHECK(bal >= 0))")
    con.executemany("INSERT INTO acct VALUES (?, ?)", [("A1", 500), ("A2", 200)])
    with con:
        con.execute("UPDATE acct SET bal = bal - 100 WHERE id = 'A1'")
        con.execute("UPDATE acct SET bal = bal + 100 WHERE id = 'A2'")
    rows = dict(con.execute("SELECT id, bal FROM acct").fetchall())
    con.close()
    return {"balances": rows}


def recipe_sqlite_upsert_on_conflict() -> dict[str, Any]:
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE fx (pair TEXT PRIMARY KEY, rate TEXT)")
    con.execute("INSERT INTO fx VALUES ('EURUSD', '1.08')")
    con.execute("INSERT INTO fx VALUES ('EURUSD', '1.09') ON CONFLICT(pair) DO UPDATE SET rate = excluded.rate")
    rate = con.execute("SELECT rate FROM fx WHERE pair = 'EURUSD'").fetchone()[0]
    con.close()
    return {"rate": rate}


def recipe_sqlite_optimistic_locking() -> dict[str, Any]:
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE acct (id TEXT PRIMARY KEY, bal INTEGER, ver INTEGER)")
    con.execute("INSERT INTO acct VALUES ('A1', 500, 1)")
    cur = con.execute("UPDATE acct SET bal = 600, ver = ver + 1 WHERE id = 'A1' AND ver = 1")
    stale = con.execute("UPDATE acct SET bal = 700, ver = ver + 1 WHERE id = 'A1' AND ver = 1")
    con.close()
    return {"first_updated": cur.rowcount, "stale_rejected": stale.rowcount == 0}


def recipe_sqlite_foreign_key_enforcement() -> dict[str, Any]:
    con = sqlite3.connect(":memory:")
    con.execute("PRAGMA foreign_keys = ON")
    con.execute("CREATE TABLE cust (id TEXT PRIMARY KEY)")
    con.execute("CREATE TABLE acct (id TEXT PRIMARY KEY, cust_id TEXT REFERENCES cust(id))")
    rejected = False
    try:
        con.execute("INSERT INTO acct VALUES ('A1', 'MISSING')")
    except sqlite3.IntegrityError:
        rejected = True
    con.close()
    return {"fk_enforced": rejected}


def recipe_sqlite_composite_index_plan() -> dict[str, Any]:
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE txns (acct TEXT, bdate TEXT, amt INTEGER)")
    con.execute("CREATE INDEX idx_acct_date ON txns(acct, bdate)")
    plan = con.execute("EXPLAIN QUERY PLAN SELECT amt FROM txns WHERE acct = 'A1' AND bdate = '2026-04-01'").fetchall()
    con.close()
    return {"uses_index": any("idx_acct_date" in str(p) for p in plan)}


def recipe_sqlite_window_running_balance() -> dict[str, Any]:
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE mov (seq INTEGER, amt INTEGER)")
    con.executemany("INSERT INTO mov VALUES (?, ?)", [(1, 100), (2, -30), (3, 50)])
    rows = con.execute("SELECT seq, SUM(amt) OVER (ORDER BY seq) FROM mov").fetchall()
    con.close()
    return {"running_final": rows[-1][1]}


def recipe_sqlite_cte_dedup_latest() -> dict[str, Any]:
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE snap (id TEXT, ver INTEGER, val TEXT)")
    con.executemany("INSERT INTO snap VALUES (?, ?, ?)", [("K1", 1, "old"), ("K1", 2, "new")])
    row = con.execute(
        "WITH ranked AS (SELECT *, ROW_NUMBER() OVER (PARTITION BY id ORDER BY ver DESC) rn FROM snap) "
        "SELECT val FROM ranked WHERE rn = 1"
    ).fetchone()
    con.close()
    return {"latest": row[0]}


def recipe_sqlite_json_extract() -> dict[str, Any]:
    con = sqlite3.connect(":memory:")
    val = con.execute("SELECT json_extract('{\"ccy\":\"GBP\",\"amt\":50}', '$.ccy')").fetchone()[0]
    con.close()
    return {"ccy": val}


def recipe_sqlite_savepoint_partial_rollback() -> dict[str, Any]:
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE log (msg TEXT)")
    con.execute("INSERT INTO log VALUES ('step1')")
    con.execute("SAVEPOINT sp1")
    con.execute("INSERT INTO log VALUES ('bad_step')")
    con.execute("ROLLBACK TO sp1")
    con.commit()
    rows = [r[0] for r in con.execute("SELECT msg FROM log").fetchall()]
    con.close()
    return {"rows": rows}


def recipe_sqlalchemy_engine_select() -> dict[str, Any]:
    engine = create_engine("sqlite:///:memory:")
    with engine.connect() as conn:
        val = conn.execute(text("SELECT :x + :y"), {"x": 20, "y": 22}).scalar_one()
    engine.dispose()
    return {"sum": val}


def recipe_sqlalchemy_batch_insert() -> dict[str, Any]:
    engine = create_engine("sqlite:///:memory:")
    with engine.begin() as conn:
        conn.execute(text("CREATE TABLE items (id TEXT, amt INTEGER)"))
        conn.execute(text("INSERT INTO items VALUES (:id, :amt)"), [{"id": "1", "amt": 10}, {"id": "2", "amt": 20}])
        cnt = conn.execute(text("SELECT COUNT(*) FROM items")).scalar_one()
    engine.dispose()
    return {"inserted": cnt}


def recipe_duckdb_group_by_rollup() -> dict[str, Any]:
    con = duckdb.connect(":memory:")
    rows = con.execute(
        "SELECT ccy, SUM(amt) FROM (VALUES ('EUR', 10), ('EUR', 20), ('GBP', 50)) t(ccy, amt) GROUP BY ROLLUP(ccy)"
    ).fetchall()
    con.close()
    return {"row_count": len(rows)}


def recipe_duckdb_qualify_top_per_group() -> dict[str, Any]:
    con = duckdb.connect(":memory:")
    rows = con.execute(
        "SELECT acct, amt FROM (VALUES ('A1', 10), ('A1', 90), ('A2', 40)) t(acct, amt) "
        "QUALIFY ROW_NUMBER() OVER (PARTITION BY acct ORDER BY amt DESC) = 1 ORDER BY acct"
    ).fetchall()
    con.close()
    return {"top": rows}


def recipe_duckdb_pivot_currency_matrix() -> dict[str, Any]:
    con = duckdb.connect(":memory:")
    rows = con.execute(
        "SELECT acct, SUM(amt) FILTER (WHERE ccy='EUR') AS eur, SUM(amt) FILTER (WHERE ccy='GBP') AS gbp "
        "FROM (VALUES ('A1', 'EUR', 10), ('A1', 'GBP', 25)) t(acct, ccy, amt) GROUP BY acct"
    ).fetchall()
    con.close()
    return {"eur": rows[0][1], "gbp": rows[0][2]}


def recipe_duckdb_asof_fx_join() -> dict[str, Any]:
    con = duckdb.connect(":memory:")
    con.execute("CREATE TABLE txns AS SELECT 1 AS id, 105 AS ts")
    con.execute("CREATE TABLE fx AS SELECT 100 AS ts, 1.08 AS rate UNION ALL SELECT 110, 1.09")
    rate = con.execute("SELECT f.rate FROM txns t ASOF JOIN fx f ON t.ts >= f.ts").fetchone()[0]
    con.close()
    return {"matched_rate": rate}


def recipe_scd_type2_effective_dating() -> dict[str, Any]:
    rows = [
        {"cust": "C1", "tier": "SILVER", "from": "2025-01-01", "to": "2026-01-01", "is_current": False},
        {"cust": "C1", "tier": "GOLD", "from": "2026-01-01", "to": "9999-12-31", "is_current": True},
    ]
    current = [r for r in rows if r["is_current"]][0]
    return {"current_tier": current["tier"]}


def recipe_keyset_pagination_query() -> dict[str, Any]:
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE ev (id INTEGER PRIMARY KEY, val TEXT)")
    con.executemany("INSERT INTO ev VALUES (?, ?)", [(1, "a"), (2, "b"), (3, "c"), (4, "d")])
    page2 = con.execute("SELECT id, val FROM ev WHERE id > ? ORDER BY id LIMIT 2", (2,)).fetchall()
    con.close()
    return {"page2_ids": [r[0] for r in page2]}


def recipe_outbox_table_poll_query() -> dict[str, Any]:
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE outbox (id INTEGER PRIMARY KEY, sent INTEGER)")
    con.executemany("INSERT INTO outbox VALUES (?, ?)", [(1, 1), (2, 0), (3, 0)])
    pending = con.execute("SELECT id FROM outbox WHERE sent = 0 ORDER BY id").fetchall()
    con.close()
    return {"pending_ids": [r[0] for r in pending]}


def recipe_double_entry_balance_check_sql() -> dict[str, Any]:
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE gl (entry_id TEXT, debit INTEGER, credit INTEGER)")
    con.executemany("INSERT INTO gl VALUES (?, ?, ?)", [("E1", 100, 0), ("E1", 0, 100)])
    diff = con.execute("SELECT SUM(debit) - SUM(credit) FROM gl").fetchone()[0]
    con.close()
    return {"balanced": diff == 0}


def recipe_idempotency_unique_constraint() -> dict[str, Any]:
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE idem (key TEXT PRIMARY KEY, hash TEXT)")
    con.execute("INSERT INTO idem VALUES ('k1', 'h1')")
    dup_blocked = False
    try:
        con.execute("INSERT INTO idem VALUES ('k1', 'h1')")
    except sqlite3.IntegrityError:
        dup_blocked = True
    con.close()
    return {"dup_blocked": dup_blocked}


def recipe_audit_append_only_trigger() -> dict[str, Any]:
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE audit (id INTEGER PRIMARY KEY, msg TEXT)")
    con.execute(
        "CREATE TRIGGER block_del BEFORE DELETE ON audit BEGIN SELECT RAISE(ABORT, 'append_only'); END"
    )
    con.execute("INSERT INTO audit VALUES (1, 'created')")
    blocked = False
    try:
        con.execute("DELETE FROM audit WHERE id = 1")
    except sqlite3.IntegrityError:
        blocked = True
    con.close()
    return {"delete_blocked": blocked}
