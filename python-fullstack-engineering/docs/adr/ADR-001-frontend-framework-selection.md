# ADR-001: Frontend Framework Selection for the Banking Control Centre

- **Status:** Accepted
- **Date:** 2026-04-01
- **Deciders:** Principal Data Platform Architect, Staff Full-Stack Python Engineer, Banking Operations Lead
- **Related:** [ADR-002](ADR-002-modular-monolith-first.md), [Engineering Comparisons](../comparisons/README.md)

## Context

The flagship **Banking Data Engineering & Intelligence Platform** requires an interactive operational control centre for internal data engineers, risk analysts, reconciliation operators, and compliance auditors. Key workflows include:
- Viewing real-time pipeline health, DQ gate outcomes, and reconciliation break queues.
- Submitting maker-checker approvals and investigating fraud/AML alerts.
- Running read-only DuckDB/Polars ad-hoc queries and rendering Plotly time-series/distribution charts.
- Maintaining a **Python-first** codebase so data engineers can ship internal tools without maintaining a separate Node.js/Webpack/TypeScript build chain.

## Options Considered

| Framework | Strengths | Weaknesses | Fit for Internal Banking Ops |
| :--- | :--- | :--- | :--- |
| **Streamlit** | Fastest Python-native iteration; rich data tables, Plotly/Altair integration, zero JS build pipeline, native Databricks Apps / Azure Container Apps deployment. | Script-rerun execution model requires disciplined `st.session_state` and `@st.cache_data` usage; not suited for complex custom DOM animations or 10k+ concurrent public consumers. | **Best fit** for internal ops control centre and data-team velocity. |
| **Plotly Dash** | Mature enterprise callback graph, fine-grained component updates, strong financial charting ecosystem. | More boilerplate for multi-page CRUD workflows and state synchronization; heavier callback graph debugging. | Strong runner-up for chart-heavy risk desks. |
| **Reflex** | Compiles Python state/UI to Next.js/React; good for richer custom layouts. | Adds Node.js compilation toolchain, WebSocket state overhead, and steeper upgrade risk. | Viable when custom SPA layout is mandatory without writing TS. |
| **NiceGUI** | FastAPI + Vue/Quasar native integration, clean async event handling. | Smaller enterprise ecosystem and fewer banking/analytics turnkey widgets than Streamlit/Dash. | Good for lightweight async admin panels. |
| **React + TypeScript (Next.js)** | Unmatched UX fidelity, WCAG 2.2 AA fine-grained control, edge caching, SEO, and 100k+ concurrent consumer scale. | Requires dedicated frontend engineers, dual-language CI/CD, API client codegen, and higher maintenance cost for internal tools. | **Required** for customer-facing banking portals; overkill for internal data ops MVP. |

## Decision

Select **Streamlit** as the primary frontend framework for the flagship **Banking Control Centre** (`flagship-platform/apps/frontend/`), communicating exclusively with the FastAPI backend (`flagship-platform/apps/api/`) over authenticated HTTPX calls rather than querying the OLTP database directly.

### Explicit Migration Threshold to React / TypeScript

Migrate a surface from Streamlit to **React + TypeScript** when **any** of the following thresholds is crossed:
1. **External Exposure:** The UI serves retail/corporate banking customers or external regulators on the public internet.
2. **Concurrency:** Sustained concurrent active sessions exceed **250–500 users** per replica or require sub-100ms client-side interactive latency (e.g., high-frequency trading blotters).
3. **Accessibility & Branding:** Strict public WCAG 2.2 AA / AAA custom keyboard navigation, complex offline/PWA support, or pixel-exact design-system parity is legally mandated.
4. **State Complexity:** Multi-pane collaborative editing or deeply nested optimistic UI mutations outgrow server-rerun state semantics.

## Consequences

- **Positive:** Single-language Python stack (`uv`, `ruff`, `mypy`, `pytest`); data engineers can add new operational views in hours; clean API-first boundary means migrating the UI later requires zero backend rewrite.
- **Negative:** Must enforce strict caching (`@st.cache_data(ttl=...)`), pagination on large tables, and zero direct DB credentials in the UI tier.
- **Mitigation:** All business logic, RBAC, maker-checker enforcement, and audit logging live strictly in FastAPI services — the Streamlit UI is an untrusted presentation client.
