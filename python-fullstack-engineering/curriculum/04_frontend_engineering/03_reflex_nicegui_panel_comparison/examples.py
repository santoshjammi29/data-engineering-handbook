"""Level 04, Module 03: Reflex, NiceGUI & Panel Comparison."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any


@dataclass
class ReactiveState:
    """Minimal Reflex/NiceGUI-inspired reactive state store."""

    selected_region: str = "UK"
    min_amount: Decimal = Decimal("1000.00")
    revision: int = 0
    history: list[tuple[int, str, Any]] = field(default_factory=list)

    def set(self, attr: str, value: Any) -> None:
        if getattr(self, attr) != value:
            setattr(self, attr, value)
            self.revision += 1
            self.history.append((self.revision, attr, value))


def example_reactive_state_store() -> dict[str, Any]:
    """Demonstrate reactive state mutation tracking and idempotent no-op updates."""
    state = ReactiveState()
    state.set("selected_region", "EU")
    state.set("selected_region", "EU")  # no-op should not bump revision
    state.set("min_amount", Decimal("5000.00"))
    assert state.revision == 2
    assert len(state.history) == 2
    return {"revision": state.revision, "region": state.selected_region, "min_amount": state.min_amount}


def example_computed_signal_dependency_graph() -> dict[str, Any]:
    """Simulate derived/computed reactive properties (Panel param.depends / Reflex rx.var)."""
    base_rate = Decimal("0.045")
    spread_bps = Decimal("120")  # 1.20%
    notional = Decimal("1000000.00")

    def compute_all_in_rate(rate: Decimal, bps: Decimal) -> Decimal:
        return rate + (bps / Decimal("10000"))

    def compute_annual_interest(amount: Decimal, all_in: Decimal) -> Decimal:
        return (amount * all_in).quantize(Decimal("0.01"))

    rate_v1 = compute_all_in_rate(base_rate, spread_bps)
    interest_v1 = compute_annual_interest(notional, rate_v1)

    # Upstream mutation propagates cleanly
    spread_bps_v2 = Decimal("150")
    rate_v2 = compute_all_in_rate(base_rate, spread_bps_v2)
    interest_v2 = compute_annual_interest(notional, rate_v2)

    assert interest_v1 == Decimal("57000.00")
    assert interest_v2 == Decimal("60000.00")
    return {"interest_v1": interest_v1, "interest_v2": interest_v2}


def example_websocket_delta_patch() -> list[dict[str, Any]]:
    """Compute minimal state delta patches sent from Python backend to browser UI."""
    prev_state = {"status": "RUNNING", "progress_pct": 40, "rows_processed": 4000, "region": "UK"}
    next_state = {"status": "COMPLETED", "progress_pct": 100, "rows_processed": 10000, "region": "UK"}
    deltas = [
        {"op": "replace", "path": f"/{k}", "value": v}
        for k, v in next_state.items()
        if prev_state.get(k) != v
    ]
    assert len(deltas) == 3  # unchanged 'region' omitted
    assert all(d["path"] != "/region" for d in deltas)
    return deltas


def example_component_tree_serialization() -> dict[str, Any]:
    """Serialize a declarative Python UI component tree into JSON VDOM representation."""
    tree = {
        "type": "Container",
        "props": {"role": "main", "aria-label": "Reconciliation Console"},
        "children": [
            {"type": "Heading", "props": {"level": 1}, "text": "Daily Nostro Reconciliation"},
            {
                "type": "MetricCard",
                "props": {"label": "Open Breaks", "value": "3", "severity": "warning"},
            },
        ],
    }
    assert tree["type"] == "Container"
    assert len(tree["children"]) == 2
    return tree


def example_framework_selection_matrix() -> dict[str, str]:
    """Choose between Reflex, NiceGUI, Panel, and React/TypeScript based on workload traits."""
    scenarios = [
        {"name": "public_retail_banking_web_app", "public_internet": True, "holoviz_scientific": False, "custom_react_ui": True},
        {"name": "internal_ops_fastapi_admin", "public_internet": False, "holoviz_scientific": False, "custom_react_ui": False},
        {"name": "quant_risk_large_datashader_workbench", "public_internet": False, "holoviz_scientific": True, "custom_react_ui": False},
        {"name": "python_team_custom_saas_portal", "public_internet": False, "holoviz_scientific": False, "custom_react_ui": True},
    ]
    picks: dict[str, str] = {}
    for sc in scenarios:
        if sc["public_internet"]:
            picks[str(sc["name"])] = "react_nextjs_typescript"
        elif sc["holoviz_scientific"]:
            picks[str(sc["name"])] = "panel_holoviz"
        elif sc["custom_react_ui"]:
            picks[str(sc["name"])] = "reflex"
        else:
            picks[str(sc["name"])] = "nicegui"
    assert picks["public_retail_banking_web_app"] == "react_nextjs_typescript"
    assert picks["quant_risk_large_datashader_workbench"] == "panel_holoviz"
    return picks


def run_all() -> dict[str, Any]:
    return {
        "reactive_state_store": example_reactive_state_store(),
        "computed_signal_dependency_graph": example_computed_signal_dependency_graph(),
        "websocket_delta_patch": example_websocket_delta_patch(),
        "component_tree_serialization": example_component_tree_serialization(),
        "framework_selection_matrix": example_framework_selection_matrix(),
    }


if __name__ == "__main__":
    results = run_all()
    print(f"Executed {len(results)} examples successfully.")
