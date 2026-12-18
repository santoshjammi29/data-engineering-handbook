# 04.02 — Streamlit & Plotly Dash Applications

> **Navigation:** [Level 04](../README.md) · [← Web Fundamentals](../01_web_fundamentals_jinja_htmx/README.md) · [Next: Reflex, NiceGUI & Panel →](../03_reflex_nicegui_panel_comparison/README.md)

## Objectives
- Implement a shared `Decimal` financial calculation engine that drives both **Streamlit** and **Plotly Dash** UIs without duplicating business logic.
- Build a CSV explorer with schema profiling and filtering using `pandas` and `polars`.
- Generate interactive **Plotly** chart specifications and **AG Grid** column/pagination definitions.
- Compare Streamlit's top-to-bottom rerun execution model against Dash's explicit callback DAG.

## Architectural Principle: Thin UI, Pure Domain Core
Never embed interest, FX, or reconciliation math directly inside Streamlit `st.number_input` blocks or Dash `@callback` handlers. Keep financial logic in pure, unit-testable functions using `decimal.Decimal` and call them from either framework.

## Runnable Examples

```bash
uv run python curriculum/04_frontend_engineering/02_streamlit_and_dash_apps/streamlit_and_dash_apps.py
```

Functions in [`streamlit_and_dash_apps.py`](streamlit_and_dash_apps.py):
1. `example_shared_decimal_loan_calculator` — Computes exact monthly payment and total interest with `Decimal` + `ROUND_HALF_EVEN`.
2. `example_csv_explorer_profiler` — Parses CSV transaction data into `polars` and computes summary metrics for a UI explorer.
3. `example_plotly_cashflow_figure` — Builds a real `plotly.graph_objects.Figure` bar/line chart and validates serialized JSON traces.
4. `example_ag_grid_column_config` — Generates a typed AG Grid `columnDefs` + server-side row model configuration for financial ledgers.
5. `example_streamlit_vs_dash_tradeoffs` — Scores Streamlit vs Plotly Dash across concurrency, callback control, and enterprise deployment criteria.
