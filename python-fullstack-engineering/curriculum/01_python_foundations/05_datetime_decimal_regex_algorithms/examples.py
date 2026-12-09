"""Level 01, Module 05: Datetime (UTC), Decimal, Regex & Core Algorithms.

Demonstrates timezone-aware UTC timestamps vs business_date, Decimal
ROUND_HALF_EVEN FX conversion, regex validation & PII masking, O(N) duplicate
detection, running-balance statement generation, and sliding-window velocity checks.
"""

from __future__ import annotations

import re
from datetime import UTC, date, datetime, timedelta, timezone
from decimal import ROUND_HALF_EVEN, Decimal


def example_utc_timestamp_vs_business_date() -> dict[str, str]:
    """Keep accounting business_date strictly separate from UTC processed_at."""
    # Event arrives from UTC+05:30 at 01:15 local time on 2026-03-16 -> still 2026-03-15 in UTC!
    ist = timezone(timedelta(hours=5, minutes=30))
    local_event_time = datetime(2026, 3, 16, 1, 15, 0, tzinfo=ist)
    processed_at_utc = local_event_time.astimezone(UTC)
    business_date = date(2026, 3, 15)

    assert processed_at_utc.tzinfo is UTC
    assert processed_at_utc.date() == business_date
    return {
        "local_iso": local_event_time.isoformat(),
        "utc_iso": processed_at_utc.isoformat(),
        "business_date": business_date.isoformat(),
    }


def example_decimal_fx_conversion() -> dict[str, str]:
    """Convert GBP to EUR with explicit ROUND_HALF_EVEN quantization."""
    gbp_amount = Decimal("1234.57")
    fx_rate = Decimal("1.1725")
    eur_amount = (gbp_amount * fx_rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
    assert eur_amount == Decimal("1447.53")
    return {"gbp": str(gbp_amount), "rate": str(fx_rate), "eur": str(eur_amount)}


def example_regex_validation_and_pii_masking() -> dict[str, object]:
    """Validate synthetic account IDs and redact email/card-like tokens in logs."""
    acc_re = re.compile(r"^ACC-SYN-\d{4}$")
    email_re = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")

    valid_id = bool(acc_re.match("ACC-SYN-4092"))
    invalid_id = bool(acc_re.match("ACC-REAL-99"))
    raw_note = "Contact alice.synthetic@example.com regarding ACC-SYN-4092"
    masked_note = email_re.sub("[REDACTED_EMAIL]", raw_note)

    assert valid_id is True and invalid_id is False
    assert "alice.synthetic@example.com" not in masked_note
    assert "[REDACTED_EMAIL]" in masked_note
    return {"valid_id": valid_id, "invalid_id": invalid_id, "masked_note": masked_note}


def example_duplicate_detection_idempotency() -> dict[str, object]:
    """Detect duplicate replayed payment events in O(N) time using a set."""
    stream = [
        {"idem_key": "IDEM-001", "amount": Decimal("50.00")},
        {"idem_key": "IDEM-002", "amount": Decimal("75.00")},
        {"idem_key": "IDEM-001", "amount": Decimal("50.00")},  # Duplicate replay
        {"idem_key": "IDEM-003", "amount": Decimal("25.00")},
    ]
    seen: set[str] = set()
    accepted_total = Decimal("0.00")
    duplicates: list[str] = []

    for event in stream:
        key = str(event["idem_key"])
        if key in seen:
            duplicates.append(key)
            continue
        seen.add(key)
        accepted_total += Decimal(str(event["amount"]))

    assert duplicates == ["IDEM-001"]
    assert accepted_total == Decimal("150.00")
    return {
        "unique_count": len(seen),
        "duplicate_keys": duplicates,
        "accepted_total": str(accepted_total),
    }


def example_running_balance_statement() -> dict[str, object]:
    """Generate a chronological account statement with exact running balances."""
    opening_balance = Decimal("1000.00")
    postings = [
        ("2026-03-10", "TXN-1", Decimal("250.00")),
        ("2026-03-11", "TXN-2", Decimal("-120.45")),
        ("2026-03-12", "TXN-3", Decimal("-79.55")),
    ]
    running = opening_balance
    lines: list[dict[str, str]] = []
    for bdate, tid, delta in postings:
        running = (running + delta).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
        lines.append({"date": bdate, "txn_id": tid, "delta": str(delta), "balance": str(running)})

    assert running == Decimal("1050.00")
    return {"opening": str(opening_balance), "closing": str(running), "lines": lines}


def example_sliding_window_velocity_alert() -> dict[str, object]:
    """Detect accounts exceeding 3 transfers within any 10-minute UTC window."""
    base = datetime(2026, 3, 15, 10, 0, 0, tzinfo=UTC)
    timestamps = [
        base + timedelta(minutes=0),
        base + timedelta(minutes=3),
        base + timedelta(minutes=6),
        base + timedelta(minutes=8),
        base + timedelta(minutes=25),
    ]
    window = timedelta(minutes=10)
    left = 0
    max_in_window = 0
    for right, ts in enumerate(timestamps):
        while ts - timestamps[left] > window:
            left += 1
        max_in_window = max(max_in_window, right - left + 1)

    alert_triggered = max_in_window > 3
    assert max_in_window == 4 and alert_triggered is True
    return {"max_in_10m_window": max_in_window, "alert_triggered": alert_triggered}


def main() -> None:
    """Execute all module examples and print deterministic summaries."""
    examples = [
        example_utc_timestamp_vs_business_date,
        example_decimal_fx_conversion,
        example_regex_validation_and_pii_masking,
        example_duplicate_detection_idempotency,
        example_running_balance_statement,
        example_sliding_window_velocity_alert,
    ]
    for fn in examples:
        print(f"[{fn.__name__}] -> {fn()}")


if __name__ == "__main__":
    main()
