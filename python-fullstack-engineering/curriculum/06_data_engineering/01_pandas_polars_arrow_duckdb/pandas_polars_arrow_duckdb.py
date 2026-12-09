"""Level 06, Module 01: Pure Python, Pandas, Polars, Apache Arrow & DuckDB."""

from __future__ import annotations

from collections import defaultdict
from decimal import Decimal
from typing import Any

import duckdb
import pandas as pd
import polars as pl
import pyarrow as pa

SAMPLE_TXNS: list[dict[str, Any]] = [
    {"tx_id": "T1", "branch": "LON", "status": "POSTED", "amount_minor": 125050},
    {"tx_id": "T2", "branch": "LON", "status": "POSTED", "amount_minor": 74950},
    {"tx_id": "T3", "branch": "LON", "status": "VOID", "amount_minor": 999999},
    {"tx_id": "T4", "branch": "EDI", "status": "POSTED", "amount_minor": 300000},
    {"tx_id": "T5", "branch": "EDI", "status": "POSTED", "amount_minor": 150000},
]


def example_pure_python_decimal_aggregation() -> dict[str, Decimal]:
    """Aggregate POSTED banking transactions per branch in pure Python using Decimal."""
    totals: dict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
    for row in SAMPLE_TXNS:
        if row["status"] == "POSTED":
            totals[row["branch"]] += Decimal(row["amount_minor"]) / Decimal("100")
    result = dict(sorted(totals.items()))
    assert result == {"EDI": Decimal("4500.00"), "LON": Decimal("2000.00")}
    return result


def example_pandas_aggregation() -> dict[str, int]:
    """Run the identical POSTED branch aggregation in Pandas using integer minor units."""
    df = pd.DataFrame(SAMPLE_TXNS)
    posted = df[df["status"] == "POSTED"]
    grouped = posted.groupby("branch", as_index=True)["amount_minor"].sum().to_dict()
    result = {str(k): int(v) for k, v in sorted(grouped.items())}
    assert result == {"EDI": 450000, "LON": 200000}
    return result


def example_polars_lazy_aggregation() -> dict[str, int]:
    """Run the identical aggregation using Polars LazyFrame."""
    lf = pl.DataFrame(SAMPLE_TXNS).lazy()
    out = (
        lf.filter(pl.col("status") == "POSTED")
        .group_by("branch")
        .agg(pl.col("amount_minor").sum().alias("total_minor"))
        .sort("branch")
        .collect()
    )
    result = {row["branch"]: int(row["total_minor"]) for row in out.to_dicts()}
    assert result == {"EDI": 450000, "LON": 200000}
    return result


def example_duckdb_sql_aggregation() -> dict[str, int]:
    """Query the same dataset using DuckDB SQL directly over a PyArrow Table."""
    arrow_tbl = pa.Table.from_pylist(SAMPLE_TXNS)
    con = duckdb.connect(":memory:")
    con.register("txns", arrow_tbl)
    rows = con.execute(
        """
        SELECT branch, SUM(amount_minor) AS total_minor
        FROM txns
        WHERE status = 'POSTED'
        GROUP BY branch
        ORDER BY branch
        """
    ).fetchall()
    result = {str(branch): int(total) for branch, total in rows}
    assert result == {"EDI": 450000, "LON": 200000}
    return result


def example_arrow_zero_copy_and_scale_guide() -> dict[str, Any]:
    """Demonstrate Polars -> Arrow interchange and recommend engines by data volume."""
    pl_df = pl.DataFrame(SAMPLE_TXNS)
    pa_tbl = pl_df.to_arrow()
    assert pa_tbl.num_rows == 5

    def recommend_engine(size_gb: float, needs_uc_governance: bool) -> str:
        if needs_uc_governance or size_gb > 50.0:
            return "pyspark_photon_databricks"
        if size_gb >= 0.1:
            return "polars_or_duckdb"
        return "pure_python_or_polars"

    guide = {
        "10mb_local": recommend_engine(0.01, False),
        "12gb_single_node": recommend_engine(12.0, False),
        "800gb_lakehouse": recommend_engine(800.0, True),
    }
    assert guide["12gb_single_node"] == "polars_or_duckdb"
    assert guide["800gb_lakehouse"] == "pyspark_photon_databricks"
    return {"arrow_rows": pa_tbl.num_rows, "engine_guide": guide}


def run_all() -> dict[str, Any]:
    return {
        "pure_python_decimal_aggregation": example_pure_python_decimal_aggregation(),
        "pandas_aggregation": example_pandas_aggregation(),
        "polars_lazy_aggregation": example_polars_lazy_aggregation(),
        "duckdb_sql_aggregation": example_duckdb_sql_aggregation(),
        "arrow_zero_copy_and_scale_guide": example_arrow_zero_copy_and_scale_guide(),
    }


if __name__ == "__main__":
    results = run_all()
    print(f"Executed {len(results)} examples successfully.")
