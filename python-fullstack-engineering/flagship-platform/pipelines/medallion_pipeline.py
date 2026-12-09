"""Runnable Polars + DuckDB Bronze -> Silver -> Gold Medallion pipeline over datasets/synthetic/."""

from __future__ import annotations

import json
from dataclasses import dataclass
from decimal import ROUND_HALF_EVEN, Decimal
from pathlib import Path

import duckdb
import polars as pl


@dataclass(frozen=True)
class MedallionSummary:
    bronze_rows: int
    silver_valid_rows: int
    silver_quarantined_rows: int
    gold_currency_groups: int
    gold_total_amount: str


def run_medallion_pipeline(
    datasets_dir: Path | None = None,
    output_dir: Path | None = None,
) -> MedallionSummary:
    """Execute Bronze -> Silver -> Gold transformations using Polars and DuckDB."""
    track_root = Path(__file__).resolve().parents[2]
    src_dir = datasets_dir or (track_root / "datasets" / "synthetic")
    out_dir = output_dir or (track_root / "flagship-platform" / "pipelines" / ".out")
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Bronze: raw immutable ingest (read amount as string so corrupt rows are quarantined, not crashed)
    bronze_df = pl.read_csv(
        src_dir / "transactions.csv",
        schema_overrides={"amount": pl.String},
    )
    bronze_path = out_dir / "bronze_transactions.parquet"
    bronze_df.write_parquet(bronze_path)

    # 2. Silver: deduplicate by idempotency_key, parse decimal amount, enforce positive amount & ISO currency
    deduped = bronze_df.unique(subset=["idempotency_key"], keep="first", maintain_order=True)
    parsed = deduped.with_columns(
        pl.col("amount").cast(pl.Float64, strict=False).alias("_amount_num")
    )
    valid_mask = (
        pl.col("_amount_num").is_not_null()
        & (pl.col("_amount_num") > 0)
        & pl.col("currency").is_in(["GBP", "EUR", "USD"])
    )
    silver_valid = parsed.filter(valid_mask).drop("_amount_num")
    silver_quarantine = parsed.filter(~valid_mask).drop("_amount_num")

    silver_path = out_dir / "silver_transactions.parquet"
    quarantine_path = out_dir / "silver_quarantine.parquet"
    silver_valid.write_parquet(silver_path)
    silver_quarantine.write_parquet(quarantine_path)

    # 3. Gold: DuckDB analytical rollup over Silver parquet using DECIMAL(18,2)
    con = duckdb.connect(database=":memory:")
    try:
        escaped_silver = str(silver_path).replace("'", "''")
        gold_rows = con.execute(
            f"""
            SELECT
                business_date,
                currency,
                COUNT(*) AS tx_count,
                SUM(CAST(amount AS DECIMAL(18, 2))) AS gross_amount
            FROM read_parquet('{escaped_silver}')
            GROUP BY business_date, currency
            ORDER BY business_date, currency
            """
        ).fetchall()
    finally:
        con.close()

    total_decimal = sum((Decimal(str(r[3])) for r in gold_rows), Decimal("0.00")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_EVEN
    )

    return MedallionSummary(
        bronze_rows=bronze_df.height,
        silver_valid_rows=silver_valid.height,
        silver_quarantined_rows=silver_quarantine.height,
        gold_currency_groups=len(gold_rows),
        gold_total_amount=str(total_decimal),
    )


if __name__ == "__main__":
    result = run_medallion_pipeline()
    print(json.dumps(result.__dict__, indent=2))
