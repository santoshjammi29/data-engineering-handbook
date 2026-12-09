"""Level 06, Module 03: CDC, Watermarking, Data Contracts & Data Quality."""

from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from typing import Any

import polars as pl
from pydantic import BaseModel, Field, ValidationError


class TransactionContract(BaseModel):
    tx_id: str = Field(min_length=2)
    currency: str = Field(pattern=r"^(GBP|EUR|USD)$")
    amount: Decimal = Field(gt=Decimal("0.00"))


def example_high_watermark_incremental_load() -> dict[str, Any]:
    """Extract only records strictly above the persisted watermark and advance it."""
    last_watermark = datetime(2026, 1, 15, 10, 0, tzinfo=UTC)
    source = [
        {"id": 1, "updated_at": datetime(2026, 1, 15, 9, 55, tzinfo=UTC)},
        {"id": 2, "updated_at": datetime(2026, 1, 15, 10, 5, tzinfo=UTC)},
        {"id": 3, "updated_at": datetime(2026, 1, 15, 10, 12, tzinfo=UTC)},
    ]
    delta = [r for r in source if r["updated_at"] > last_watermark]
    new_watermark = max(r["updated_at"] for r in delta) if delta else last_watermark
    assert [r["id"] for r in delta] == [2, 3]
    assert new_watermark == datetime(2026, 1, 15, 10, 12, tzinfo=UTC)
    return {"extracted_ids": [r["id"] for r in delta], "new_watermark": new_watermark.isoformat()}


def example_cdc_event_merge_applier() -> dict[str, dict[str, Any]]:
    """Apply ordered CDC Insert/Update/Delete events to a target table."""
    target: dict[str, dict[str, Any]] = {}
    events = [
        {"lsn": 1, "op": "I", "key": "ACC-1", "after": {"status": "ACTIVE", "tier": "STD"}},
        {"lsn": 2, "op": "I", "key": "ACC-2", "after": {"status": "ACTIVE", "tier": "VIP"}},
        {"lsn": 3, "op": "U", "key": "ACC-1", "after": {"status": "FROZEN", "tier": "STD"}},
        {"lsn": 4, "op": "D", "key": "ACC-2", "after": None},
    ]
    for ev in sorted(events, key=lambda x: int(x["lsn"])):
        if ev["op"] in {"I", "U"}:
            target[str(ev["key"])] = dict(ev["after"])
        elif ev["op"] == "D":
            target.pop(str(ev["key"]), None)
    assert list(target.keys()) == ["ACC-1"]
    assert target["ACC-1"]["status"] == "FROZEN"
    return target


def example_data_contract_and_schema_evolution() -> dict[str, Any]:
    """Compare schema versions to detect breaking vs backward-compatible changes."""
    v1 = {"tx_id": ("string", False), "amount": ("decimal(18,2)", False), "currency": ("string", False)}
    v2_safe = {**v1, "channel": ("string", True)}  # added nullable column
    v2_breaking = {"tx_id": ("string", False), "amount": ("int64", False)}  # type changed + dropped column

    def check_compat(old: dict[str, tuple[str, bool]], new: dict[str, tuple[str, bool]]) -> list[str]:
        breaks = []
        for col, (dtype, _) in old.items():
            if col not in new:
                breaks.append(f"dropped:{col}")
            elif new[col][0] != dtype:
                breaks.append(f"type_changed:{col}")
        for col, (_, nullable) in new.items():
            if col not in old and not nullable:
                breaks.append(f"non_null_added:{col}")
        return breaks

    safe_breaks = check_compat(v1, v2_safe)
    bad_breaks = check_compat(v1, v2_breaking)
    assert safe_breaks == []
    assert "dropped:currency" in bad_breaks and "type_changed:amount" in bad_breaks
    return {"safe_breaks": safe_breaks, "breaking_issues": bad_breaks}


def example_column_data_profiler() -> dict[str, Any]:
    """Compute column completeness, distinct count, and min/max bounds in Polars."""
    df = pl.DataFrame(
        {
            "account_id": ["ACC-1", "ACC-2", "ACC-1", None],
            "amount_minor": [1000, 5000, 2500, 7500],
        }
    )
    profile = {
        "rows": df.height,
        "account_null_pct": round(df["account_id"].null_count() / df.height * 100, 2),
        "account_distinct": int(df["account_id"].n_unique()),
        "amount_min": int(df["amount_minor"].min()),
        "amount_max": int(df["amount_minor"].max()),
    }
    assert profile["account_null_pct"] == 25.0
    assert profile["amount_max"] == 7500
    return profile


def example_deduplication_and_quarantine_router() -> dict[str, Any]:
    """Validate against a Pydantic contract, quarantine bad rows, and deduplicate good rows."""
    raw_batch = [
        {"tx_id": "T1", "currency": "GBP", "amount": "100.00", "seq": 1},
        {"tx_id": "T1", "currency": "GBP", "amount": "105.00", "seq": 2},  # newer duplicate
        {"tx_id": "T2", "currency": "XXX", "amount": "-10.00", "seq": 3},  # invalid -> quarantine
    ]
    valid_by_key: dict[str, tuple[int, TransactionContract]] = {}
    quarantine: list[dict[str, Any]] = []

    for row in raw_batch:
        try:
            contract = TransactionContract.model_validate(row)
            seq = int(row["seq"])
            prev = valid_by_key.get(contract.tx_id)
            if prev is None or seq > prev[0]:
                valid_by_key[contract.tx_id] = (seq, contract)
        except ValidationError as exc:
            quarantine.append({"raw": row, "error_count": len(exc.errors())})

    assert len(valid_by_key) == 1
    assert valid_by_key["T1"][1].amount == Decimal("105.00")
    assert len(quarantine) == 1
    return {"deduped_count": len(valid_by_key), "quarantined_count": len(quarantine)}


def run_all() -> dict[str, Any]:
    return {
        "high_watermark_incremental_load": example_high_watermark_incremental_load(),
        "cdc_event_merge_applier": example_cdc_event_merge_applier(),
        "data_contract_and_schema_evolution": example_data_contract_and_schema_evolution(),
        "column_data_profiler": example_column_data_profiler(),
        "deduplication_and_quarantine_router": example_deduplication_and_quarantine_router(),
    }


if __name__ == "__main__":
    results = run_all()
    print(f"Executed {len(results)} examples successfully.")
