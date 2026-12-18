"""Data Transformations Recipes (22 runnable Polars/DuckDB/PyArrow/Pandas recipes)."""

from __future__ import annotations

from decimal import ROUND_HALF_EVEN, Decimal
from typing import Any

import duckdb
import pandas as pd
import polars as pl
import pyarrow as pa


def recipe_polars_lazy_filter_select() -> dict[str, Any]:
    df = pl.LazyFrame({"id": [1, 2, 3], "amt": [10, -5, 30]}).filter(pl.col("amt") > 0).collect()
    return {"rows": df.height}


def recipe_polars_groupby_agg() -> dict[str, Any]:
    df = pl.DataFrame({"ccy": ["EUR", "EUR", "GBP"], "amt": [10, 20, 50]})
    out = df.group_by("ccy").agg(pl.col("amt").sum().alias("total")).sort("ccy")
    return {"eur": int(out.filter(pl.col("ccy") == "EUR")["total"][0])}


def recipe_polars_window_running_sum() -> dict[str, Any]:
    df = pl.DataFrame({"acct": ["A", "A", "B"], "amt": [10, 25, 40]}).with_columns(
        pl.col("amt").cum_sum().over("acct").alias("running")
    )
    return {"max_running": int(df["running"].max())}


def recipe_polars_dedup_keep_last() -> dict[str, Any]:
    df = pl.DataFrame({"id": ["T1", "T1", "T2"], "ver": [1, 2, 1]}).sort("ver").unique(subset=["id"], keep="last")
    return {"unique": df.height}


def recipe_polars_when_then_otherwise_tiering() -> dict[str, Any]:
    df = pl.DataFrame({"amt": [50, 5000, 50000]}).with_columns(
        pl.when(pl.col("amt") >= 10000).then(pl.lit("HIGH")).otherwise(pl.lit("STANDARD")).alias("tier")
    )
    return {"high_count": int((df["tier"] == "HIGH").sum())}


def recipe_polars_pivot_wide_summary() -> dict[str, Any]:
    df = pl.DataFrame({"acct": ["A1", "A1"], "ccy": ["EUR", "GBP"], "amt": [100, 200]})
    piv = df.pivot(on="ccy", index="acct", values="amt")
    return {"columns": sorted(piv.columns)}


def recipe_polars_unpivot_long_form() -> dict[str, Any]:
    df = pl.DataFrame({"acct": ["A1"], "eur": [100], "gbp": [200]})
    melted = df.unpivot(index="acct", variable_name="ccy", value_name="amt")
    return {"rows": melted.height}


def recipe_polars_struct_unnest() -> dict[str, Any]:
    df = pl.DataFrame({"meta": [{"acct": "A1", "ccy": "EUR"}]}).unnest("meta")
    return {"acct": df["acct"][0]}


def recipe_polars_explode_tags() -> dict[str, Any]:
    df = pl.DataFrame({"id": ["T1"], "tags": [["AML", "WIRE"]]}).explode("tags", empty_as_null=False)
    return {"rows": df.height}


def recipe_polars_join_asof_rates() -> dict[str, Any]:
    txns = pl.DataFrame({"ts": [10, 25], "amt": [100, 200]})
    fx = pl.DataFrame({"ts": [5, 20], "rate": [1.08, 1.09]})
    joined = txns.join_asof(fx, on="ts", strategy="backward")
    return {"rates": joined["rate"].to_list()}


def recipe_polars_null_fill_and_coalesce() -> dict[str, Any]:
    df = pl.DataFrame({"a": [None, 10], "b": [5, 20]}).with_columns(pl.coalesce(["a", "b"]).alias("val"))
    return {"vals": df["val"].to_list()}


def recipe_polars_string_normalization() -> dict[str, Any]:
    df = pl.DataFrame({"iban": [" gb29 nwbk "]}).with_columns(
        pl.col("iban").str.strip_chars().str.replace_all(" ", "").str.to_uppercase()
    )
    return {"iban": df["iban"][0]}


def recipe_pyarrow_zero_copy_table() -> dict[str, Any]:
    tbl = pa.table({"id": ["T1", "T2"], "cents": [1000, 2500]})
    df = pl.from_arrow(tbl)
    return {"rows": df.height}


def recipe_duckdb_over_polars_arrow() -> dict[str, Any]:
    df = pl.DataFrame({"ccy": ["USD", "USD", "GBP"], "cents": [100, 200, 500]})
    con = duckdb.connect(":memory:")
    con.register("t", df.to_arrow())
    total = con.execute("SELECT SUM(cents) FROM t WHERE ccy = 'USD'").fetchone()[0]
    con.close()
    return {"usd_cents": int(total)}


def recipe_pandas_copy_on_write_safe_transform() -> dict[str, Any]:
    pdf = pd.DataFrame({"amt": [10, 20, 30]})
    out = pdf.assign(fee=pdf["amt"] * 0.01)
    return {"fee_sum": round(float(out["fee"].sum()), 2)}


def recipe_decimal_fx_conversion_batch() -> dict[str, Any]:
    rows = [{"amt": Decimal("100.00"), "rate": Decimal("1.0855")}]
    converted = [(r["amt"] * r["rate"]).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN) for r in rows]
    return {"usd": str(converted[0])}


def recipe_scd2_diff_detector() -> dict[str, Any]:
    old = {"C1": "SILVER", "C2": "GOLD"}
    new = {"C1": "GOLD", "C2": "GOLD", "C3": "BRONZE"}
    changed = [k for k in new if k in old and old[k] != new[k]]
    inserted = [k for k in new if k not in old]
    return {"changed": changed, "inserted": inserted}


def recipe_surrogate_key_sha256() -> dict[str, Any]:
    import hashlib

    key = hashlib.sha256(b"ACC-1|2026-04-01").hexdigest()[:16]
    return {"surrogate_key": key}


def recipe_medallion_bronze_to_silver_clean() -> dict[str, Any]:
    bronze = [{"id": "1", "amt": "10.00"}, {"id": "1", "amt": "10.00"}, {"id": "2", "amt": "-1.00"}]
    seen: set[str] = set()
    silver = []
    for r in bronze:
        if r["id"] not in seen and Decimal(r["amt"]) > 0:
            seen.add(r["id"])
            silver.append(r)
    return {"silver_count": len(silver)}


def recipe_gold_daily_kpi_rollup() -> dict[str, Any]:
    df = pl.DataFrame({"day": ["2026-04-01", "2026-04-01"], "cents": [1000, 2500]})
    gold = df.group_by("day").agg(pl.len().alias("cnt"), pl.col("cents").sum().alias("vol"))
    return {"cnt": int(gold["cnt"][0]), "vol": int(gold["vol"][0])}


def recipe_outlier_zscore_flagging() -> dict[str, Any]:
    vals = [10.0, 11.0, 10.5, 10.2, 250.0]
    mean = sum(vals) / len(vals)
    outliers = [v for v in vals if v > mean * 2]
    return {"outliers": outliers}


def recipe_currency_minor_unit_scaling() -> dict[str, Any]:
    minor_units = {"USD": 2, "JPY": 0}
    scaled = {k: Decimal("1000") / (Decimal(10) ** v) for k, v in minor_units.items()}
    return {k: str(v) for k, v in scaled.items()}
