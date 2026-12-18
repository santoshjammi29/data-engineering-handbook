"""Beginner Tier Solutions — 45 Verified Banking & Data Engineering Exercises."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
from collections import Counter, defaultdict
from datetime import UTC, date, datetime, timedelta
from decimal import ROUND_HALF_EVEN, Decimal
from typing import Any


def ex_beg_001(amount_str: str) -> Decimal:
    """Parse a string amount into a 2-decimal-place Decimal using ROUND_HALF_EVEN.

    Input: amount_str (str). Output: Decimal quantized to 0.01.
    Constraints: Never use binary float. Hint: Decimal(amount_str).quantize(...).
    """
    return Decimal(amount_str.strip()).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)


def ex_beg_002(amounts: list[str]) -> Decimal:
    """Sum a list of string monetary amounts exactly using Decimal.

    Input: list[str]. Output: Decimal total quantized to 0.01.
    Constraints: Empty list returns Decimal('0.00'). Hint: sum(..., Decimal('0.00')).
    """
    total = sum((Decimal(a) for a in amounts), Decimal("0.00"))
    return total.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)


def ex_beg_003(cents: int) -> Decimal:
    """Convert integer minor units (cents/pence) to major unit Decimal.

    Input: cents (int). Output: Decimal with 2 decimal places.
    Constraints: Preserve sign. Hint: Decimal(cents) / Decimal('100').
    """
    return (Decimal(cents) / Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)


def ex_beg_004(amount: Decimal) -> int:
    """Convert a Decimal amount to exact integer minor units (cents).

    Input: Decimal. Output: int cents.
    Constraints: Round half-even to nearest cent first. Hint: int(q * 100).
    """
    return int(amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN) * 100)


def ex_beg_005(raw_ccy: str) -> str:
    """Normalize an ISO-4217 currency code to uppercase 3-letter format.

    Input: raw_ccy (str). Output: 3-letter uppercase str.
    Constraints: Raise ValueError if stripped length != 3 or non-alpha. Hint: strip().upper().
    """
    cleaned = raw_ccy.strip().upper()
    if len(cleaned) != 3 or not cleaned.isalpha():
        raise ValueError(f"Invalid currency code: {raw_ccy}")
    return cleaned


def ex_beg_006(iban: str) -> str:
    """Strip spaces and uppercase an IBAN string.

    Input: iban (str). Output: compact uppercase IBAN.
    Constraints: Remove internal spaces. Hint: replace(' ', '').upper().
    """
    return iban.replace(" ", "").strip().upper()


def ex_beg_007(email: str) -> str:
    """Mask the local part of an email address for safe logging.

    Input: email (str). Output: masked email like 'a***@example.com'.
    Constraints: Keep first char and domain. Hint: split('@', 1).
    """
    local, domain = email.split("@", 1)
    return f"{local[0]}***@{domain}"


def ex_beg_008(pan: str) -> str:
    """Mask a synthetic card PAN leaving only the last 4 digits visible.

    Input: pan (str). Output: '****-****-****-1234'.
    Constraints: Strip spaces/hyphens first. Hint: digits[-4:].
    """
    digits = "".join(c for c in pan if c.isdigit())
    return f"****-****-****-{digits[-4:]}"


def ex_beg_009(debits: list[Decimal], credits: list[Decimal]) -> bool:
    """Verify whether total debits equal total credits (double-entry check).

    Input: debits, credits (list[Decimal]). Output: bool.
    Constraints: Exact Decimal equality. Hint: sum(..., Decimal('0.00')).
    """
    return sum(debits, Decimal("0.00")) == sum(credits, Decimal("0.00"))


def ex_beg_010(balance: Decimal, holds: Decimal, overdraft_limit: Decimal) -> Decimal:
    """Compute available balance = ledger balance - holds + overdraft limit.

    Input: three Decimals. Output: Decimal quantized to 0.01.
    Constraints: Exact Decimal math. Hint: balance - holds + overdraft_limit.
    """
    return (balance - holds + overdraft_limit).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)


def ex_beg_011(amount: Decimal, rate: Decimal) -> Decimal:
    """Convert monetary amount using an FX rate with ROUND_HALF_EVEN.

    Input: amount (Decimal), rate (Decimal). Output: converted Decimal.
    Constraints: Quantize to 0.01. Hint: (amount * rate).quantize(...).
    """
    return (amount * rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)


def ex_beg_012(amount: Decimal, bps: int) -> Decimal:
    """Calculate a basis-points fee (1 bps = 0.01% = 0.0001).

    Input: amount (Decimal), bps (int). Output: Decimal fee.
    Constraints: Quantize to 0.01. Hint: amount * Decimal(bps) / Decimal('10000').
    """
    return (amount * Decimal(bps) / Decimal("10000")).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)


def ex_beg_013(txns: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Filter transactions keeping only positive Decimal amounts.

    Input: list of dicts with 'amount'. Output: filtered list.
    Constraints: Parse string amounts via Decimal. Hint: Decimal(str(r['amount'])) > 0.
    """
    return [t for t in txns if Decimal(str(t["amount"])) > Decimal("0")]


def ex_beg_014(txns: list[dict[str, Any]]) -> dict[str, Decimal]:
    """Aggregate total amount per currency across transactions.

    Input: list of dicts with 'currency' and 'amount'. Output: dict[str, Decimal].
    Constraints: Uppercase currency keys. Hint: defaultdict(lambda: Decimal('0.00')).
    """
    totals: defaultdict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
    for t in txns:
        totals[str(t["currency"]).upper()] += Decimal(str(t["amount"]))
    return dict(totals)


def ex_beg_015(ids: list[str]) -> list[str]:
    """Deduplicate transaction IDs while preserving first-seen order.

    Input: list[str]. Output: list[str] without duplicates.
    Constraints: O(N) time. Hint: list(dict.fromkeys(ids)).
    """
    return list(dict.fromkeys(ids))


def ex_beg_016(ids: list[str]) -> list[str]:
    """Return sorted list of duplicate IDs appearing more than once.

    Input: list[str]. Output: sorted list[str].
    Constraints: Each duplicate appears once in result. Hint: Counter(ids).
    """
    counts = Counter(ids)
    return sorted(k for k, v in counts.items() if v > 1)


def ex_beg_017(rows: list[dict[str, Any]], key: str) -> float:
    """Compute non-null completeness ratio (0.0 to 1.0) for a given column.

    Input: rows, key. Output: float ratio (1.0 if empty).
    Constraints: Treat None and '' as missing. Hint: sum(1 for r in rows if ...).
    """
    if not rows:
        return 1.0
    present = sum(1 for r in rows if r.get(key) not in (None, ""))
    return present / len(rows)


def ex_beg_018(csv_text: str) -> list[dict[str, str]]:
    """Parse a CSV string into a list of row dicts using csv.DictReader.

    Input: csv_text (str). Output: list[dict[str, str]].
    Constraints: Strip UTF-8 BOM if present. Hint: io.StringIO(csv_text.lstrip('\\ufeff')).
    """
    return list(csv.DictReader(io.StringIO(csv_text.lstrip("\ufeff"))))


def ex_beg_019(payload: dict[str, Any]) -> str:
    """Serialize a dict into deterministic canonical JSON and return its SHA-256 hex digest.

    Input: dict. Output: 64-char hex digest.
    Constraints: Sort keys, compact separators. Hint: hashlib.sha256(json.dumps(...).encode()).
    """
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def ex_beg_020(iso_ts: str) -> datetime:
    """Parse an ISO-8601 timestamp string and normalize it to UTC timezone-aware datetime.

    Input: iso_ts (str). Output: datetime in UTC.
    Constraints: Support 'Z' suffix. Hint: datetime.fromisoformat(...).astimezone(UTC).
    """
    dt = datetime.fromisoformat(iso_ts.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        return dt.replace(tzinfo=UTC)
    return dt.astimezone(UTC)


def ex_beg_021(trade_date: date, days: int) -> date:
    """Add calendar days to a trade date.

    Input: trade_date (date), days (int). Output: date.
    Constraints: Use datetime.timedelta. Hint: trade_date + timedelta(days=days).
    """
    return trade_date + timedelta(days=days)


def ex_beg_022(d: date) -> bool:
    """Return True if date falls on a weekday (Monday-Friday).

    Input: date. Output: bool.
    Constraints: Saturday=5, Sunday=6. Hint: d.weekday() < 5.
    """
    return d.weekday() < 5


def ex_beg_023(start: date, business_days: int) -> date:
    """Advance a date by N business days (skipping Saturdays and Sundays).

    Input: start (date), business_days (int). Output: date.
    Constraints: business_days >= 0. Hint: Loop incrementing by 1 day when weekday < 5.
    """
    curr = start
    added = 0
    while added < business_days:
        curr += timedelta(days=1)
        if curr.weekday() < 5:
            added += 1
    return curr


def ex_beg_024(items: list[Any], batch_size: int) -> list[list[Any]]:
    """Split a list into fixed-size batches.

    Input: items, batch_size (> 0). Output: list of sublists.
    Constraints: Raise ValueError if batch_size <= 0. Hint: range(0, len(items), batch_size).
    """
    if batch_size <= 0:
        raise ValueError("batch_size must be positive")
    return [items[i : i + batch_size] for i in range(0, len(items), batch_size)]


def ex_beg_025(record: dict[str, Any], required_keys: set[str]) -> list[str]:
    """Return sorted list of missing required keys from a record.

    Input: record (dict), required_keys (set[str]). Output: sorted list[str].
    Constraints: None values count as missing. Hint: Check k not in record or record[k] is None.
    """
    return sorted(k for k in required_keys if record.get(k) is None)


def ex_beg_026(text: str) -> bool:
    """Validate synthetic account ID format matching '^ACC-\\d{4,8}$'.

    Input: text (str). Output: bool.
    Constraints: Full-string match. Hint: re.fullmatch(...).
    """
    return bool(re.fullmatch(r"ACC-\d{4,8}", text))


def ex_beg_027(records: list[dict[str, Any]]) -> dict[str, int]:
    """Count transactions grouped by 'status'.

    Input: list of dicts with 'status'. Output: dict[str, int].
    Constraints: Use Counter. Hint: dict(Counter(r['status'] for r in records)).
    """
    return dict(Counter(str(r["status"]) for r in records))


def ex_beg_028(principal: Decimal, annual_rate: Decimal, days: int) -> Decimal:
    """Compute simple ACT/365 interest rounded half-even to 2 decimal places.

    Input: principal, annual_rate (Decimal), days (int). Output: Decimal.
    Constraints: Divide by Decimal('365'). Hint: (principal * annual_rate * days / 365).quantize(...).
    """
    return (principal * annual_rate * Decimal(days) / Decimal("365")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_EVEN
    )


def ex_beg_029(amount: Decimal, parts: int) -> list[Decimal]:
    """Split a Decimal amount into N parts so the sum equals amount to the exact penny.

    Input: amount (Decimal), parts (int > 0). Output: list[Decimal].
    Constraints: Put rounding remainder on the last part. Hint: base = (amount / parts).quantize(...).
    """
    if parts <= 0:
        raise ValueError("parts must be positive")
    base = (amount / Decimal(parts)).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
    res = [base] * (parts - 1)
    res.append((amount - sum(res, Decimal("0.00"))).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN))
    return res


def ex_beg_030(value: str | None, sentinels: set[str] | None = None) -> str | None:
    """Convert sentinel null strings ('', 'NULL', 'N/A') into Python None.

    Input: value (str | None). Output: cleaned str or None.
    Constraints: Strip whitespace before checking. Hint: check stripped.upper() in sentinels.
    """
    if value is None:
        return None
    nulls = sentinels or {"", "NULL", "N/A", "NONE"}
    cleaned = value.strip()
    return None if cleaned.upper() in nulls else cleaned


def ex_beg_031(rows: list[dict[str, Any]], allowed_currencies: set[str]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Partition rows into (valid, quarantined) based on currency allowlist.

    Input: rows, allowed_currencies. Output: (valid_list, quarantine_list).
    Constraints: Case-insensitive currency comparison. Hint: upper() in allowed_currencies.
    """
    valid, bad = [], []
    for r in rows:
        if str(r.get("currency", "")).upper() in allowed_currencies:
            valid.append(r)
        else:
            bad.append(r)
    return valid, bad


def ex_beg_032(source_sum: Decimal, target_sum: Decimal) -> Decimal:
    """Return reconciliation variance (source_sum - target_sum) quantized to 0.01.

    Input: source_sum, target_sum. Output: Decimal variance.
    Constraints: Exact Decimal subtraction. Hint: (source_sum - target_sum).quantize(...).
    """
    return (source_sum - target_sum).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)


def ex_beg_033(maker_id: str, checker_id: str) -> bool:
    """Enforce four-eyes check: maker and checker must be non-empty and distinct.

    Input: maker_id, checker_id (str). Output: bool.
    Constraints: Strip whitespace. Hint: bool(m and c and m != c).
    """
    m, c = maker_id.strip(), checker_id.strip()
    return bool(m and c and m != c)


def ex_beg_034(score: int) -> str:
    """Map KYC risk score (0-100) to LOW (<40), MEDIUM (40-74), or HIGH (>=75).

    Input: score (int). Output: tier str.
    Constraints: Raise ValueError if outside 0..100. Hint: if/elif/else.
    """
    if not 0 <= score <= 100:
        raise ValueError("Score must be between 0 and 100")
    if score >= 75:
        return "HIGH"
    if score >= 40:
        return "MEDIUM"
    return "LOW"


def ex_beg_035(bdate: date, table: str) -> str:
    """Build Hive-style partition path '<table>/year=YYYY/month=MM/day=DD'.

    Input: bdate (date), table (str). Output: path str.
    Constraints: Zero-pad month and day. Hint: f-string with :02d.
    """
    return f"{table}/year={bdate.year}/month={bdate.month:02d}/day={bdate.day:02d}"


def ex_beg_036(events: list[dict[str, Any]], watermark: int) -> list[dict[str, Any]]:
    """Return events strictly newer than the watermark timestamp.

    Input: events with int 'ts', watermark (int). Output: filtered list.
    Constraints: Strict > comparison. Hint: [e for e in events if e['ts'] > watermark].
    """
    return [e for e in events if int(e["ts"]) > watermark]


def ex_beg_037(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Sort transactions by Decimal amount descending, then txn_id ascending.

    Input: list of dicts with 'txn_id' and 'amount'. Output: sorted list.
    Constraints: Deterministic tie-breaking. Hint: key=lambda r: (-Decimal(str(r['amount'])), r['txn_id']).
    """
    return sorted(rows, key=lambda r: (-Decimal(str(r["amount"])), str(r["txn_id"])))


def ex_beg_038(ndjson_text: str) -> list[dict[str, Any]]:
    """Parse newline-delimited JSON (NDJSON) skipping blank lines.

    Input: ndjson_text (str). Output: list[dict].
    Constraints: Ignore whitespace-only lines. Hint: json.loads(line).
    """
    return [json.loads(line) for line in ndjson_text.splitlines() if line.strip()]


def ex_beg_039(values: list[Decimal]) -> Decimal:
    """Compute arithmetic mean of non-empty Decimal list quantized to 0.01.

    Input: list[Decimal]. Output: Decimal mean.
    Constraints: Raise ValueError on empty list. Hint: sum / Decimal(len(values)).
    """
    if not values:
        raise ValueError("Cannot average empty list")
    return (sum(values, Decimal("0.00")) / Decimal(len(values))).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_EVEN
    )


def ex_beg_040(filename: str) -> str:
    """Sanitize a report filename replacing unsafe characters with underscores.

    Input: filename (str). Output: safe filename str.
    Constraints: Keep alphanumeric, '-', '_', '.'. Hint: re.sub(r'[^A-Za-z0-9._-]', '_', filename).
    """
    return re.sub(r"[^A-Za-z0-9._-]", "_", filename)


def ex_beg_041(headers: dict[str, str], target: str) -> str | None:
    """Perform case-insensitive HTTP header lookup.

    Input: headers dict, target header name. Output: value or None.
    Constraints: Do not mutate headers dict. Hint: compare k.lower() == target.lower().
    """
    t = target.lower()
    for k, v in headers.items():
        if k.lower() == t:
            return v
    return None


def ex_beg_042(role: str, permission: str, matrix: dict[str, set[str]]) -> bool:
    """Check whether a role has the required permission in an RBAC matrix.

    Input: role, permission, matrix. Output: bool.
    Constraints: Unknown role returns False. Hint: permission in matrix.get(role, set()).
    """
    return permission in matrix.get(role, set())


def ex_beg_043(log_record: dict[str, Any], secret_keys: set[str]) -> dict[str, Any]:
    """Redact sensitive keys from a structured log dictionary without mutating input.

    Input: log_record, secret_keys. Output: redacted shallow copy.
    Constraints: Replace matching keys with '***REDACTED***'. Hint: dict comprehension.
    """
    lowered = {k.lower() for k in secret_keys}
    return {k: ("***REDACTED***" if k.lower() in lowered else v) for k, v in log_record.items()}


def ex_beg_044(hqla: Decimal, net_outflows: Decimal) -> Decimal:
    """Compute Liquidity Coverage Ratio (LCR %) = (hqla / net_outflows) * 100.

    Input: hqla, net_outflows (Decimal). Output: Decimal percentage quantized to 0.01.
    Constraints: Raise ValueError if net_outflows <= 0. Hint: (hqla / net_outflows * 100).quantize(...).
    """
    if net_outflows <= Decimal("0"):
        raise ValueError("net_outflows must be positive")
    return (hqla / net_outflows * Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)


def ex_beg_045(entries: list[tuple[str, Decimal]]) -> Decimal:
    """Compute net account balance from ('CREDIT'/'DEBIT', Decimal) tuples.

    Input: list of (side, amount) tuples. Output: Decimal balance.
    Constraints: CREDIT adds, DEBIT subtracts. Hint: iterate and accumulate.
    """
    bal = Decimal("0.00")
    for side, amt in entries:
        if side.upper() == "CREDIT":
            bal += amt
        elif side.upper() == "DEBIT":
            bal -= amt
        else:
            raise ValueError(f"Unknown side: {side}")
    return bal.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
