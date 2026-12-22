"""Stdlib-only dbt Mesh invariant checker for producer/consumer contracts."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main() -> int:
    producer_schema = (ROOT / "producer" / "models" / "marts" / "schema.yml").read_text(encoding="utf-8")
    consumer_sql = (ROOT / "consumer" / "models" / "marts" / "rpt_daily_revenue.sql").read_text(encoding="utf-8")
    consumer_schema = (ROOT / "consumer" / "models" / "marts" / "schema.yml").read_text(encoding="utf-8")

    assert "access: public" in producer_schema, "Producer model must declare access: public"
    assert "enforced: true" in producer_schema, "Producer contract must be enforced"
    assert "type: primary_key" in producer_schema, "Producer must enforce primary_key grain"
    assert "versions:" in producer_schema and "deprecation_date:" in producer_schema, (
        "Producer must version public contracts with a deprecation date"
    )
    assert "ref('sales_producer', 'fct_orders', v=1)" in consumer_sql, (
        "Consumer must reference explicit producer project and version"
    )
    assert "enforced: true" in consumer_schema, "Consumer mart contract must be enforced"

    print("✓ dbt Mesh producer–consumer contract checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
