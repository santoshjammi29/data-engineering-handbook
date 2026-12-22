"""Tests verifying dbt Mesh producer-consumer contract invariants."""

from __future__ import annotations

from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parent.parent


def test_producer_declares_public_contract_and_versions() -> None:
    schema = (LAB_ROOT / "producer" / "models" / "marts" / "schema.yml").read_text(encoding="utf-8")
    assert "access: public" in schema
    assert "enforced: true" in schema
    assert "type: primary_key" in schema
    assert "deprecation_date:" in schema


def test_consumer_uses_explicit_cross_project_versioned_ref() -> None:
    sql = (LAB_ROOT / "consumer" / "models" / "marts" / "rpt_daily_revenue.sql").read_text(encoding="utf-8")
    assert "ref('sales_producer', 'fct_orders', v=1)" in sql


def test_producer_defaults_marts_to_private() -> None:
    project = (LAB_ROOT / "producer" / "dbt_project.yml").read_text(encoding="utf-8")
    assert "+access: private" in project
