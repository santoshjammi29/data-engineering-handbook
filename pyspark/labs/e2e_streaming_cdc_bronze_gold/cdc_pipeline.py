"""Pure-Python CDC deduplication & tombstone engine mirroring Spark SQL MERGE logic."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CdcEvent:
    entity_id: str
    event_ts: str
    seq: int
    op: str  # "UPSERT" | "DELETE"
    payload_status: str | None


def apply_cdc_replay(events: list[CdcEvent]) -> tuple[dict[str, str], list[CdcEvent]]:
    """Order-invariant CDC reducer: keeps latest (event_ts, seq) and drops tombstones.

    Invalid events (missing entity_id or unknown op) are isolated to quarantine.
    """
    winners: dict[str, CdcEvent] = {}
    quarantine: list[CdcEvent] = []

    for ev in events:
        if not ev.entity_id or ev.op not in {"UPSERT", "DELETE"}:
            quarantine.append(ev)
            continue
        prev = winners.get(ev.entity_id)
        if prev is None or (ev.event_ts, ev.seq) > (prev.event_ts, prev.seq):
            winners[ev.entity_id] = ev

    active = {
        k: v.payload_status
        for k, v in winners.items()
        if v.op == "UPSERT" and v.payload_status is not None
    }
    return active, quarantine
