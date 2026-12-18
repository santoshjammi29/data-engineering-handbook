# 04.03 — Reflex, NiceGUI & Panel Comparison

> **Navigation:** [Level 04](../README.md) · [← Streamlit & Dash](../02_streamlit_and_dash_apps/README.md) · [Next: Enterprise UI →](../04_enterprise_ui_rbac_a11y_audit/README.md)

## Objectives
- Compare **Reflex** (compiled React/Next.js frontend + FastAPI WebSocket backend), **NiceGUI** (FastAPI + Vue/Quasar over Socket.IO), and **Panel** (HoloViz/Bokeh reactive server).
- Understand reactive state stores, derived/computed signals, and server-push UI delta patches.
- Apply an objective decision framework for when to stay in Python UI frameworks versus choosing **React / Next.js + TypeScript**.

## Decision Heuristic: Python UI vs React/TypeScript
- Choose **Reflex / NiceGUI / Panel / Streamlit** for internal data ops consoles, ML/analytics workbenches, and small Python-only teams.
- Choose **React / Next.js + TypeScript** for public customer-facing banking apps, strict design systems, offline/PWA support, edge CDN caching, or sub-50ms client-side interactions.

## Runnable Examples

```bash
uv run python curriculum/04_frontend_engineering/03_reflex_nicegui_panel_comparison/reflex_nicegui_panel_comparison.py
```

Functions in [`reflex_nicegui_panel_comparison.py`](reflex_nicegui_panel_comparison.py):
1. `example_reactive_state_store` — Simulates a Reflex/NiceGUI-style reactive state container with immutable change logs.
2. `example_computed_signal_dependency_graph` — Implements Panel/Param-style derived computed properties that auto-invalidate on upstream mutation.
3. `example_websocket_delta_patch` — Computes minimal JSON Patch deltas sent over WebSockets between server state snapshots.
4. `example_component_tree_serialization` — Serializes a typed UI component tree (similar to Reflex VDOM compilation).
5. `example_framework_selection_matrix` — Scores Reflex, NiceGUI, Panel, and React/TypeScript against concrete project constraints.
