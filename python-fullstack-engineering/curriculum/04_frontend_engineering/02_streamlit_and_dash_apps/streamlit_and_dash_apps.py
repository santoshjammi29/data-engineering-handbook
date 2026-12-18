"""Level 04, Module 02: Streamlit & Plotly Dash Applications."""

from __future__ import annotations

import io
from decimal import ROUND_HALF_EVEN, Decimal
from typing import Any

import plotly.graph_objects as go
import polars as pl


def example_shared_decimal_loan_calculator() -> dict[str, Decimal]:
    """Compute a fixed-rate loan schedule summary shared by Streamlit and Dash UIs."""
    principal = Decimal("250000.00")
    annual_rate = Decimal("0.048")  # 4.8% APR
    months = 360
    monthly_rate = annual_rate / Decimal("12")

    factor = (Decimal("1") + monthly_rate) ** months
    monthly_payment = (principal * monthly_rate * factor / (factor - Decimal("1"))).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_EVEN
    )
    total_paid = (monthly_payment * Decimal(months)).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_EVEN
    )
    total_interest = total_paid - principal

    result = {
        "principal": principal,
        "monthly_payment": monthly_payment,
        "total_paid": total_paid,
        "total_interest": total_interest,
    }
    assert result["monthly_payment"] == Decimal("1311.66")
    assert result["total_interest"] > Decimal("0")
    return result


def example_csv_explorer_profiler() -> dict[str, Any]:
    """Profile an uploaded CSV dataset in Polars for an interactive data explorer."""
    csv_payload = (
        "account_id,region,currency,amount_minor\n"
        "ACC-001,UK,GBP,150000\n"
        "ACC-002,EU,EUR,245000\n"
        "ACC-003,UK,GBP,98000\n"
        "ACC-004,US,USD,310000\n"
    )
    df = pl.read_csv(io.StringIO(csv_payload))
    by_region = (
        df.group_by("region")
        .agg(pl.len().alias("tx_count"), pl.col("amount_minor").sum().alias("total_minor"))
        .sort("region")
    )
    summary = {
        "row_count": df.height,
        "columns": df.columns,
        "null_counts": {col: int(df[col].null_count()) for col in df.columns},
        "by_region": by_region.to_dicts(),
    }
    assert summary["row_count"] == 4
    assert summary["null_counts"]["amount_minor"] == 0
    return summary


def example_plotly_cashflow_figure() -> dict[str, Any]:
    """Build a real Plotly Figure for daily inflows vs outflows."""
    days = ["2026-01-01", "2026-01-02", "2026-01-03"]
    inflows = [120_000, 145_000, 132_500]
    outflows = [95_000, 110_000, 128_000]

    fig = go.Figure()
    fig.add_trace(go.Bar(name="Inflow (GBP)", x=days, y=inflows))
    fig.add_trace(go.Bar(name="Outflow (GBP)", x=days, y=outflows))
    fig.update_layout(barmode="group", title="Daily Treasury Cashflow", template="plotly_white")

    spec = fig.to_dict()
    assert len(spec["data"]) == 2
    assert spec["layout"]["title"]["text"] == "Daily Treasury Cashflow"
    return {"trace_count": len(spec["data"]), "title": spec["layout"]["title"]["text"]}


def example_ag_grid_column_config() -> dict[str, Any]:
    """Build an AG Grid configuration with pinned IDs, currency formatting, and pagination."""
    grid_options = {
        "rowModelType": "infinite",
        "pagination": True,
        "paginationPageSize": 50,
        "columnDefs": [
            {"field": "tx_id", "headerName": "Transaction ID", "pinned": "left", "filter": "agTextColumnFilter"},
            {"field": "business_date", "headerName": "Business Date", "sortable": True},
            {"field": "currency", "headerName": "CCY", "width": 90},
            {"field": "amount_str", "headerName": "Amount", "type": "rightAligned", "sortable": True},
            {"field": "status", "headerName": "Status", "filter": "agSetColumnFilter"},
        ],
    }
    assert grid_options["paginationPageSize"] == 50
    assert grid_options["columnDefs"][0]["pinned"] == "left"
    return grid_options


def example_streamlit_vs_dash_tradeoffs() -> dict[str, dict[str, str]]:
    """Compare Streamlit and Plotly Dash architectural characteristics."""
    comparison = {
        "streamlit": {
            "execution_model": "top_to_bottom_script_rerun_with_fragments",
            "state_management": "st.session_state_per_websocket",
            "best_for": "rapid_internal_prototypes_and_data_apps",
            "multi_worker_scaling": "sticky_sessions_required",
        },
        "plotly_dash": {
            "execution_model": "explicit_reactive_callback_dag",
            "state_management": "stateless_http_callbacks_plus_dcc_store",
            "best_for": "high_concurrency_production_analytics_portals",
            "multi_worker_scaling": "horizontal_stateless_gunicorn_uvicorn",
        },
    }
    assert comparison["plotly_dash"]["multi_worker_scaling"].startswith("horizontal")
    return comparison


def run_all() -> dict[str, Any]:
    return {
        "shared_decimal_loan_calculator": example_shared_decimal_loan_calculator(),
        "csv_explorer_profiler": example_csv_explorer_profiler(),
        "plotly_cashflow_figure": example_plotly_cashflow_figure(),
        "ag_grid_column_config": example_ag_grid_column_config(),
        "streamlit_vs_dash_tradeoffs": example_streamlit_vs_dash_tradeoffs(),
    }


if __name__ == "__main__":
    results = run_all()
    print(f"Executed {len(results)} examples successfully.")
