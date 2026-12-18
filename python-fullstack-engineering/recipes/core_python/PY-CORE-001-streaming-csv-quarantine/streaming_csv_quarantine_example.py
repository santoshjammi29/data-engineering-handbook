"""PY-CORE-001: Streaming CSV Ingestion with Dead-Letter Quarantine."""

from __future__ import annotations

import csv
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Any

ALLOWED_CURRENCIES = {"USD", "EUR", "GBP"}


@dataclass(frozen=True)
class ParsedEvent:
    ok: bool
    record: dict[str, Any]
    error: str | None = None


def stream_parse_csv(lines: Iterable[str]) -> Iterator[ParsedEvent]:
    reader = csv.DictReader(lines)
    for line_no, row in enumerate(reader, start=2):
        try:
            amount = Decimal(str(row["amount"]).strip())
            if amount <= Decimal("0"):
                raise ValueError("NON_POSITIVE_AMOUNT")
            ccy = str(row["currency"]).strip().upper()
            if ccy not in ALLOWED_CURRENCIES:
                raise ValueError("UNSUPPORTED_CURRENCY")
            yield ParsedEvent(
                ok=True,
                record={"txn_id": row["txn_id"].strip(), "amount": amount, "currency": ccy},
            )
        except (InvalidOperation, KeyError, ValueError) as exc:
            yield ParsedEvent(ok=False, record={"line": line_no, **row}, error=str(exc))
