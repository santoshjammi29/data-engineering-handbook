"""EBDP Silver Ledger Standardization stub for Databricks Asset Bundle validation."""


def standardize_ledger_entries(entries: list[dict]) -> list[dict]:
    """Normalize currency codes and validate non-empty ledger IDs."""
    return [
        {**e, "currency": str(e.get("currency", "GBP")).upper()}
        for e in entries
        if e.get("ledger_id")
    ]
