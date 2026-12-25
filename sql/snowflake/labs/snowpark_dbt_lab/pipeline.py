"""Pure-stdlib Snowpark-style DataFrame & dbt-Snowflake incremental merge simulator."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

WAREHOUSE_CREDITS_PER_HOUR: dict[str, int] = {
    "XS": 1,
    "S": 2,
    "M": 4,
    "L": 8,
    "XL": 16,
    "2XL": 32,
    "3XL": 64,
    "4XL": 128,
}

FX_TO_USD: dict[str, float] = {
    "USD": 1.0,
    "EUR": 1.10,
    "GBP": 1.25,
}


@dataclass(frozen=True)
class TransformResult:
    valid_records: list[dict[str, Any]]
    quarantined_records: list[dict[str, Any]]


def normalize_and_deduplicate_orders(raw_rows: list[dict[str, Any]]) -> TransformResult:
    """Apply Snowpark-style filtering, normalization, and deterministic deduplication.

    Mirrors:
        QUALIFY ROW_NUMBER() OVER (
            PARTITION BY order_id
            ORDER BY updated_at DESC, ingestion_seq DESC
        ) = 1
    """
    quarantined: list[dict[str, Any]] = []
    latest_by_order: dict[str, dict[str, Any]] = {}

    for row in raw_rows:
        raw_order_id = row.get("order_id")
        order_id = str(raw_order_id).strip() if raw_order_id is not None else ""
        raw_currency = row.get("currency", "USD")
        currency = str(raw_currency).strip().upper() if raw_currency is not None else ""
        raw_updated_at = row.get("updated_at")
        updated_at = str(raw_updated_at).strip() if raw_updated_at is not None else ""

        raw_qty = row.get("quantity")
        raw_price = row.get("unit_price")
        raw_seq = row.get("ingestion_seq", 0)

        if (
            raw_qty is None
            or raw_price is None
            or raw_seq is None
            or isinstance(raw_qty, bool)
            or isinstance(raw_price, bool)
            or isinstance(raw_seq, bool)
        ):
            quarantined.append({**row, "quarantine_reason": "invalid_numeric_fields"})
            continue

        try:
            qty_float = float(raw_qty)
            unit_price = float(raw_price)
            seq_float = float(raw_seq)
        except (TypeError, ValueError, OverflowError):
            quarantined.append({**row, "quarantine_reason": "invalid_numeric_fields"})
            continue

        if (
            not math.isfinite(qty_float)
            or not math.isfinite(unit_price)
            or not math.isfinite(seq_float)
            or not qty_float.is_integer()
            or not seq_float.is_integer()
        ):
            quarantined.append({**row, "quarantine_reason": "non_positive_or_non_finite_values"})
            continue

        qty = int(qty_float)
        ingestion_seq = int(seq_float)

        if not order_id or qty <= 0 or unit_price < 0 or currency not in FX_TO_USD or not updated_at:
            quarantined.append({**row, "quarantine_reason": "invalid_schema_or_bounds"})
            continue

        amount_usd = round(qty * unit_price * FX_TO_USD[currency], 2)
        if not math.isfinite(amount_usd):
            quarantined.append({**row, "quarantine_reason": "non_positive_or_non_finite_values"})
            continue

        raw_customer = row.get("customer_id")
        raw_status = row.get("status", "UNKNOWN")
        normalized = {
            "order_id": order_id,
            "customer_id": str(raw_customer).strip() if raw_customer is not None else "",
            "status": str(raw_status).strip().upper() if raw_status is not None else "UNKNOWN",
            "quantity": qty,
            "unit_price": round(unit_price, 2),
            "currency": currency,
            "amount_usd": amount_usd,
            "updated_at": updated_at,
            "ingestion_seq": ingestion_seq,
        }

        existing = latest_by_order.get(order_id)
        if existing is None or (normalized["updated_at"], normalized["ingestion_seq"]) > (
            existing["updated_at"],
            existing["ingestion_seq"],
        ):
            latest_by_order[order_id] = normalized

    valid = sorted(latest_by_order.values(), key=lambda r: (r["updated_at"], r["order_id"]))
    return TransformResult(valid_records=valid, quarantined_records=quarantined)


def simulate_dbt_incremental_merge(
    existing_silver: list[dict[str, Any]],
    incoming_batch: list[dict[str, Any]],
) -> dict[str, Any]:
    """Simulate a dbt-Snowflake incremental MERGE (unique_key='order_id')."""
    merged: dict[str, dict[str, Any]] = {row["order_id"]: dict(row) for row in existing_silver}
    inserted = 0
    updated = 0
    skipped_stale = 0

    deduped = normalize_and_deduplicate_orders(incoming_batch)
    for row in deduped.valid_records:
        oid = row["order_id"]
        if oid not in merged:
            merged[oid] = row
            inserted += 1
        elif (row["updated_at"], row["ingestion_seq"]) >= (
            merged[oid]["updated_at"],
            merged[oid]["ingestion_seq"],
        ):
            merged[oid] = row
            updated += 1
        else:
            skipped_stale += 1

    final_rows = sorted(merged.values(), key=lambda r: (r["updated_at"], r["order_id"]))
    return {
        "rows": final_rows,
        "inserted": inserted,
        "updated": updated,
        "skipped_stale": skipped_stale,
        "quarantined": len(deduped.quarantined_records),
    }


def estimate_warehouse_cost(
    size: str,
    active_seconds_per_run: float,
    runs_per_day: int,
    auto_suspend_seconds: int = 60,
    credit_price_usd: float = 3.0,
    clusters: int = 1,
) -> dict[str, float]:
    """Compute Snowflake Virtual Warehouse monthly credits & USD including 60s minimum + idle tail."""
    if not isinstance(size, str):
        raise ValueError("Warehouse size must be a string")
    size_key = size.strip().upper()
    if size_key not in WAREHOUSE_CREDITS_PER_HOUR:
        raise ValueError(f"Unsupported warehouse size: {size}")

    numeric_params = {
        "active_seconds_per_run": active_seconds_per_run,
        "runs_per_day": runs_per_day,
        "auto_suspend_seconds": auto_suspend_seconds,
        "credit_price_usd": credit_price_usd,
        "clusters": clusters,
    }
    for name, val in numeric_params.items():
        if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val):
            raise ValueError(f"{name} must be a finite number")

    if (
        active_seconds_per_run < 0
        or runs_per_day < 0
        or auto_suspend_seconds < 0
        or credit_price_usd < 0
        or clusters < 1
    ):
        raise ValueError("Inputs must be non-negative and clusters >= 1")

    cr_per_hr = WAREHOUSE_CREDITS_PER_HOUR[size_key]
    billed_seconds_per_run = max(60.0, active_seconds_per_run + auto_suspend_seconds)
    daily_credits = (billed_seconds_per_run / 3600.0) * cr_per_hr * runs_per_day * clusters
    monthly_credits = round(daily_credits * 30.0, 2)
    monthly_usd = round(monthly_credits * credit_price_usd, 2)

    optimal_billed_seconds = max(60.0, active_seconds_per_run + 60.0)
    optimal_monthly_credits = round(
        ((optimal_billed_seconds / 3600.0) * cr_per_hr * runs_per_day * clusters) * 30.0, 2
    )
    idle_waste_usd = round(max(0.0, monthly_credits - optimal_monthly_credits) * credit_price_usd, 2)

    return {
        "monthly_credits": monthly_credits,
        "monthly_usd": monthly_usd,
        "optimal_60s_monthly_usd": round(optimal_monthly_credits * credit_price_usd, 2),
        "idle_waste_usd": idle_waste_usd,
    }
