# 04.01 — Web Fundamentals, Jinja2 SSR, HTMX & Pyodide

> **Navigation:** [Level 04](../README.md) · [Next: Streamlit & Dash →](../02_streamlit_and_dash_apps/README.md)

## Objectives
- Trace the HTTP request/response lifecycle, content negotiation, and security headers (`CSP`, `X-Content-Type-Options`, `Strict-Transport-Security`).
- Render XSS-safe server-side HTML templates with **Jinja2** autoescaping and `Decimal` currency formatting.
- Build zero-build-step interactive workflows using **HTMX** partial HTML swaps (`hx-get`, `hx-target`, `hx-swap`, `HX-Trigger`).
- Understand when **Pyodide** (CPython in WebAssembly) fits browser-side computation versus when server execution is mandatory.

## Key Engineering Rules
1. Always enable Jinja2 `autoescape=True` for HTML/XML templates to neutralize reflected and stored XSS.
2. Separate business formatting (`Decimal` quantized with `ROUND_HALF_EVEN`) from template presentation.
3. Prefer HTMX server partials over heavy SPA bundles for internal banking operations portals where server-side RBAC is authoritative.
4. Never trust client-side Pyodide execution for authorization, PII decryption, or ledger mutations.

## Runnable Examples

Run directly:
```bash
uv run python curriculum/04_frontend_engineering/01_web_fundamentals_jinja_htmx/web_fundamentals_jinja_htmx.py
```

Functions in [`web_fundamentals_jinja_htmx.py`](web_fundamentals_jinja_htmx.py):
1. `example_http_security_headers` — Builds hardened HTTP response headers and validates CSP directives.
2. `example_jinja2_ssr_ledger_table` — Renders an autoescaped Jinja2 SSR banking ledger table with `Decimal` formatting.
3. `example_jinja2_xss_autoescape_defense` — Demonstrates automatic HTML entity escaping against script injection payloads.
4. `example_htmx_partial_swap_response` — Generates an HTMX partial fragment with `HX-Trigger` and out-of-band summary updates.
5. `example_pyodide_vs_server_decision` — Evaluates workload suitability for Pyodide (WASM) vs server-side Python execution.
