"""Reference Gold Marts notebook stub for DABs bundle validation."""


def aggregate_daily_revenue(rows: list[dict]) -> float:
    """Compute total revenue across validated silver order rows."""
    return round(sum(float(r.get("amount", 0.0)) for r in rows), 2)
