"""Frontend & Data App Recipes (22 runnable Streamlit/Plotly/UI-state recipes)."""

from __future__ import annotations

import html
from decimal import ROUND_HALF_EVEN, Decimal
from typing import Any


def recipe_currency_kpi_formatter() -> dict[str, Any]:
    val = Decimal("1250450.50")
    return {"formatted": f"£{val:,.2f}"}


def recipe_delta_badge_color_rule() -> dict[str, Any]:
    delta = Decimal("-1.25")
    return {"badge": "red" if delta < 0 else "green", "label": f"{delta:+.2f}%"}


def recipe_pagination_slice_calculator() -> dict[str, Any]:
    total, page, page_size = 105, 2, 25
    start = (page - 1) * page_size
    end = min(start + page_size, total)
    return {"start": start, "end": end, "pages": (total + page_size - 1) // page_size}


def recipe_filter_deck_state_merge() -> dict[str, Any]:
    state = {"currency": "ALL", "status": "SETTLED"}
    updated = {**state, "currency": "GBP"}
    return {"updated": updated}


def recipe_table_column_sort_spec() -> dict[str, Any]:
    rows = [{"id": "B", "amt": 20}, {"id": "A", "amt": 50}]
    ordered = sorted(rows, key=lambda r: r["amt"], reverse=True)
    return {"top_id": ordered[0]["id"]}


def recipe_html_escape_xss_defense() -> dict[str, Any]:
    untrusted = "<script>alert('xss')</script>"
    safe = html.escape(untrusted, quote=True)
    return {"escaped": safe, "script_removed": "<script>" not in safe}


def recipe_plotly_line_series_spec() -> dict[str, Any]:
    spec = {"type": "scatter", "mode": "lines", "x": ["2026-01", "2026-02"], "y": [100.0, 125.0]}
    return {"points": len(spec["x"]), "mode": spec["mode"]}


def recipe_plotly_bar_currency_breakdown() -> dict[str, Any]:
    totals = {"EUR": 320.0, "GBP": 480.0, "USD": 210.0}
    spec = {"type": "bar", "x": list(totals.keys()), "y": list(totals.values())}
    return {"bars": len(spec["x"])}


def recipe_streamlit_cache_key_builder() -> dict[str, Any]:
    params = {"start": "2026-01-01", "end": "2026-01-31", "ccy": "EUR"}
    key = "|".join(f"{k}={params[k]}" for k in sorted(params))
    return {"cache_key": key}


def recipe_csv_download_buffer_builder() -> dict[str, Any]:
    rows = [{"id": "T1", "amt": "10.00"}, {"id": "T2", "amt": "20.00"}]
    csv_text = "id,amt\n" + "\n".join(f"{r['id']},{r['amt']}" for r in rows)
    return {"bytes": len(csv_text.encode("utf-8"))}


def recipe_form_validation_feedback_map() -> dict[str, Any]:
    errors: dict[str, str] = {}
    amount = Decimal("-5.00")
    if amount <= 0:
        errors["amount"] = "Amount must be greater than zero"
    return {"valid": not errors, "errors": errors}


def recipe_role_based_nav_visibility() -> dict[str, Any]:
    role = "ANALYST"
    nav = [item for item, roles in [("Overview", {"ANALYST", "ADMIN"}), ("Admin", {"ADMIN"})] if role in roles]
    return {"visible_tabs": nav}


def recipe_search_query_debounce_filter() -> dict[str, Any]:
    query = "reconcil"
    items = ["Ledger Reconciliation", "FX Settlement", "AML Screening"]
    hits = [i for i in items if query.lower() in i.lower()]
    return {"hits": hits}


def recipe_wcag_contrast_ratio_check() -> dict[str, Any]:
    # Relative luminance ratio between #ffffff (1.0) and #1e293b (~0.021)
    ratio = (1.0 + 0.05) / (0.021 + 0.05)
    return {"ratio": round(ratio, 2), "passes_aa": ratio >= 4.5}


def recipe_theme_token_resolver() -> dict[str, Any]:
    themes = {"dark": {"bg": "#0f172a", "fg": "#f8fafc"}, "light": {"bg": "#ffffff", "fg": "#0f172a"}}
    return {"active": themes["dark"]}


def recipe_empty_state_guard() -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    return {"show_empty_state": len(rows) == 0, "message": "No transactions match the selected filters."}


def recipe_date_range_preset_resolver() -> dict[str, Any]:
    presets = {"7D": 7, "30D": 30, "90D": 90}
    return {"days": presets["30D"]}


def recipe_kpi_sparkline_normalization() -> dict[str, Any]:
    vals = [10, 20, 30]
    lo, hi = min(vals), max(vals)
    norm = [round((v - lo) / (hi - lo), 2) for v in vals]
    return {"normalized": norm}


def recipe_export_filename_sanitizer() -> dict[str, Any]:
    raw = "Q1 / Risk Report: 2026!.csv"
    clean = "".join(c if c.isalnum() or c in {"-", "_", "."} else "_" for c in raw)
    return {"filename": clean}


def recipe_approval_queue_badge_counts() -> dict[str, Any]:
    queue = [{"status": "PENDING"}, {"status": "PENDING"}, {"status": "APPROVED"}]
    pending = sum(1 for item in queue if item["status"] == "PENDING")
    return {"pending_badge": pending}


def recipe_percentage_share_formatter() -> dict[str, Any]:
    part, total = Decimal("37"), Decimal("200")
    pct = (part / total * Decimal("100")).quantize(Decimal("0.1"), rounding=ROUND_HALF_EVEN)
    return {"share": f"{pct}%"}


def recipe_toast_notification_payload() -> dict[str, Any]:
    return {"level": "success", "title": "Export Ready", "dismiss_ms": 4000}
