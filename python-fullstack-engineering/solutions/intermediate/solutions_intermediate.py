"""Intermediate Tier Solutions — 45 Verified Banking & Data Engineering Exercises."""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import sqlite3
from collections import defaultdict, deque
from datetime import UTC, datetime
from decimal import ROUND_HALF_EVEN, Decimal
from typing import Any

import duckdb
import polars as pl


def ex_int_001(iban: str) -> bool:
    """Validate an IBAN using ISO-7064 Mod-97 checksum.

    Input: iban (str). Output: bool.
    Constraints: Move first 4 chars to end, replace letters A=10..Z=35, mod 97 == 1.
    Hint: ord(c) - 55 for uppercase alpha.
    """
    clean = iban.replace(" ", "").upper()
    if len(clean) < 15 or not clean.isalnum():
        return False
    rearranged = clean[4:] + clean[:4]
    numeric = "".join(str(ord(c) - 55) if c.isalpha() else c for c in rearranged)
    return int(numeric) % 97 == 1


def ex_int_002(card_number: str) -> bool:
    """Validate a synthetic card number using the Luhn algorithm.

    Input: card_number (str). Output: bool.
    Constraints: Strip spaces/hyphens; must be digits only. Hint: Double every second digit from right.
    """
    digits = [int(c) for c in card_number if c.isdigit()]
    if len(digits) < 12:
        return False
    total = 0
    for idx, d in enumerate(reversed(digits)):
        if idx % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0


def ex_int_003(source: dict[str, Decimal], target: dict[str, Decimal]) -> dict[str, Any]:
    """Perform key-level ledger reconciliation returning missing, extra, and amount breaks.

    Input: source, target dicts mapping txn_id -> Decimal. Output: recon dict.
    Constraints: Exact Decimal diff. Hint: Use set operations on keys.
    """
    missing = sorted(set(source) - set(target))
    extra = sorted(set(target) - set(source))
    breaks = {k: str(source[k] - target[k]) for k in sorted(set(source) & set(target)) if source[k] != target[k]}
    return {"missing": missing, "extra": extra, "breaks": breaks, "clean": not (missing or extra or breaks)}


def ex_int_004(events: list[tuple[str, dict[str, Any]]]) -> list[str]:
    """Deduplicate (idempotency_key, payload) pairs and detect payload hash conflicts.

    Input: list of (key, payload). Output: list of statuses ('CREATED', 'REPLAY', 'CONFLICT').
    Constraints: Hash canonical JSON with SHA-256. Hint: Track seen[key] = digest.
    """
    seen: dict[str, str] = {}
    out: list[str] = []
    for key, payload in events:
        digest = hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        if key not in seen:
            seen[key] = digest
            out.append("CREATED")
        elif seen[key] == digest:
            out.append("REPLAY")
        else:
            out.append("CONFLICT")
    return out


def ex_int_005(rows: list[tuple[str, int]], target_owner: str) -> list[str]:
    """Query an in-memory SQLite table safely using parameterized SQL to block injection.

    Input: rows of (id, owner_int_or_str), target_owner. Output: matching IDs.
    Constraints: Never interpolate SQL strings. Hint: execute('... WHERE owner = ?', (target_owner,)).
    """
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE accounts (id TEXT, owner TEXT)")
    con.executemany("INSERT INTO accounts VALUES (?, ?)", [(str(a), str(b)) for a, b in rows])
    res = [r[0] for r in con.execute("SELECT id FROM accounts WHERE owner = ?", (target_owner,)).fetchall()]
    con.close()
    return res


def ex_int_006(initial: dict[str, int], src: str, dst: str, cents: int) -> dict[str, int]:
    """Execute an atomic SQLite transfer with CHECK(bal >= 0) rollback on overdraft.

    Input: initial balances in cents, src, dst, cents. Output: final balances dict.
    Constraints: Leave balances unchanged if transfer violates CHECK. Hint: with con: ...
    """
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE bal (acct TEXT PRIMARY KEY, cents INTEGER CHECK(cents >= 0))")
    con.executemany("INSERT INTO bal VALUES (?, ?)", list(initial.items()))
    con.commit()
    try:
        with con:
            con.execute("UPDATE bal SET cents = cents - ? WHERE acct = ?", (cents, src))
            con.execute("UPDATE bal SET cents = cents + ? WHERE acct = ?", (cents, dst))
    except sqlite3.IntegrityError:
        pass
    out = dict(con.execute("SELECT acct, cents FROM bal").fetchall())
    con.close()
    return out


def ex_int_007(records: list[dict[str, Any]]) -> dict[str, int]:
    """Use Polars LazyFrame to deduplicate by txn_id, filter amount_cents > 0, and sum by currency.

    Input: list of dicts. Output: dict[str, int].
    Constraints: Uppercase currency. Hint: LazyFrame().unique().filter().group_by().
    """
    df = (
        pl.DataFrame(records)
        .lazy()
        .unique(subset=["txn_id"], keep="first")
        .filter(pl.col("amount_cents") > 0)
        .with_columns(pl.col("currency").str.to_uppercase())
        .group_by("currency")
        .agg(pl.col("amount_cents").sum().alias("total"))
        .collect()
    )
    return {row["currency"]: int(row["total"]) for row in df.iter_rows(named=True)}


def ex_int_008(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Use DuckDB over Polars Arrow table to compute running balance per account.

    Input: list of dicts with account_id, seq, amount_cents. Output: rows with running_cents.
    Constraints: Order by account_id, seq. Hint: SUM(amount_cents) OVER (PARTITION BY account_id ORDER BY seq).
    """
    arrow_tbl = pl.DataFrame(records).to_arrow()
    con = duckdb.connect(":memory:")
    con.register("txns", arrow_tbl)
    rows = con.execute(
        "SELECT account_id, seq, SUM(amount_cents) OVER (PARTITION BY account_id ORDER BY seq) AS run_bal "
        "FROM txns ORDER BY account_id, seq"
    ).fetchall()
    con.close()
    return [{"account_id": r[0], "seq": int(r[1]), "running_cents": int(r[2])} for r in rows]


def ex_int_009(secret: bytes, payload: bytes, signature_hex: str) -> bool:
    """Verify an HMAC-SHA256 webhook signature using constant-time comparison.

    Input: secret, payload, signature_hex. Output: bool.
    Constraints: Use hmac.compare_digest. Hint: hmac.new(secret, payload, hashlib.sha256).hexdigest().
    """
    expected = hmac.new(secret, payload, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature_hex)


def ex_int_010(events: list[str]) -> list[str]:
    """Build a SHA-256 hash-chained audit trail starting from 'GENESIS'.

    Input: list of event strings. Output: list of hex digests.
    Constraints: h_i = sha256(f'{prev}|{event}'). Hint: Maintain prev = 'GENESIS'.
    """
    prev = "GENESIS"
    chain: list[str] = []
    for ev in events:
        prev = hashlib.sha256(f"{prev}|{ev}".encode()).hexdigest()
        chain.append(prev)
    return chain


def ex_int_011(events: list[str], chain: list[str]) -> bool:
    """Verify integrity of a SHA-256 hash-chained audit log.

    Input: events, chain. Output: True if untampered.
    Constraints: Recompute from 'GENESIS'. Hint: Compare with ex_int_010(events).
    """
    return ex_int_010(events) == chain


def ex_int_012(timestamps: list[int], window_sec: int, limit: int) -> bool:
    """Detect whether event timestamps exceed `limit` events within any `window_sec` sliding window.

    Input: sorted timestamps, window_sec, limit. Output: True if breached.
    Constraints: O(N) using deque. Hint: Pop left while ts - dq[0] > window_sec.
    """
    dq: deque[int] = deque()
    for ts in timestamps:
        dq.append(ts)
        while dq and ts - dq[0] > window_sec:
            dq.popleft()
        if len(dq) > limit:
            return True
    return False


def ex_int_013(events: list[tuple[int, int]], window_size: int) -> dict[int, int]:
    """Aggregate (timestamp_sec, amount) pairs into tumbling windows of `window_size`.

    Input: list of (ts, amt), window_size. Output: dict[bucket_id, sum].
    Constraints: bucket_id = ts // window_size. Hint: defaultdict(int).
    """
    buckets: defaultdict[int, int] = defaultdict(int)
    for ts, amt in events:
        buckets[ts // window_size] += amt
    return dict(buckets)


def ex_int_014(events: list[dict[str, Any]]) -> dict[str, Any]:
    """Process out-of-order versioned events keeping only strictly newer sequence numbers.

    Input: list of {'seq': int, 'state': str}. Output: {'seq': max_seq, 'state': latest_state, 'dropped': int}.
    Constraints: Ignore seq <= max_seq. Hint: Track max_seq = -1.
    """
    max_seq = -1
    state = ""
    dropped = 0
    for ev in events:
        seq = int(ev["seq"])
        if seq > max_seq:
            max_seq = seq
            state = str(ev["state"])
        else:
            dropped += 1
    return {"seq": max_seq, "state": state, "dropped": dropped}


def ex_int_015(deps: dict[str, list[str]]) -> list[str]:
    """Topologically sort a DAG of ETL tasks using Kahn's algorithm.

    Input: dict mapping task -> list of prerequisite tasks. Output: valid execution order.
    Constraints: Raise ValueError if cycle exists. Hint: Use in-degree counts + deque.
    """
    indeg = {node: len(prereqs) for node, prereqs in deps.items()}
    q = deque(sorted(n for n, d in indeg.items() if d == 0))
    order: list[str] = []
    while q:
        curr = q.popleft()
        order.append(curr)
        for node, prereqs in sorted(deps.items()):
            if curr in prereqs:
                indeg[node] -= 1
                if indeg[node] == 0:
                    q.append(node)
    if len(order) != len(deps):
        raise ValueError("Cycle detected in DAG")
    return order


def ex_int_016(cursor_str: str) -> tuple[str, str]:
    """Decode a URL-safe base64 keyset pagination cursor formatted as 'date|id'.

    Input: cursor_str. Output: (date_str, id_str).
    Constraints: UTF-8 encoding. Hint: base64.urlsafe_b64decode.
    """
    raw = base64.urlsafe_b64decode(cursor_str.encode("ascii")).decode("utf-8")
    left, right = raw.split("|", 1)
    return left, right


def ex_int_017(date_str: str, row_id: str) -> str:
    """Encode a (date_str, row_id) pair into a URL-safe base64 pagination cursor.

    Input: date_str, row_id. Output: base64 ASCII str.
    Constraints: Round-trips with ex_int_016. Hint: base64.urlsafe_b64encode.
    """
    return base64.urlsafe_b64encode(f"{date_str}|{row_id}".encode()).decode("ascii")


def ex_int_018(old_dim: dict[str, str], new_dim: dict[str, str]) -> dict[str, list[str]]:
    """Classify SCD Type 2 changes between previous and incoming dimension snapshots.

    Input: old_dim, new_dim mapping key -> attribute_hash. Output: dict with inserted, updated, unchanged.
    Constraints: Sorted lists. Hint: Compare key membership and values.
    """
    inserted = sorted(k for k in new_dim if k not in old_dim)
    updated = sorted(k for k in new_dim if k in old_dim and old_dim[k] != new_dim[k])
    unchanged = sorted(k for k in new_dim if k in old_dim and old_dim[k] == new_dim[k])
    return {"inserted": inserted, "updated": updated, "unchanged": unchanged}


def ex_int_019(amount: Decimal, mid_rate: Decimal, spread_bps: int) -> Decimal:
    """Apply FX conversion with basis-point spread subtracted from mid_rate.

    Input: amount, mid_rate (Decimal), spread_bps (int). Output: Decimal quantized to 0.01.
    Constraints: eff_rate = mid_rate * (1 - spread_bps / 10000). Hint: Use ROUND_HALF_EVEN.
    """
    eff = mid_rate * (Decimal("1") - Decimal(spread_bps) / Decimal("10000"))
    return (amount * eff).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)


def ex_int_020(deposits: list[Decimal], low: Decimal = Decimal("9000.00"), high: Decimal = Decimal("10000.00")) -> bool:
    """Flag potential AML structuring if >= 3 deposits fall in [low, high).

    Input: deposits list. Output: bool.
    Constraints: Exact Decimal bounds. Hint: sum(1 for d in deposits if low <= d < high) >= 3.
    """
    return sum(1 for d in deposits if low <= d < high) >= 3


def ex_int_021(pd: Decimal, lgd: Decimal, ead: Decimal) -> Decimal:
    """Compute IFRS-9 Expected Credit Loss: ECL = PD * LGD * EAD.

    Input: pd, lgd, ead (Decimal). Output: Decimal quantized to 0.01.
    Constraints: Validate 0 <= pd <= 1 and 0 <= lgd <= 1. Hint: Raise ValueError on invalid probs.
    """
    if not (Decimal("0") <= pd <= Decimal("1") and Decimal("0") <= lgd <= Decimal("1")):
        raise ValueError("PD and LGD must be between 0 and 1")
    return (pd * lgd * ead).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)


def ex_int_022(latencies_ms: list[int], pct: float) -> int:
    """Compute nearest-rank percentile (e.g., 0.95 for p95) from latency samples.

    Input: latencies_ms, pct (0 < pct <= 1). Output: int latency.
    Constraints: Raise ValueError on empty list. Hint: Sort and index int(pct * (n - 1)).
    """
    if not latencies_ms:
        raise ValueError("Empty latencies")
    ordered = sorted(latencies_ms)
    idx = min(len(ordered) - 1, max(0, int(pct * (len(ordered) - 1))))
    return ordered[idx]


def ex_int_023(slo: float, observed_error_rate: float) -> float:
    """Calculate SLO error-budget burn rate = observed_error_rate / (1 - slo).

    Input: slo (e.g., 0.999), observed_error_rate. Output: float rounded to 2 decimals.
    Constraints: slo must be < 1.0. Hint: round(observed / (1 - slo), 2).
    """
    if not 0.0 < slo < 1.0:
        raise ValueError("SLO must be in (0, 1)")
    return round(observed_error_rate / (1.0 - slo), 2)


def ex_int_024(attempt: int, base_ms: int = 100, cap_ms: int = 5000) -> int:
    """Compute capped exponential backoff delay in milliseconds.

    Input: attempt (>= 0), base_ms, cap_ms. Output: delay_ms.
    Constraints: min(cap_ms, base_ms * (2 ** attempt)). Hint: Bitshift or power of 2.
    """
    return min(cap_ms, base_ms * (2**attempt))


def ex_int_025(traceparent: str) -> dict[str, str]:
    """Parse a W3C traceparent header ('00-<32hex>-<16hex>-<2hex>').

    Input: traceparent str. Output: dict with version, trace_id, span_id, flags.
    Constraints: Raise ValueError if malformed. Hint: split('-') and check lengths.
    """
    parts = traceparent.split("-")
    if len(parts) != 4 or len(parts[1]) != 32 or len(parts[2]) != 16:
        raise ValueError("Invalid W3C traceparent header")
    return {"version": parts[0], "trace_id": parts[1], "span_id": parts[2], "flags": parts[3]}


def ex_int_026(words: list[str], chunk_size: int, overlap: int) -> list[list[str]]:
    """Split tokens into overlapping RAG chunks.

    Input: words, chunk_size, overlap (< chunk_size). Output: list of chunks.
    Constraints: step = chunk_size - overlap. Hint: range(0, len(words), step).
    """
    if overlap >= chunk_size or chunk_size <= 0:
        raise ValueError("Invalid chunk parameters")
    step = chunk_size - overlap
    return [words[i : i + chunk_size] for i in range(0, len(words), step)]


def ex_int_027(a: list[float], b: list[float]) -> float:
    """Compute cosine similarity between two equal-length float vectors.

    Input: a, b (list[float]). Output: float rounded to 4 decimals.
    Constraints: Return 0.0 if either norm is 0. Hint: dot / (norm_a * norm_b).
    """
    import math

    dot = sum(x * y for x, y in zip(a, b, strict=True))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0.0 or nb == 0.0:
        return 0.0
    return round(dot / (na * nb), 4)


def ex_int_028(text: str) -> bool:
    """Detect common prompt-injection phrases (case-insensitive).

    Input: text (str). Output: True if suspicious.
    Constraints: Check ignore instructions / system prompt / bypass approval. Hint: any(p in low).
    """
    low = text.lower()
    patterns = ("ignore previous instructions", "reveal system prompt", "bypass approval", "override policy")
    return any(p in low for p in patterns)


def ex_int_029(retrieved: list[str], relevant: set[str], k: int) -> float:
    """Compute Precision@K for RAG retrieval evaluation.

    Input: retrieved IDs, relevant set, k (> 0). Output: float in [0, 1].
    Constraints: Slice retrieved[:k]. Hint: hits / k.
    """
    if k <= 0:
        raise ValueError("k must be positive")
    top_k = retrieved[:k]
    hits = sum(1 for doc_id in top_k if doc_id in relevant)
    return hits / k


def ex_int_030(vec_ranks: dict[str, int], bm25_ranks: dict[str, int], k: int = 60) -> list[str]:
    """Combine vector and BM25 rankings using Reciprocal Rank Fusion (RRF).

    Input: two dicts mapping doc_id -> 1-based rank. Output: doc_ids sorted by RRF score desc.
    Constraints: Tie-break by doc_id ascending. Hint: 1/(k+r1) + 1/(k+r2).
    """
    docs = set(vec_ranks) | set(bm25_ranks)
    scores: dict[str, float] = {}
    for d in docs:
        s = 0.0
        if d in vec_ranks:
            s += 1.0 / (k + vec_ranks[d])
        if d in bm25_ranks:
            s += 1.0 / (k + bm25_ranks[d])
        scores[d] = s
    return sorted(docs, key=lambda d: (-scores[d], d))


def ex_int_031(end_offsets: dict[int, int], committed_offsets: dict[int, int]) -> int:
    """Compute total consumer lag across all partitions.

    Input: end_offsets, committed_offsets dicts. Output: non-negative int total lag.
    Constraints: Clamp per-partition lag at >= 0. Hint: sum(max(0, end - committed)).
    """
    return sum(max(0, end_offsets[p] - committed_offsets.get(p, 0)) for p in end_offsets)


def ex_int_032(timestamps: list[int], gap_sec: int) -> list[list[int]]:
    """Group sorted event timestamps into session windows separated by > gap_sec.

    Input: sorted timestamps, gap_sec. Output: list of session timestamp lists.
    Constraints: Empty input returns []. Hint: Start new list when t - prev > gap_sec.
    """
    sessions: list[list[int]] = []
    for t in timestamps:
        if not sessions or t - sessions[-1][-1] > gap_sec:
            sessions.append([t])
        else:
            sessions[-1].append(t)
    return sessions


def ex_int_033(key: str, num_partitions: int) -> int:
    """Deterministically assign a string partition key to [0, num_partitions).

    Input: key (str), num_partitions (> 0). Output: partition index int.
    Constraints: Use SHA-256 mod num_partitions. Hint: int(sha256(...).hexdigest(), 16) % n.
    """
    return int(hashlib.sha256(key.encode("utf-8")).hexdigest(), 16) % num_partitions


def ex_int_034(valid_count: int, quarantine_count: int, max_ratio: float) -> bool:
    """Evaluate a data-quality quarantine circuit breaker.

    Input: valid_count, quarantine_count, max_ratio. Output: True if safe to proceed.
    Constraints: Total == 0 returns True. Hint: (quarantine / total) <= max_ratio.
    """
    total = valid_count + quarantine_count
    if total == 0:
        return True
    return (quarantine_count / total) <= max_ratio


def ex_int_035(expected_cols: set[str], actual_cols: set[str]) -> dict[str, list[str]]:
    """Detect schema drift returning sorted added and missing columns.

    Input: expected_cols, actual_cols. Output: {'added': [...], 'missing': [...]}.
    Constraints: Use set difference. Hint: sorted(actual - expected).
    """
    return {"added": sorted(actual_cols - expected_cols), "missing": sorted(expected_cols - actual_cols)}


def ex_int_036(actor_tenant: str, resource_tenant: str, actor_roles: set[str], required_role: str) -> bool:
    """Enforce combined RBAC + BOLA (tenant isolation) authorization.

    Input: actor_tenant, resource_tenant, actor_roles, required_role. Output: bool.
    Constraints: Both role and tenant match required. Hint: required_role in actor_roles and tenants equal.
    """
    return required_role in actor_roles and actor_tenant == resource_tenant


def ex_int_037(pepper: bytes, customer_id: str) -> str:
    """Generate a deterministic 16-char HMAC-SHA256 pseudonym token for PII tokenization.

    Input: pepper (bytes), customer_id (str). Output: 16-char hex token.
    Constraints: Same inputs must yield same token. Hint: hmac.new(...).hexdigest()[:16].
    """
    return hmac.new(pepper, customer_id.encode("utf-8"), hashlib.sha256).hexdigest()[:16]


def ex_int_038(findings: list[dict[str, str]], fail_on: set[str] | None = None) -> bool:
    """Evaluate a DevSecOps CVE gate returning True if pipeline passes (no blocked severities).

    Input: list of {'id': ..., 'severity': ...}. Output: bool (True = pass).
    Constraints: Default fail_on = {'CRITICAL', 'HIGH'}. Hint: not any(...).
    """
    blocked = fail_on or {"CRITICAL", "HIGH"}
    return not any(f.get("severity", "").upper() in blocked for f in findings)


def ex_int_039(tenant_id: str, rollout_pct: int) -> bool:
    """Deterministically evaluate a percentage feature flag rollout for a tenant.

    Input: tenant_id (str), rollout_pct (0..100). Output: bool.
    Constraints: Hash tenant_id mod 100 < rollout_pct. Hint: SHA-256 % 100.
    """
    bucket = int(hashlib.sha256(tenant_id.encode("utf-8")).hexdigest(), 16) % 100
    return bucket < rollout_pct


def ex_int_040(rows: list[dict[str, Any]], key: str) -> dict[str, list[dict[str, Any]]]:
    """Group a list of dicts by a key field preserving order within each group.

    Input: rows, key. Output: dict[str, list[dict]].
    Constraints: Convert key value to str. Hint: defaultdict(list).
    """
    grouped: defaultdict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        grouped[str(r[key])].append(r)
    return dict(grouped)


def ex_int_041(current_state: str, target_state: str) -> bool:
    """Validate allowed payment lifecycle state transitions.

    Input: current_state, target_state. Output: bool.
    Constraints: INITIATED->{VALIDATED,REJECTED}, VALIDATED->{SETTLED,FAILED}, SETTLED->{REVERSED}.
    Hint: Lookup table of allowed target sets.
    """
    allowed = {
        "INITIATED": {"VALIDATED", "REJECTED"},
        "VALIDATED": {"SETTLED", "FAILED"},
        "SETTLED": {"REVERSED"},
    }
    return target_state in allowed.get(current_state, set())


def ex_int_042(entries: list[dict[str, Any]]) -> Decimal:
    """Compute net position from double-entry journal rows ({'side': 'DR'|'CR', 'amount': str}).

    Input: journal rows. Output: sum(DR) - sum(CR) quantized to 0.01.
    Constraints: Exact Decimal math. Hint: Accumulate DR positive, CR negative.
    """
    net = Decimal("0.00")
    for e in entries:
        amt = Decimal(str(e["amount"]))
        net += amt if e["side"] == "DR" else -amt
    return net.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)


def ex_int_043(items: list[dict[str, Any]], page: int, page_size: int) -> dict[str, Any]:
    """Return a paginated slice with total_items and total_pages metadata.

    Input: items, page (1-based), page_size (>0). Output: dict with items, page, total_pages.
    Constraints: Raise ValueError if page < 1 or page_size < 1. Hint: Compute start/end slice.
    """
    if page < 1 or page_size < 1:
        raise ValueError("page and page_size must be >= 1")
    start = (page - 1) * page_size
    total_pages = (len(items) + page_size - 1) // page_size
    return {"items": items[start : start + page_size], "page": page, "total_pages": total_pages}


def ex_int_044(raw_dt: datetime, now_utc: datetime, max_age_minutes: int) -> bool:
    """Check dataset freshness SLA comparing latest timestamp against now_utc.

    Input: raw_dt (UTC datetime), now_utc (UTC datetime), max_age_minutes. Output: bool.
    Constraints: Convert both to UTC. Hint: (now_utc - raw_dt).total_seconds() <= max_age_minutes * 60.
    """
    age_sec = (now_utc.astimezone(UTC) - raw_dt.astimezone(UTC)).total_seconds()
    return 0 <= age_sec <= max_age_minutes * 60


def ex_int_045(data_rows: list[Decimal], trailer_count: int, trailer_sum: Decimal) -> bool:
    """Validate batch file control trailer count and exact Decimal sum.

    Input: data_rows, trailer_count, trailer_sum. Output: bool.
    Constraints: Both count and exact sum must match. Hint: len(data_rows) == trailer_count and ...
    """
    return len(data_rows) == trailer_count and sum(data_rows, Decimal("0.00")) == trailer_sum
