"""Stdlib + sqlite3 validator for VertiPaq compression, DAX grain/TREATAS, and query folding."""

from __future__ import annotations

import math
import sqlite3


def estimate_vertipaq_column_bytes(
    row_count: int,
    distinct_values: int,
    avg_string_bytes: int = 0,
    rle_runs: int | None = None,
) -> dict[str, int | str]:
    """Model VertiPaq Dictionary + Bit-Packing + RLE memory footprint in bytes."""
    if row_count <= 0 or distinct_values <= 0:
        raise ValueError("row_count and distinct_values must be positive")
    if distinct_values > row_count:
        raise ValueError("distinct_values cannot exceed row_count")

    bits_per_id = max(1, math.ceil(math.log2(distinct_values)))
    # Numeric/key columns use value/hash dictionary overhead (~8 bytes/entry); strings store payload + pointer.
    entry_bytes = (avg_string_bytes + 16) if avg_string_bytes > 0 else 8
    dictionary_bytes = distinct_values * entry_bytes

    effective_runs = row_count if rle_runs is None else min(row_count, max(1, rle_runs))
    # RLE compresses consecutive identical sorted runs into (value_id, run_length) pairs (~8 bytes/run).
    if rle_runs is not None and effective_runs * 64 < row_count * bits_per_id:
        data_bytes = effective_runs * 8
        encoding = "RLE"
    else:
        data_bytes = math.ceil((row_count * bits_per_id) / 8)
        encoding = "BIT_PACKED"

    total_bytes = dictionary_bytes + data_bytes
    return {
        "row_count": row_count,
        "distinct_values": distinct_values,
        "bits_per_id": bits_per_id,
        "dictionary_bytes": dictionary_bytes,
        "data_bytes": data_bytes,
        "total_bytes": total_bytes,
        "encoding": encoding,
    }


def verify_dax_grain_and_treatas() -> dict[str, float | int]:
    """Verify exact-grain fee aggregation, DIVIDE zero safety, and virtual TREATAS budget variance."""
    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()
    cur.executescript(
        """
        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY,
            month_key TEXT NOT NULL,
            currency TEXT NOT NULL,
            header_fee REAL NOT NULL
        );
        CREATE TABLE order_lines (
            line_id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            line_amount REAL NOT NULL
        );
        CREATE TABLE budget_targets (
            month_key TEXT NOT NULL,
            currency TEXT NOT NULL,
            budget_amount REAL NOT NULL
        );

        INSERT INTO orders (order_id, month_key, currency, header_fee) VALUES
            (1, '2026-01', 'EUR', 12.0),
            (2, '2026-01', 'EUR', 8.0);

        -- Order 1 has 3 lines, Order 2 has 2 lines -> naive join repeats header_fee (12*3 + 8*2 = 52? wait: 2 lines each -> 40)
        INSERT INTO order_lines (line_id, order_id, line_amount) VALUES
            (101, 1, 100.0),
            (102, 1, 150.0),
            (201, 2, 200.0),
            (202, 2, 50.0);

        INSERT INTO budget_targets (month_key, currency, budget_amount) VALUES
            ('2026-01', 'EUR', 450.0),
            ('2026-02', 'EUR', 600.0);
        """
    )

    naive_fee_sum = cur.execute(
        "SELECT SUM(o.header_fee) FROM orders o JOIN order_lines l ON o.order_id = l.order_id"
    ).fetchone()[0]

    exact_grain_fee_sum = cur.execute(
        """
        SELECT SUM(order_fee) FROM (
            SELECT o.order_id, MAX(o.header_fee) AS order_fee
            FROM orders o
            JOIN order_lines l ON o.order_id = l.order_id
            GROUP BY o.order_id
        )
        """
    ).fetchone()[0]

    # Virtual TREATAS equivalent: project active (month_key, currency) grain onto disconnected budget_targets
    treatas_budget_jan = cur.execute(
        """
        WITH active_grain AS (
            SELECT DISTINCT month_key, currency FROM orders
        ),
        actuals AS (
            SELECT o.month_key, o.currency, SUM(l.line_amount) AS actual_amount
            FROM orders o
            JOIN order_lines l ON o.order_id = l.order_id
            GROUP BY o.month_key, o.currency
        )
        SELECT a.actual_amount, b.budget_amount, a.actual_amount - b.budget_amount AS variance
        FROM actuals a
        JOIN active_grain g ON a.month_key = g.month_key AND a.currency = g.currency
        JOIN budget_targets b ON b.month_key = g.month_key AND b.currency = g.currency
        """
    ).fetchone()

    conn.close()

    def dax_divide(numerator: float, denominator: float, alternate: float = 0.0) -> float:
        return alternate if denominator == 0 else numerator / denominator

    actual_amount, budget_amount, variance = treatas_budget_jan
    return {
        "naive_fee_sum": naive_fee_sum,
        "exact_grain_fee_sum": exact_grain_fee_sum,
        "actual_amount": actual_amount,
        "budget_amount": budget_amount,
        "treatas_variance": variance,
        "safe_divide_zero": dax_divide(actual_amount, 0.0, 0.0),
        "safe_divide_ratio": round(dax_divide(actual_amount, budget_amount, 0.0), 4),
    }


def check_query_folding_order(steps: list[tuple[str, bool]]) -> dict[str, object]:
    """Verify RangeStart/RangeEnd incremental filters precede any non-foldable M step."""
    if not steps:
        raise ValueError("steps must not be empty")

    first_non_foldable_idx: int | None = None
    range_filter_indices: list[int] = []

    for idx, (step_name, foldable) in enumerate(steps):
        if not foldable and first_non_foldable_idx is None:
            first_non_foldable_idx = idx
        lower = step_name.lower()
        if "rangestart" in lower or "rangeend" in lower or "incremental" in lower:
            range_filter_indices.append(idx)

    if not range_filter_indices:
        return {
            "folded": False,
            "reason": "Missing RangeStart/RangeEnd incremental filter step",
            "first_non_foldable_idx": first_non_foldable_idx,
        }

    broken = [
        steps[idx][0]
        for idx in range_filter_indices
        if first_non_foldable_idx is not None and idx > first_non_foldable_idx
    ]
    return {
        "folded": len(broken) == 0,
        "reason": "OK" if not broken else f"Incremental filter placed after non-foldable step: {broken}",
        "first_non_foldable_idx": first_non_foldable_idx,
    }


def main() -> int:
    guid_col = estimate_vertipaq_column_bytes(
        row_count=10_000_000,
        distinct_values=10_000_000,
        avg_string_bytes=36,
    )
    date_key_col = estimate_vertipaq_column_bytes(
        row_count=10_000_000,
        distinct_values=1_825,
        avg_string_bytes=0,
        rle_runs=1_825,
    )
    assert guid_col["total_bytes"] > date_key_col["total_bytes"] * 1_000

    dax = verify_dax_grain_and_treatas()
    assert dax["naive_fee_sum"] == 40.0
    assert dax["exact_grain_fee_sum"] == 20.0
    assert dax["treatas_variance"] == 50.0
    assert dax["safe_divide_zero"] == 0.0

    good_folding = check_query_folding_order(
        [
            ("SourceSql", True),
            ("FilterRangeStartRangeEnd", True),
            ("ProjectColumns", True),
            ("PythonRegexCleanup", False),
        ]
    )
    assert good_folding["folded"] is True

    broken_folding = check_query_folding_order(
        [
            ("SourceSql", True),
            ("PythonRegexCleanup", False),
            ("FilterRangeStartRangeEnd", True),
        ]
    )
    assert broken_folding["folded"] is False

    print("✓ Power BI VertiPaq compression, DAX grain/TREATAS & query folding checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
