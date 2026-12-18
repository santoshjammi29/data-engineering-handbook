# Level 04 — Frontend Engineering with Python

> **Navigation:** [Curriculum Index](../README.md) · [Track Home](../../README.md) · [Level 05 →](../05_backend_engineering/README.md)

## Level Overview

Modern data and banking platforms require operational portals, reconciliation dashboards, governance consoles, and self-service analytics apps. Level 04 teaches Python engineers how to build maintainable, accessible, and secure web interfaces — from server-rendered Jinja2 + HTMX partials to interactive Streamlit/Dash analytical apps, reactive Python UI frameworks (Reflex, NiceGUI, Panel), and enterprise controls (RBAC, WCAG 2.2 AA accessibility, and audit trails).

```mermaid
flowchart TB
    A["01 Web Fundamentals<br/>Jinja2 + HTMX + Pyodide"] --> B["02 Streamlit & Dash<br/>Plotly + AG Grid"]
    B --> C["03 Reflex, NiceGUI &<br/>Panel<br/>Reactive State &<br/>Trade-offs"]
    C --> D["04 Enterprise UI<br/>RBAC + WCAG 2.2 AA +<br/>Audit"]
```

## Modules

| # | Module | Key Topics | Runnable Examples |
| :--- | :--- | :--- | :--- |
| 01 | [Web Fundamentals, Jinja2 & HTMX](01_web_fundamentals_jinja_htmx/README.md) | HTTP lifecycle, HTML/CSS/JS essentials, Jinja2 SSR, HTMX partials, Pyodide | [`examples.py`](01_web_fundamentals_jinja_htmx/web_fundamentals_jinja_htmx.py) |
| 02 | [Streamlit & Plotly Dash Apps](02_streamlit_and_dash_apps/README.md) | Financial calculator parity, CSV explorer, Plotly/Altair, AG Grid | [`examples.py`](02_streamlit_and_dash_apps/streamlit_and_dash_apps.py) |
| 03 | [Reflex, NiceGUI & Panel Comparison](03_reflex_nicegui_panel_comparison/README.md) | Reactive state, WebSocket delta updates, when to pick React/TypeScript | [`examples.py`](03_reflex_nicegui_panel_comparison/reflex_nicegui_panel_comparison.py) |
| 04 | [Enterprise UI: RBAC, Accessibility & Audit](04_enterprise_ui_rbac_a11y_audit/README.md) | Multi-page nav, forms/validation, server-side pagination, WS jobs, WCAG 2.2 AA, audit | [`examples.py`](04_enterprise_ui_rbac_a11y_audit/enterprise_ui_rbac_a11y_audit.py) |

## Verification

```bash
uv run pytest -q tests/test_curriculum_l4_l9.py -k "04_frontend_engineering"
```
