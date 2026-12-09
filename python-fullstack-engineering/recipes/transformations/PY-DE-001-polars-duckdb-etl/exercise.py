"""Exercise for PY-DE-001: Rank top accounts by total valid amount_cents using DuckDB."""

from __future__ import annotations

from typing import Any


def top_accounts_by_volume(records: list[dict[str, Any]], limit: int = 2) -> list[dict[str, Any]]:
    """Deduplicate by txn_id, keep amount_cents > 0, return top `limit` accounts by SUM(amount_cents) desc."""
    raise NotImplementedError("Implement top_accounts_by_volume using Polars + DuckDB")
