"""Level 04, Module 01: Web Fundamentals, Jinja2 SSR, HTMX & Pyodide."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_EVEN, Decimal
from typing import Any

from jinja2 import Environment, select_autoescape


@dataclass(frozen=True)
class LedgerRow:
    tx_id: str
    counterparty: str
    currency: str
    amount: Decimal
    status: str


def _format_money(value: Decimal, currency: str = "GBP") -> str:
    quantized = value.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
    return f"{currency} {quantized:,.2f}"


def example_http_security_headers() -> dict[str, str]:
    """Construct baseline HTTP security headers for a server-rendered banking portal."""
    headers = {
        "Content-Type": "text/html; charset=utf-8",
        "Content-Security-Policy": (
            "default-src 'self'; script-src 'self'; style-src 'self'; "
            "frame-ancestors 'none'; base-uri 'self'"
        ),
        "Strict-Transport-Security": "max-age=63072000; includeSubDomains; preload",
        "X-Content-Type-Options": "nosniff",
        "Referrer-Policy": "strict-origin-when-cross-origin",
        "Cache-Control": "no-store",
    }
    assert "frame-ancestors 'none'" in headers["Content-Security-Policy"]
    assert headers["X-Content-Type-Options"] == "nosniff"
    return headers


def example_jinja2_ssr_ledger_table() -> str:
    """Render an autoescaped Jinja2 SSR table using Decimal precision."""
    env = Environment(autoescape=select_autoescape(["html", "xml"]))
    env.filters["money"] = _format_money
    template = env.from_string(
        """<table aria-label="Settlement Ledger">
  <thead><tr><th>TX</th><th>Counterparty</th><th>Amount</th><th>Status</th></tr></thead>
  <tbody>
  {% for row in rows -%}
    <tr><td>{{ row.tx_id }}</td><td>{{ row.counterparty }}</td><td>{{ row.amount | money(row.currency) }}</td><td>{{ row.status }}</td></tr>
  {% endfor -%}
  </tbody>
</table>"""
    )
    rows = [
        LedgerRow("TX-1001", "Clearing House A", "GBP", Decimal("12500.505"), "SETTLED"),
        LedgerRow("TX-1002", "Treasury Desk B", "GBP", Decimal("840.124"), "PENDING"),
    ]
    html = template.render(rows=rows)
    assert "GBP 12,500.50" in html  # ROUND_HALF_EVEN on .505 -> .50
    assert "GBP 840.12" in html
    return html


def example_jinja2_xss_autoescape_defense() -> str:
    """Verify Jinja2 autoescaping neutralizes untrusted script tags."""
    env = Environment(autoescape=select_autoescape(["html", "xml"]))
    template = env.from_string("<p>Beneficiary: {{ name }}</p>")
    malicious = '<script>alert("xss")</script>Acme Ltd'
    rendered = template.render(name=malicious)
    assert "<script>" not in rendered
    assert "&lt;script&gt;" in rendered
    return rendered


def example_htmx_partial_swap_response() -> dict[str, Any]:
    """Produce an HTMX partial HTML fragment with HX-Trigger header for toast notifications."""
    env = Environment(autoescape=select_autoescape(["html", "xml"]))
    env.filters["money"] = _format_money
    fragment_tpl = env.from_string(
        """<tr id="row-{{ row.tx_id }}" hx-swap-oob="false">
  <td>{{ row.tx_id }}</td><td>{{ row.amount | money(row.currency) }}</td><td>APPROVED</td>
</tr>
<span id="pending-count" hx-swap-oob="true">{{ pending_remaining }}</span>"""
    )
    row = LedgerRow("TX-1002", "Treasury Desk B", "GBP", Decimal("840.12"), "APPROVED")
    body = fragment_tpl.render(row=row, pending_remaining=3)
    response = {
        "status_code": 200,
        "headers": {
            "Content-Type": "text/html; charset=utf-8",
            "HX-Trigger": '{"toast": {"level": "success", "message": "TX-1002 approved"}}',
        },
        "body": body,
    }
    assert 'hx-swap-oob="true"' in response["body"]
    assert "HX-Trigger" in response["headers"]
    return response


def example_pyodide_vs_server_decision() -> dict[str, str]:
    """Classify UI workloads between browser-side Pyodide (WASM) and server-side Python."""
    workloads = [
        {"name": "offline_mortgage_amortization", "needs_secrets": False, "dataset_mb": 1},
        {"name": "customer_pii_kyc_lookup", "needs_secrets": True, "dataset_mb": 2},
        {"name": "multi_gb_parquet_reconciliation", "needs_secrets": False, "dataset_mb": 2500},
        {"name": "interactive_regex_tester", "needs_secrets": False, "dataset_mb": 0},
    ]
    decisions: dict[str, str] = {}
    for item in workloads:
        if item["needs_secrets"] or item["dataset_mb"] > 50:
            decisions[str(item["name"])] = "server_python"
        else:
            decisions[str(item["name"])] = "pyodide_wasm"
    assert decisions["offline_mortgage_amortization"] == "pyodide_wasm"
    assert decisions["customer_pii_kyc_lookup"] == "server_python"
    assert decisions["multi_gb_parquet_reconciliation"] == "server_python"
    return decisions


def run_all() -> dict[str, Any]:
    return {
        "http_security_headers": example_http_security_headers(),
        "jinja2_ssr_ledger_table": example_jinja2_ssr_ledger_table(),
        "jinja2_xss_autoescape_defense": example_jinja2_xss_autoescape_defense(),
        "htmx_partial_swap_response": example_htmx_partial_swap_response(),
        "pyodide_vs_server_decision": example_pyodide_vs_server_decision(),
    }


if __name__ == "__main__":
    results = run_all()
    print(f"Executed {len(results)} examples successfully.")
