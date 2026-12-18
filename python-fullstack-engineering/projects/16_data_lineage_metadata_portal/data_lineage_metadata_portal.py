"""Project 16: Data Lineage & Metadata Portal with Downstream Impact Analysis."""

from __future__ import annotations

import json
from collections import deque

LINEAGE_EDGES: dict[str, list[str]] = {
    "src.core_transactions": ["bronze.transactions"],
    "bronze.transactions": ["silver.transactions_validated", "silver.quarantine"],
    "silver.transactions_validated": ["gold.daily_ledger", "gold.aml_signals"],
    "gold.daily_ledger": ["gold.regulatory_reconciliation"],
}


def compute_downstream_impact(start_node: str, edges: dict[str, list[str]] | None = None) -> list[str]:
    """Return all downstream datasets impacted by a schema or data change at start_node."""
    graph = edges if edges is not None else LINEAGE_EDGES
    visited: list[str] = []
    seen: set[str] = {start_node}
    queue: deque[str] = deque(graph.get(start_node, []))

    while queue:
        node = queue.popleft()
        if node in seen:
            continue
        seen.add(node)
        visited.append(node)
        for nxt in graph.get(node, []):
            if nxt not in seen:
                queue.append(nxt)
    return visited


def run_demo() -> dict[str, object]:
    impacted = compute_downstream_impact("bronze.transactions")
    return {
        "project": "16_data_lineage_metadata_portal",
        "source_node": "bronze.transactions",
        "downstream_impacted": impacted,
    }


if __name__ == "__main__":
    print(json.dumps(run_demo(), indent=2))
