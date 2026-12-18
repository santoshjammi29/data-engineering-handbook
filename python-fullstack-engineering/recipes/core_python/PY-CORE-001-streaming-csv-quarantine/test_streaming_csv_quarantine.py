"""Tests for PY-CORE-001 Streaming CSV Quarantine."""

from __future__ import annotations

import json
from pathlib import Path

from .streaming_csv_quarantine_example import stream_parse_csv
from .streaming_csv_quarantine_solution import evaluate_quarantine_circuit_breaker


def test_stream_parse_csv() -> None:
    lines = json.loads((Path(__file__).parent / "sample_data.json").read_text(encoding="utf-8"))["csv_lines"]
    events = list(stream_parse_csv(lines))
    valid = [e for e in events if e.ok]
    quarantined = [e for e in events if not e.ok]
    assert len(valid) == 2
    assert len(quarantined) == 2
    assert any(e.error == "UNSUPPORTED_CURRENCY" for e in quarantined)


def test_quarantine_circuit_breaker_solution() -> None:
    assert evaluate_quarantine_circuit_breaker(valid_count=98, quarantine_count=2, max_ratio=0.05) is True
    assert evaluate_quarantine_circuit_breaker(valid_count=80, quarantine_count=20, max_ratio=0.05) is False
