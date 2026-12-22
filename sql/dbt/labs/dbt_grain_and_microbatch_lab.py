"""Runnable dbt & Analytics Lab: Exact-Grain Aggregation & Microbatch Idempotency.

Run: python3 sql/dbt/labs/dbt_grain_and_microbatch_lab.py
"""
from __future__ import annotations

import sqlite3


def main() -> None:
    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()
    cur.executescript(
        """
        CREATE TABLE orders (order_id INT PRIMARY KEY, fee INT NOT NULL);
        CREATE TABLE order_lines (line_id INT PRIMARY KEY, order_id INT NOT NULL, amount INT NOT NULL);
        INSERT INTO orders VALUES (1, 10), (2, 10);
        INSERT INTO order_lines VALUES (101, 1, 50), (102, 1, 50), (103, 1, 50), (104, 2, 100);
        """
    )

    naive_fee = cur.execute(
        "SELECT SUM(o.fee) FROM orders o JOIN order_lines l ON o.order_id = l.order_id"
    ).fetchone()[0]
    assert naive_fee == 40, f"Fan-out join inflates fee to {naive_fee}"

    exact_grain_fee = cur.execute(
        """
        WITH line_orders AS (SELECT DISTINCT order_id FROM order_lines)
        SELECT SUM(o.fee) FROM orders o JOIN line_orders lo ON o.order_id = lo.order_id
        """
    ).fetchone()[0]
    assert exact_grain_fee == 20, f"Expected exact-grain fee 20, got {exact_grain_fee}"

    # Verify microbatch idempotent overwrite across duplicate batch replay
    cur.execute("CREATE TABLE mart_daily (dt TEXT PRIMARY KEY, revenue INT NOT NULL)")
    batches = [("2026-12-01", 500), ("2026-12-01", 500), ("2026-12-02", 750)]
    for dt, rev in batches:
        cur.execute(
            "INSERT INTO mart_daily (dt, revenue) VALUES (?, ?) "
            "ON CONFLICT(dt) DO UPDATE SET revenue = excluded.revenue",
            (dt, rev),
        )
    rows = cur.execute("SELECT dt, revenue FROM mart_daily ORDER BY dt").fetchall()
    assert rows == [("2026-12-01", 500), ("2026-12-02", 750)]
    print("PASS: dbt_grain_and_microbatch_lab verified (fan-out 40 -> exact 20, microbatch idempotent).")


if __name__ == "__main__":
    main()
