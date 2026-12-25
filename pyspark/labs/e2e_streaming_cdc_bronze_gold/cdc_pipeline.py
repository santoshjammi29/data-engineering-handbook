"""Pure-Python CDC deduplication, conflict-quarantine & tombstone engine.

Ordering contract (strictly permutation-invariant across replays):
1. Events are validated first: empty ``entity_id``, unknown ``op`` (not in
   ``{"UPSERT", "DELETE"}``), unparseable ISO-8601 ``event_ts``, or ``UPSERT``
   with ``payload_status is None`` are routed to ``quarantine``.
2. ``event_ts`` is normalized to UTC so offsets (e.g. ``+05:30`` vs ``Z``) compare
   on the same instant.
3. Winner selection compares ``(event_ts_utc, seq)`` per ``entity_id``:
   - Strictly newer ``(event_ts_utc, seq)`` becomes the new winner and supersedes
     any prior winner or lower-key conflict.
   - Strictly older ``(event_ts_utc, seq)`` is ignored (late arrival cannot
     resurrect a deleted record or overwrite a newer state).
   - Equal ``(event_ts_utc, seq)`` with identical ``(op, payload_status)`` is
     treated as an idempotent duplicate.
   - Equal ``(event_ts_utc, seq)`` with conflicting ``(op, payload_status)`` is
     NOT resolved arbitrarily: all conflicting events at that key are routed to
     ``quarantine`` and the entity is withheld from ``active`` until a strictly
     newer ``(event_ts_utc, seq)`` resolves the conflict.
4. Only entities whose winning, non-conflicted event is ``UPSERT`` are emitted
   in ``active``; ``DELETE`` tombstones remain tracked internally to suppress
   late-arriving updates.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass(frozen=True)
class CdcEvent:
    entity_id: str
    event_ts: str
    seq: int
    op: str  # "UPSERT" | "DELETE"
    payload_status: str | None


def _parse_utc_ts(raw_ts: str) -> datetime:
    """Parse an ISO-8601 timestamp into a timezone-aware UTC datetime."""
    if not raw_ts or not isinstance(raw_ts, str):
        raise ValueError("Missing event_ts")
    normalized = raw_ts.strip()
    if normalized.endswith(("Z", "z")):
        normalized = normalized[:-1] + "+00:00"
    dt = datetime.fromisoformat(normalized)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _event_signature(ev: CdcEvent) -> tuple[str, str | None]:
    return (ev.op, ev.payload_status)


def apply_cdc_replay(events: list[CdcEvent]) -> tuple[dict[str, str], list[CdcEvent]]:
    """Order-invariant CDC reducer with conflict quarantine and tombstones.

    Invalid events and unresolved same-``(event_ts_utc, seq)`` conflicts are
    isolated to ``quarantine``.
    """
    max_key: dict[str, tuple[datetime, int]] = {}
    winners: dict[str, CdcEvent] = {}
    conflicts: dict[str, dict[tuple[str, str | None], CdcEvent]] = {}
    invalid_quarantine: list[CdcEvent] = []

    for ev in events:
        if (
            not isinstance(ev.entity_id, str)
            or not ev.entity_id.strip()
            or ev.op not in {"UPSERT", "DELETE"}
            or isinstance(ev.seq, bool)
            or not isinstance(ev.seq, int)
        ):
            invalid_quarantine.append(ev)
            continue
        if ev.op == "UPSERT" and ev.payload_status is None:
            invalid_quarantine.append(ev)
            continue
        try:
            ts_utc = _parse_utc_ts(ev.event_ts)
        except ValueError:
            invalid_quarantine.append(ev)
            continue

        key = (ts_utc, ev.seq)
        prev_key = max_key.get(ev.entity_id)

        if prev_key is None or key > prev_key:
            max_key[ev.entity_id] = key
            winners[ev.entity_id] = ev
            conflicts.pop(ev.entity_id, None)
            continue

        if key < prev_key:
            # Late/stale event: tombstone or newer state always wins.
            continue

        # Equal (event_ts_utc, seq): check idempotency vs conflict.
        sig = _event_signature(ev)
        if ev.entity_id in conflicts:
            conflicts[ev.entity_id].setdefault(sig, ev)
            continue

        prev = winners[ev.entity_id]
        prev_sig = _event_signature(prev)
        if sig == prev_sig:
            # Idempotent duplicate delivery.
            continue

        # Conflicting payloads or ops at identical (event_ts_utc, seq).
        conflicts[ev.entity_id] = {prev_sig: prev, sig: ev}
        winners.pop(ev.entity_id, None)

    active = {
        entity_id: ev.payload_status
        for entity_id, ev in winners.items()
        if ev.op == "UPSERT" and ev.payload_status is not None
    }

    conflict_quarantine: list[CdcEvent] = []
    for entity_id in sorted(conflicts):
        bucket = conflicts[entity_id]
        for sig in sorted(bucket, key=lambda s: (s[0], s[1] or "")):
            conflict_quarantine.append(bucket[sig])

    return active, invalid_quarantine + conflict_quarantine
