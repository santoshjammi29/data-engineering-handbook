"""Project 14: Real-Time Transaction Analytics (Velocity & High-Value Anomaly Detection)."""

from __future__ import annotations

import json
from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class StreamEvent:
    account_id: str
    amount: Decimal
    epoch_second: int


def detect_anomalies(
    events: list[StreamEvent],
    *,
    window_seconds: int = 60,
    max_tx_per_window: int = 3,
    high_value_threshold: Decimal = Decimal("5000.00"),
) -> list[dict[str, object]]:
    """Detect velocity spikes and high-value transactions across sliding time windows."""
    history: dict[str, list[int]] = defaultdict(list)
    alerts: list[dict[str, object]] = []

    for ev in sorted(events, key=lambda e: e.epoch_second):
        timestamps = [t for t in history[ev.account_id] if ev.epoch_second - t <= window_seconds]
        timestamps.append(ev.epoch_second)
        history[ev.account_id] = timestamps

        if len(timestamps) > max_tx_per_window:
            alerts.append(
                {
                    "account_id": ev.account_id,
                    "alert_type": "VELOCITY_SPIKE",
                    "count_in_window": len(timestamps),
                }
            )
        if ev.amount >= high_value_threshold:
            alerts.append(
                {
                    "account_id": ev.account_id,
                    "alert_type": "HIGH_VALUE_TX",
                    "amount": str(ev.amount),
                }
            )
    return alerts


def run_demo() -> dict[str, object]:
    events = [
        StreamEvent("ACC-0000001", Decimal("120.00"), 100),
        StreamEvent("ACC-0000001", Decimal("140.00"), 110),
        StreamEvent("ACC-0000001", Decimal("160.00"), 120),
        StreamEvent("ACC-0000001", Decimal("7500.00"), 130),
    ]
    alerts = detect_anomalies(events)
    return {"project": "14_realtime_transaction_analytics", "alert_count": len(alerts), "alerts": alerts}


if __name__ == "__main__":
    print(json.dumps(run_demo(), indent=2))
