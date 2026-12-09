"""Reference solution for PY-DE-001 top accounts by volume."""

from __future__ import annotations

from typing import Any

import duckdb
import polars as pl


def top_accounts_by_volume(records: list[dict[str, Any]], limit: int = 2) -> list[dict[str, Any]]:
    silver = (
        pl.DataFrame(records)
        .unique(subset=["txn_id"], keep="first")
        .filter(pl.col("amount_cents") > 0)
    )
    con = duckdb.connect(":memory:")
    con.register("silver_txns", silver.to_arrow())
    rows = con.execute(
        """
        SELECT account_id, SUM(amount_cents) AS total_cents
        FROM silver_txns
        GROUP BY account_id
        ORDER BY total_cents DESC, account_id ASC
        LIMIT ?
        """,
        [limit],
    ).fetchall()
    con.close()
    return [{"account_id": r[0], "total_cents": int(r[1])} for r in rows]
