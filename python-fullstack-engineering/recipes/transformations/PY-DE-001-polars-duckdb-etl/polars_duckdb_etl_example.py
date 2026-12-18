"""PY-DE-001: Polars LazyFrame + DuckDB Zero-Copy Medallion ETL."""

from __future__ import annotations

from typing import Any

import duckdb
import polars as pl


def run_polars_duckdb_etl(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Deduplicate and clean transactions in Polars, then aggregate by currency in DuckDB."""
    silver = (
        pl.DataFrame(records)
        .lazy()
        .unique(subset=["txn_id"], keep="first")
        .filter(pl.col("amount_cents") > 0)
        .with_columns(pl.col("currency").str.to_uppercase())
        .collect()
    )

    arrow_tbl = silver.to_arrow()
    con = duckdb.connect(":memory:")
    con.register("silver_txns", arrow_tbl)
    rows = con.execute(
        """
        SELECT
            currency,
            COUNT(*) AS txn_count,
            SUM(amount_cents) AS total_cents
        FROM silver_txns
        GROUP BY currency
        ORDER BY currency
        """
    ).fetchall()
    con.close()
    return [{"currency": r[0], "txn_count": int(r[1]), "total_cents": int(r[2])} for r in rows]
