"""Level 04, Module 04: Enterprise UI — RBAC, Accessibility (WCAG 2.2 AA) & Audit Trails."""

from __future__ import annotations

import base64
import hashlib
import json
from datetime import UTC, datetime
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, Field, ValidationError


class TransferForm(BaseModel):
    source_account: str = Field(pattern=r"^ACC-\d{6}$")
    beneficiary_account: str = Field(pattern=r"^ACC-\d{6}$")
    currency: str = Field(pattern=r"^(GBP|EUR|USD)$")
    amount: Decimal = Field(gt=Decimal("0.00"), le=Decimal("1000000.00"))
    reference: str = Field(min_length=3, max_length=64)


def example_rbac_navigation_guard() -> dict[str, list[str]]:
    """Filter multi-page portal routes based on RBAC roles."""
    routes = [
        {"path": "/dashboard", "roles": {"viewer", "analyst", "approver", "admin"}},
        {"path": "/reconciliation", "roles": {"analyst", "approver", "admin"}},
        {"path": "/approvals", "roles": {"approver", "admin"}},
        {"path": "/iam-policies", "roles": {"admin"}},
    ]
    visible_for_analyst = [r["path"] for r in routes if "analyst" in r["roles"]]
    visible_for_admin = [r["path"] for r in routes if "admin" in r["roles"]]
    assert visible_for_analyst == ["/dashboard", "/reconciliation"]
    assert "/iam-policies" in visible_for_admin
    return {"analyst": visible_for_analyst, "admin": visible_for_admin}


def example_pydantic_form_validation() -> dict[str, Any]:
    """Validate a financial UI form and format accessible field-level errors."""
    valid = TransferForm(
        source_account="ACC-100001",
        beneficiary_account="ACC-200002",
        currency="GBP",
        amount=Decimal("2500.50"),
        reference="INV-2026-041",
    )
    field_errors: dict[str, str] = {}
    try:
        TransferForm(
            source_account="BAD",
            beneficiary_account="ACC-200002",
            currency="BTC",
            amount=Decimal("-10.00"),
            reference="x",
        )
    except ValidationError as exc:
        for err in exc.errors():
            field_name = str(err["loc"][0])
            field_errors[field_name] = err["msg"]

    assert valid.amount == Decimal("2500.50")
    assert {"source_account", "currency", "amount", "reference"} <= set(field_errors)
    return {"valid_amount": valid.amount, "error_fields": sorted(field_errors)}


def example_server_side_cursor_pagination() -> dict[str, Any]:
    """Implement deterministic server-side cursor pagination over sorted records."""
    records = [{"id": i, "tx_ref": f"TX-{i:05d}"} for i in range(1, 26)]
    page_size = 10

    def fetch_page(cursor: str | None) -> dict[str, Any]:
        after_id = int(base64.urlsafe_b64decode(cursor.encode()).decode()) if cursor else 0
        window = [r for r in records if r["id"] > after_id][:page_size]
        next_cursor = (
            base64.urlsafe_b64encode(str(window[-1]["id"]).encode()).decode()
            if len(window) == page_size and window[-1]["id"] < records[-1]["id"]
            else None
        )
        return {"items": window, "next_cursor": next_cursor}

    page1 = fetch_page(None)
    page2 = fetch_page(page1["next_cursor"])
    page3 = fetch_page(page2["next_cursor"])
    assert len(page1["items"]) == 10
    assert len(page2["items"]) == 10
    assert len(page3["items"]) == 5
    assert page3["next_cursor"] is None
    return {"page1_first": page1["items"][0]["tx_ref"], "page3_count": len(page3["items"])}


def example_websocket_job_status_tracker() -> list[dict[str, Any]]:
    """Track WebSocket job progress transitions with timezone-aware UTC timestamps."""
    transitions = [
        ("QUEUED", 0),
        ("RUNNING", 45),
        ("RUNNING", 90),
        ("SUCCEEDED", 100),
    ]
    events = [
        {
            "job_id": "job-00000000-0000-0000-0000-000000000001",
            "state": state,
            "progress_pct": pct,
            "emitted_at": datetime.now(UTC).isoformat(),
        }
        for state, pct in transitions
    ]
    assert events[-1]["state"] == "SUCCEEDED"
    assert events[-1]["progress_pct"] == 100
    return events


def _relative_luminance(hex_color: str) -> float:
    rgb = [int(hex_color.lstrip("#")[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
    linear = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def _contrast_ratio(fg: str, bg: str) -> float:
    l1, l2 = sorted((_relative_luminance(fg), _relative_luminance(bg)), reverse=True)
    return round((l1 + 0.05) / (l2 + 0.05), 2)


def example_wcag_contrast_and_audit_trail() -> dict[str, Any]:
    """Verify WCAG 2.2 AA contrast (>= 4.5:1) and emit a tamper-evident UI audit event."""
    # Emerald-700 (#047857) with white text (#ffffff) passes WCAG AA (>= 4.5:1)
    ratio_700 = _contrast_ratio("#ffffff", "#047857")
    assert ratio_700 >= 4.5

    prev_hash = "0" * 64
    event = {
        "actor": "approver@example.com",
        "action": "APPROVE_PAYMENT",
        "resource_id": "TX-1002",
        "timestamp_utc": datetime.now(UTC).isoformat(),
        "prev_hash": prev_hash,
    }
    event_hash = hashlib.sha256(json.dumps(event, sort_keys=True).encode()).hexdigest()
    return {"wcag_contrast_ratio": ratio_700, "audit_hash": event_hash}


def run_all() -> dict[str, Any]:
    return {
        "rbac_navigation_guard": example_rbac_navigation_guard(),
        "pydantic_form_validation": example_pydantic_form_validation(),
        "server_side_cursor_pagination": example_server_side_cursor_pagination(),
        "websocket_job_status_tracker": example_websocket_job_status_tracker(),
        "wcag_contrast_and_audit_trail": example_wcag_contrast_and_audit_trail(),
    }


if __name__ == "__main__":
    results = run_all()
    print(f"Executed {len(results)} examples successfully.")
