"""Tests for PY-DE-001 Polars + DuckDB ETL."""

from __future__ import annotations

import json
from pathlib import Path

from .polars_duckdb_etl_example import run_polars_duckdb_etl
from .polars_duckdb_etl_solution import top_accounts_by_volume


def test_polars_duckdb_etl() -> None:
    records = json.loads((Path(__file__).parent / "sample_data.json").read_text(encoding="utf-8"))
    summary = run_polars_duckdb_etl(records)
    by_ccy = {row["currency"]: row for row in summary}
    assert by_ccy["EUR"]["txn_count"] == 2
    assert by_ccy["EUR"]["total_cents"] == 35000
    assert by_ccy["GBP"]["total_cents"] == 50000


def test_top_accounts_solution() -> None:
    records = json.loads((Path(__file__).parent / "sample_data.json").read_text(encoding="utf-8"))
    top = top_accounts_by_volume(records, limit=2)
    assert len(top) == 2
    assert top[0]["account_id"] == "ACC-2"
