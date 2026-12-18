"""Reference DLT Silver Orders pipeline stub for DABs bundle validation."""


def transform_silver_orders(records: list[dict]) -> list[dict]:
    """Filter valid positive-amount orders for the silver layer."""
    return [r for r in records if r.get("order_id") and float(r.get("amount", 0)) > 0]
