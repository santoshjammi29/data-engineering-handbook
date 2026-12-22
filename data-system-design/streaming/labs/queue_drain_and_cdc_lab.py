"""Runnable Streaming Lab: Event Hubs/Kafka Queue-Drain & Tombstone-Safe CDC Replay.

Run: python3 data-system-design/streaming/labs/queue_drain_and_cdc_lab.py
"""
from __future__ import annotations


def queue_recovery_minutes(
    arrival_per_sec: float,
    spike_service_per_sec: float,
    spike_minutes: float,
    recovery_service_per_sec: float,
) -> tuple[float, float]:
    """Return (peak_backlog_events, minutes_to_drain)."""
    backlog = max(0.0, arrival_per_sec - spike_service_per_sec) * spike_minutes * 60.0
    if backlog == 0.0:
        return 0.0, 0.0
    headroom = recovery_service_per_sec - arrival_per_sec
    if headroom <= 0.0:
        return backlog, float("inf")
    return backlog, backlog / (headroom * 60.0)


def replay_cdc_tombstone_safe(events: list[tuple[str, str, int, str, str | None]]) -> dict[str, str | None]:
    """Order events by (utc, seq) DESC per key across ALL ops including DELETE tombstones."""
    winners: dict[str, tuple[tuple[str, int], str, str | None]] = {}
    for key, utc, seq, op, value in events:
        rank = (utc, seq)
        prev = winners.get(key)
        if prev is None or rank > prev[0]:
            winners[key] = (rank, op, value)
    return {k: v[2] for k, v in winners.items() if v[1] != "DELETE"}


def main() -> None:
    backlog, mins = queue_recovery_minutes(1000, 800, 5, 1200)
    assert backlog == 60_000.0, f"Expected 60,000 backlog, got {backlog}"
    assert abs(mins - 5.0) < 1e-9, f"Expected 5.0 min drain, got {mins}"

    _, inf_mins = queue_recovery_minutes(1000, 800, 5, 1000)
    assert inf_mins == float("inf"), "Equal recovery and arrival rates must never drain"

    events = [
        ("pay_1", "10:00", 1, "UPSERT", "NEW"),
        ("pay_1", "10:03", 3, "UPSERT", "PAID"),
        ("pay_1", "10:03", 2, "UPSERT", "HELD"),
        ("pay_2", "10:01", 1, "UPSERT", "HELD"),
        ("pay_2", "10:04", 2, "DELETE", None),
    ]
    forward = replay_cdc_tombstone_safe(events)
    reversed_order = replay_cdc_tombstone_safe(list(reversed(events)))
    assert forward == {"pay_1": "PAID"}
    assert forward == reversed_order, "CDC replay must be order-invariant"
    print("PASS: queue_drain_and_cdc_lab verified (backlog=60,000, drain=5.0m, CDC replay invariant).")


if __name__ == "__main__":
    main()
