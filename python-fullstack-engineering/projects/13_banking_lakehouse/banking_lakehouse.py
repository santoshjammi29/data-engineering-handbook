"""Project 13: Banking Lakehouse (Polars + DuckDB Bronze -> Silver -> Gold)."""

from __future__ import annotations

import json
from decimal import ROUND_HALF_EVEN, Decimal
from pathlib import Path

import duckdb
import polars as pl


def run_lakehouse_medallion(datasets_dir: Path) -> dict[str, object]:
    """Run an in-memory Polars + DuckDB Medallion pipeline over synthetic transactions."""
    bronze = pl.read_csv(
        datasets_dir / "transactions.csv",
        schema_overrides={"amount": pl.String},
    )
    deduped = bronze.unique(subset=["idempotency_key"], keep="first", maintain_order=True)
    parsed = deduped.with_columns(
        pl.col("amount").cast(pl.Float64, strict=False).alias("_amt")
    )
    silver = parsed.filter(
        pl.col("_amt").is_not_null()
        & (pl.col("_amt") > 0)
        & pl.col("currency").is_in(["GBP", "EUR", "USD"])
    ).drop("_amt")

    con = duckdb.connect(database=":memory:")
    try:
        con.register("silver_tx", silver)
        gold_rows = con.execute(
            """
            SELECT currency, COUNT(*) AS tx_count, SUM(CAST(amount AS DECIMAL(18, 2))) AS gross
            FROM silver_tx
            GROUP BY currency
            ORDER BY currency
            """
        ).fetchall()
    finally:
        con.close()

    gold = {
        str(ccy): {
            "tx_count": int(cnt),
            "gross": str(Decimal(str(gross)).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)),
        }
        for ccy, cnt, gross in gold_rows
    }
    return {
        "bronze_rows": bronze.height,
        "silver_rows": silver.height,
        "gold_by_currency": gold,
    }


def run_demo() -> dict[str, object]:
    track_root = Path(__file__).resolve().parents[2]
    summary = run_lakehouse_medallion(track_root / "datasets" / "synthetic")
    return {"project": "13_banking_lakehouse", **summary}


if __name__ == "__main__":
    print(json.dumps(run_demo(), indent=2))
