"""
Project 3: Automated Dual-Run Parity & Cutover Wave Verification Engine
=======================================================================
Production Guardrails:
  1. Distinguishes **missing rows** (`LEGACY_ONLY`, `LAKEHOUSE_ONLY`) and
     **NULL-vs-zero** discrepancies from true numeric matches (naive
     `COALESCE(leg, 0) - COALESCE(lkh, 0)` silently hides missing rows whose
     metric value is `0`!).
  2. Supports both Spark DataFrame reconciliation (terabyte-scale cutovers) and
     pure-Python wave gate evaluation (fast CI/CD pre-flight tests).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F


@dataclass(frozen=True)
class ParityCheckSummary:
    """Structured cutover gate verdict for a single table."""

    table_name: str
    legacy_count: int
    lakehouse_count: int
    missing_in_lakehouse: int
    extra_in_lakehouse: int
    metric_variance_rows: int
    passed: bool


def evaluate_row_parity(
    legacy_val: float | None,
    lakehouse_val: float | None,
    *,
    present_in_legacy: bool = True,
    present_in_lakehouse: bool = True,
    tolerance: float = 0.0001,
) -> tuple[bool, str]:
    """Compare a single legacy vs lakehouse metric value with NULL & presence safety.

    Returns `(has_variance, reason)` where `has_variance=True` flags a parity failure.
    """
    if present_in_legacy and not present_in_lakehouse:
        return True, "MISSING_IN_LAKEHOUSE"
    if present_in_lakehouse and not present_in_legacy:
        return True, "EXTRA_IN_LAKEHOUSE"
    if legacy_val is None and lakehouse_val is None:
        return False, "EXACT_NULL_MATCH"
    if (legacy_val is None) != (lakehouse_val is None):
        return True, "NULL_VS_VALUE_MISMATCH"
    assert legacy_val is not None and lakehouse_val is not None
    if abs(legacy_val - lakehouse_val) > tolerance:
        return True, "NUMERIC_VARIANCE"
    return False, "MATCH"


def evaluate_cutover_wave_gate(
    tables_in_wave: list[dict[str, Any]],
    tolerance: float = 0.0001,
) -> tuple[bool, list[str]]:
    """Evaluate wave-level cutover readiness; any drifted table blocks the wave."""
    failed_tables: list[str] = []
    for tbl in tables_in_wave:
        count_mismatch = tbl["legacy_count"] != tbl["lakehouse_count"]
        variance_exceeded = abs(tbl.get("sum_variance", 0.0)) > tolerance
        missing_rows = tbl.get("missing_in_lakehouse", 0) > 0 or tbl.get("extra_in_lakehouse", 0) > 0
        if count_mismatch or variance_exceeded or missing_rows:
            failed_tables.append(tbl["table"])
    return len(failed_tables) == 0, failed_tables


def reconcile_outputs(
    spark: SparkSession,
    legacy_table: str,
    lakehouse_table: str,
    join_keys: list[str],
    metric_columns: list[str],
    tolerance: float = 0.0001,
) -> DataFrame:
    """Reconcile legacy warehouse vs Lakehouse table at row & metric granularity.

    Detects:
      - `LEGACY_ONLY` rows (dropped during migration)
      - `LAKEHOUSE_ONLY` rows (spurious/duplicated rows)
      - `NULL` vs non-`NULL` metric mismatches (including `NULL` vs `0.0`)
      - Absolute numeric differences exceeding `tolerance`
    """
    df_legacy = spark.table(legacy_table).withColumn("_in_legacy", F.lit(True))
    df_lakehouse = spark.table(lakehouse_table).withColumn("_in_lakehouse", F.lit(True))

    joined = df_legacy.alias("leg").join(
        df_lakehouse.alias("lkh"),
        on=join_keys,
        how="full_outer",
    )

    presence_col = (
        F.when(F.col("leg._in_legacy").isNotNull() & F.col("lkh._in_lakehouse").isNull(), F.lit("LEGACY_ONLY"))
        .when(F.col("leg._in_legacy").isNull() & F.col("lkh._in_lakehouse").isNotNull(), F.lit("LAKEHOUSE_ONLY"))
        .otherwise(F.lit("BOTH"))
        .alias("_row_presence")
    )

    diff_exprs = []
    variance_flag_names: list[str] = []
    for col_name in metric_columns:
        leg_c = F.col(f"leg.{col_name}")
        lkh_c = F.col(f"lkh.{col_name}")
        has_var = (
            (leg_c.isNull() != lkh_c.isNull())
            | (
                leg_c.isNotNull()
                & lkh_c.isNotNull()
                & (F.abs(leg_c - lkh_c) > F.lit(tolerance))
            )
        )
        flag_name = f"{col_name}_has_variance"
        diff_exprs.append(has_var.alias(flag_name))
        variance_flag_names.append(flag_name)

    reconciliation_results = joined.select(*join_keys, presence_col, *diff_exprs)

    any_metric_variance = F.lit(False)
    for flag_name in variance_flag_names:
        any_metric_variance = any_metric_variance | F.col(flag_name)

    return reconciliation_results.filter(
        (F.col("_row_presence") != "BOTH") | any_metric_variance
    )
