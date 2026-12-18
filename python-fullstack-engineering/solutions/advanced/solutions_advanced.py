"""Advanced Tier Solutions — 40 Verified Banking & Data Engineering Exercises."""

from __future__ import annotations

import asyncio
import hashlib
import json
import sqlite3
from collections import defaultdict
from datetime import UTC, datetime
from decimal import ROUND_HALF_EVEN, Decimal
from typing import Any

import duckdb
import jwt
import polars as pl
from cryptography.fernet import Fernet


def ex_adv_001(secret: str, sub: str, role: str, ttl_sec: int = 300) -> dict[str, Any]:
    """Mint and verify an HS256 JWT with expiry and return decoded claims.

    Input: secret (>=32 chars), sub, role, ttl_sec. Output: decoded claims dict.
    Constraints: Must include 'exp'. Hint: jwt.encode / jwt.decode.
    """
    now = int(datetime.now(UTC).timestamp())
    tok = jwt.encode({"sub": sub, "role": role, "exp": now + ttl_sec}, secret, algorithm="HS256")
    return dict(jwt.decode(tok, secret, algorithms=["HS256"]))


def ex_adv_002(plaintext: str) -> dict[str, Any]:
    """Perform authenticated symmetric encryption/decryption roundtrip with Fernet.

    Input: plaintext (str). Output: {'ciphertext': str, 'plaintext': str, 'matches': bool}.
    Constraints: Generate fresh key per call. Hint: Fernet(Fernet.generate_key()).
    """
    f = Fernet(Fernet.generate_key())
    ct = f.encrypt(plaintext.encode("utf-8"))
    pt = f.decrypt(ct).decode("utf-8")
    return {"ciphertext": ct.decode("ascii"), "plaintext": pt, "matches": pt == plaintext}


def ex_adv_003(items: list[int], concurrency: int = 3) -> list[int]:
    """Process items asynchronously with a bounded asyncio.Semaphore preserving order.

    Input: items (list[int]), concurrency (int > 0). Output: list of doubled ints.
    Constraints: Use asyncio.Semaphore. Hint: asyncio.gather with semaphore context.
    """

    async def _run() -> list[int]:
        sem = asyncio.Semaphore(concurrency)

        async def _work(x: int) -> int:
            async with sem:
                await asyncio.sleep(0)
                return x * 2

        return list(await asyncio.gather(*(_work(x) for x in items)))

    return asyncio.run(_run())


def ex_adv_004(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Run Polars LazyFrame + DuckDB top-account aggregation returning top 3 accounts.

    Input: list of dicts with txn_id, account_id, amount_cents. Output: top 3 list.
    Constraints: Deduplicate txn_id, keep amount_cents > 0. Hint: Polars -> Arrow -> DuckDB.
    """
    silver = pl.DataFrame(records).lazy().unique(subset=["txn_id"], keep="first").filter(pl.col("amount_cents") > 0).collect()
    con = duckdb.connect(":memory:")
    con.register("s", silver.to_arrow())
    rows = con.execute(
        "SELECT account_id, SUM(amount_cents) AS total FROM s GROUP BY account_id ORDER BY total DESC, account_id ASC LIMIT 3"
    ).fetchall()
    con.close()
    return [{"account_id": r[0], "total_cents": int(r[1])} for r in rows]


def ex_adv_005(txns: list[dict[str, Any]], fx_rates: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Perform an ASOF join in Polars matching each transaction to the latest prior FX rate.

    Input: txns ({ts, amt}), fx_rates ({ts, rate}). Output: list of dicts with rate attached.
    Constraints: Sort by ts before join_asof. Hint: join_asof(..., strategy='backward').
    """
    t_df = pl.DataFrame(txns).sort("ts")
    f_df = pl.DataFrame(fx_rates).sort("ts")
    return t_df.join_asof(f_df, on="ts", strategy="backward").to_dicts()


def ex_adv_006(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Implement SQLite optimistic concurrency update returning whether version matched.

    Input: rows of (id, bal, ver). Output: dict showing first update succeeded and stale update rejected.
    Constraints: WHERE id = ? AND ver = ?. Hint: Check cursor.rowcount.
    """
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE acct (id TEXT PRIMARY KEY, bal INTEGER, ver INTEGER)")
    con.executemany("INSERT INTO acct VALUES (?, ?, ?)", [(r["id"], r["bal"], r["ver"]) for r in rows])
    first = con.execute("UPDATE acct SET bal = bal + 100, ver = ver + 1 WHERE id = ? AND ver = ?", (rows[0]["id"], rows[0]["ver"])).rowcount
    stale = con.execute("UPDATE acct SET bal = bal + 100, ver = ver + 1 WHERE id = ? AND ver = ?", (rows[0]["id"], rows[0]["ver"])).rowcount
    con.close()
    return {"first_ok": first == 1, "stale_rejected": stale == 0}


def ex_adv_007(steps: list[str], fail_step: str | None = None) -> dict[str, Any]:
    """Execute a Saga with reverse-order compensations on step failure.

    Input: steps list, optional fail_step. Output: {'status': ..., 'log': [...]}.
    Constraints: Compensate completed steps in LIFO order. Hint: reversed(completed).
    """
    completed: list[str] = []
    log: list[str] = []
    for step in steps:
        if step == fail_step:
            log.append(f"FAIL:{step}")
            for done in reversed(completed):
                log.append(f"COMPENSATE:{done}")
            return {"status": "COMPENSATED", "log": log}
        log.append(f"DO:{step}")
        completed.append(step)
    return {"status": "COMPLETED", "log": log}


def ex_adv_008(events: list[dict[str, Any]]) -> dict[str, Any]:
    """Project an event-sourced ledger stream into current balances per account.

    Input: list of {'type': 'DEPOSIT'|'WITHDRAW', 'account_id': str, 'amount': str}. Output: balances dict.
    Constraints: Use Decimal. Hint: defaultdict(lambda: Decimal('0.00')).
    """
    bal: defaultdict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
    for e in events:
        amt = Decimal(str(e["amount"]))
        bal[e["account_id"]] += amt if e["type"] == "DEPOSIT" else -amt
    return {k: str(v.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)) for k, v in bal.items()}


def ex_adv_009(failures: list[bool], threshold: int = 3) -> dict[str, Any]:
    """Simulate a circuit breaker transitioning CLOSED -> OPEN after `threshold` consecutive failures.

    Input: list of booleans (True=fail, False=success), threshold. Output: final state and trips count.
    Constraints: Reset consecutive counter on success. Hint: Track consecutive failures.
    """
    consec = 0
    state = "CLOSED"
    for failed in failures:
        if state == "OPEN":
            break
        if failed:
            consec += 1
            if consec >= threshold:
                state = "OPEN"
        else:
            consec = 0
    return {"state": state, "consecutive_failures": consec}


def ex_adv_010(capacity: int, requests: int) -> list[bool]:
    """Simulate a fixed token-bucket rate limiter without refill.

    Input: capacity, requests. Output: list of booleans (True=allowed, False=throttled).
    Constraints: First `capacity` requests allowed. Hint: Decrement remaining tokens.
    """
    rem = capacity
    out: list[bool] = []
    for _ in range(requests):
        if rem > 0:
            rem -= 1
            out.append(True)
        else:
            out.append(False)
    return out


def ex_adv_011(amount_breaks: dict[str, Decimal], tolerance: Decimal) -> dict[str, list[str]]:
    """Partition reconciliation breaks into auto_cleared (<= tolerance) and escalated (> tolerance).

    Input: amount_breaks dict, tolerance Decimal. Output: {'auto_cleared': [...], 'escalated': [...]}.
    Constraints: Use abs(diff). Hint: sorted list comprehensions.
    """
    return {
        "auto_cleared": sorted(k for k, v in amount_breaks.items() if abs(v) <= tolerance),
        "escalated": sorted(k for k, v in amount_breaks.items() if abs(v) > tolerance),
    }


def ex_adv_012(amount: Decimal, maker_id: str, checker_ids: list[str]) -> bool:
    """Enforce tiered maker-checker approval: >= 100000 needs 2 distinct non-maker checkers, else 1.

    Input: amount, maker_id, checker_ids. Output: bool.
    Constraints: Exclude maker_id from valid checkers. Hint: {c for c in checker_ids if c and c != maker_id}.
    """
    valid = {c for c in checker_ids if c and c != maker_id}
    needed = 2 if amount >= Decimal("100000.00") else 1
    return len(valid) >= needed


def ex_adv_013(rows: list[dict[str, Any]], rules: dict[str, Any]) -> dict[str, Any]:
    """Evaluate weighted data-quality rules returning pass rate and critical block flag.

    Input: rows, rules dict with min_amount Decimal. Output: scorecard dict.
    Constraints: Compute pass_rate in [0, 1]. Hint: Count passing rows / total.
    """
    min_amt = Decimal(str(rules.get("min_amount", "0.00")))
    passed = sum(1 for r in rows if Decimal(str(r["amount"])) > min_amt)
    rate = passed / len(rows) if rows else 1.0
    return {"pass_rate": round(rate, 4), "blocked": rate < 0.95}


def ex_adv_014(txns: list[dict[str, Any]], watermark: int, allowed_lateness: int) -> dict[str, list[str]]:
    """Classify streaming events into on_time, late_accepted, and dropped_dlq.

    Input: txns ({id, ts}), watermark, allowed_lateness. Output: 3-way dict of IDs.
    Constraints: ts >= watermark -> on_time; >= watermark - allowed_lateness -> late_accepted. Hint: if/elif/else.
    """
    on_time, late, dropped = [], [], []
    for t in txns:
        ts = int(t["ts"])
        if ts >= watermark:
            on_time.append(t["id"])
        elif ts >= watermark - allowed_lateness:
            late.append(t["id"])
        else:
            dropped.append(t["id"])
    return {"on_time": on_time, "late_accepted": late, "dropped_dlq": dropped}


def ex_adv_015(entries: list[dict[str, Any]]) -> dict[str, Any]:
    """Implement a transactional outbox buffer committing entries and outbox events atomically.

    Input: list of payment dicts. Output: {'committed': int, 'outbox_pending': int}.
    Constraints: Every committed entry produces exactly one outbox event. Hint: Append to both lists.
    """
    committed, outbox = [], []
    for e in entries:
        committed.append(e)
        outbox.append({"event_id": f"evt-{e['id']}", "published": False})
    return {"committed": len(committed), "outbox_pending": sum(1 for o in outbox if not o["published"])}


def ex_adv_016(weights: dict[str, Decimal], total: Decimal) -> dict[str, Decimal]:
    """Allocate a total Decimal proportionally by weights ensuring penny-exact sum parity.

    Input: weights dict, total Decimal. Output: dict[key, Decimal].
    Constraints: Put any rounding residual on the last sorted key. Hint: Quantize each, adjust last.
    """
    w_sum = sum(weights.values(), Decimal("0"))
    keys = sorted(weights)
    alloc: dict[str, Decimal] = {}
    running = Decimal("0.00")
    for k in keys[:-1]:
        share = (total * weights[k] / w_sum).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
        alloc[k] = share
        running += share
    alloc[keys[-1]] = (total - running).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
    return alloc


def ex_adv_017(principal: Decimal, annual_rate: Decimal, months: int) -> list[dict[str, str]]:
    """Generate a fixed-principal loan amortization schedule with monthly interest.

    Input: principal, annual_rate, months. Output: list of monthly dicts.
    Constraints: Exact Decimal math. Hint: monthly_rate = annual_rate / 12.
    """
    m_rate = annual_rate / Decimal("12")
    p_pay = (principal / Decimal(months)).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
    rem = principal
    sched = []
    for m in range(1, months + 1):
        interest = (rem * m_rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
        paid_p = rem if m == months else p_pay
        rem = (rem - paid_p).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
        sched.append({"month": str(m), "principal": str(paid_p), "interest": str(interest), "remaining": str(rem)})
    return sched


def ex_adv_018(records: list[dict[str, Any]]) -> dict[str, int]:
    """Apply CDC compaction (c/u/d operations) to compute the final active record count and state.

    Input: list of {'op': 'c'|'u'|'d', 'id': str, 'val': int}. Output: active dict[id, val].
    Constraints: Delete removes key if present. Hint: Iterate in order.
    """
    state: dict[str, int] = {}
    for r in records:
        if r["op"] in {"c", "u"}:
            state[str(r["id"])] = int(r["val"])
        elif r["op"] == "d":
            state.pop(str(r["id"]), None)
    return state


def ex_adv_019(nodes: dict[str, list[str]]) -> list[list[str]]:
    """Group a DAG into parallel execution levels (layers).

    Input: dict mapping node -> prerequisite list. Output: list of sorted levels.
    Constraints: Nodes with all prereqs completed run in same level. Hint: Iterative peeling.
    """
    remaining = {k: set(v) for k, v in nodes.items()}
    levels: list[list[str]] = []
    while remaining:
        ready = sorted(k for k, deps in remaining.items() if not deps)
        if not ready:
            raise ValueError("Cycle detected")
        levels.append(ready)
        for r in ready:
            del remaining[r]
        for deps in remaining.values():
            deps.difference_update(ready)
    return levels


def ex_adv_020(answer: str, source_numbers: set[str]) -> dict[str, Any]:
    """Verify numeric grounding of an LLM answer against allowed source numbers.

    Input: answer text, source_numbers set. Output: {'grounded': bool, 'ungrounded': list[str]}.
    Constraints: Extract decimal numbers via regex. Hint: re.findall(r'\\b\\d+\\.\\d{2}\\b', answer).
    """
    import re

    found = set(re.findall(r"\b\d+\.\d{2}\b", answer))
    ungrounded = sorted(found - source_numbers)
    return {"grounded": len(ungrounded) == 0, "ungrounded": ungrounded}


def ex_adv_021(docs: list[str], char_budget: int) -> list[str]:
    """Pack retrieved RAG documents greedily within a character budget.

    Input: docs list, char_budget. Output: selected docs list.
    Constraints: Preserve input order. Hint: Track used_chars.
    """
    kept, used = [], 0
    for d in docs:
        if used + len(d) <= char_budget:
            kept.append(d)
            used += len(d)
    return kept


def ex_adv_022(tool_name: str, allowlist: set[str], is_mutating: bool, human_approved: bool) -> bool:
    """Enforce governed AI agent tool execution policy.

    Input: tool_name, allowlist, is_mutating, human_approved. Output: bool.
    Constraints: Tool must be allowlisted; mutating tools require human_approved=True. Hint: Boolean check.
    """
    if tool_name not in allowlist:
        return False
    return (not is_mutating) or human_approved


def ex_adv_023(sql_text: str, allowed_tables: set[str]) -> bool:
    """Validate read-only SQL query safety: must start with SELECT, no mutating keywords, table allowlisted.

    Input: sql_text, allowed_tables. Output: bool.
    Constraints: Block DROP, DELETE, UPDATE, INSERT, ;. Hint: Uppercase token check.
    """
    up = sql_text.strip().upper()
    if not up.startswith("SELECT ") or ";" in up:
        return False
    if any(bad in up for bad in ("DROP ", "DELETE ", "UPDATE ", "INSERT ", "ALTER ")):
        return False
    return any(f"FROM {t.upper()}" in up for t in allowed_tables)


def ex_adv_024(records: list[dict[str, Any]], key_fields: tuple[str, ...]) -> list[dict[str, Any]]:
    """Attach a deterministic 16-char SHA-256 surrogate key to each record.

    Input: records, key_fields. Output: new list with 'sk' added.
    Constraints: Do not mutate input dicts. Hint: '|'.join(str(r[f]) for f in key_fields).
    """
    out = []
    for r in records:
        raw = "|".join(str(r[f]) for f in key_fields).encode("utf-8")
        out.append({**r, "sk": hashlib.sha256(raw).hexdigest()[:16]})
    return out


def ex_adv_025(batches: list[list[dict[str, Any]]]) -> dict[str, Any]:
    """Process micro-batches with checkpointing, resuming from last committed batch index.

    Input: list of batches. Output: {'batches': int, 'rows': int, 'checkpoint': int}.
    Constraints: Checkpoint updates after each batch. Hint: Enumerate batches.
    """
    rows = 0
    ckpt = -1
    for idx, batch in enumerate(batches):
        rows += len(batch)
        ckpt = idx
    return {"batches": len(batches), "rows": rows, "checkpoint": ckpt}


def ex_adv_026(positions: list[dict[str, Any]]) -> dict[str, str]:
    """Aggregate portfolio exposure hierarchically by desk and overall bank total.

    Input: list of {'desk': str, 'exposure': str}. Output: dict with per-desk totals + 'TOTAL'.
    Constraints: Exact Decimal math. Hint: defaultdict(lambda: Decimal('0.00')).
    """
    by_desk: defaultdict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
    for p in positions:
        by_desk[p["desk"]] += Decimal(str(p["exposure"]))
    total = sum(by_desk.values(), Decimal("0.00"))
    out = {k: str(v.quantize(Decimal("0.01"))) for k, v in by_desk.items()}
    out["TOTAL"] = str(total.quantize(Decimal("0.01")))
    return out


def ex_adv_027(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Pivot currency totals per account using Polars.

    Input: rows of {account_id, currency, amount_cents}. Output: pivoted list of dicts.
    Constraints: Fill missing currencies with 0. Hint: df.pivot(...).fill_null(0).
    """
    df = pl.DataFrame(rows).pivot(on="currency", index="account_id", values="amount_cents", aggregate_function="sum").fill_null(0)
    return df.sort("account_id").to_dicts()


def ex_adv_028(log_lines: list[str]) -> dict[str, int]:
    """Parse JSONL structured logs and count occurrences per log level.

    Input: list of JSON strings. Output: dict[level, count].
    Constraints: Skip malformed lines safely. Hint: try json.loads.
    """
    counts: defaultdict[str, int] = defaultdict(int)
    for line in log_lines:
        try:
            obj = json.loads(line)
            counts[str(obj.get("level", "UNKNOWN"))] += 1
        except json.JSONDecodeError:
            counts["MALFORMED"] += 1
    return dict(counts)


def ex_adv_029(rates: dict[str, Decimal], amount: Decimal, src_ccy: str, dst_ccy: str) -> Decimal:
    """Triangulate FX conversion through USD when direct pair is unavailable.

    Input: rates dict (e.g. 'EURUSD', 'GBPUSD'), amount, src_ccy, dst_ccy. Output: Decimal quantized to 0.01.
    Constraints: Direct pair first, else src->USD->dst. Hint: Use ROUND_HALF_EVEN.
    """
    if src_ccy == dst_ccy:
        return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
    direct = f"{src_ccy}{dst_ccy}"
    if direct in rates:
        return (amount * rates[direct]).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
    usd = amount * rates[f"{src_ccy}USD"]
    return (usd / rates[f"{dst_ccy}USD"]).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)


def ex_adv_030(entries: list[dict[str, Any]], ttl_sec: int, now_epoch: int) -> dict[str, Any]:
    """Evict expired idempotency records older than ttl_sec.

    Input: entries ({key, created_at}), ttl_sec, now_epoch. Output: {'active': [...], 'evicted': int}.
    Constraints: Keep where now_epoch - created_at <= ttl_sec. Hint: Filter list.
    """
    active = [e["key"] for e in entries if now_epoch - int(e["created_at"]) <= ttl_sec]
    return {"active": active, "evicted": len(entries) - len(active)}


def ex_adv_031(values: list[float], z_threshold: float = 2.0) -> list[float]:
    """Detect statistical anomalies where |x - mean| / std > z_threshold.

    Input: list of floats, z_threshold. Output: list of anomalous values.
    Constraints: Return [] if std == 0 or len < 2. Hint: Compute population mean & std.
    """
    import math

    if len(values) < 2:
        return []
    mean = sum(values) / len(values)
    var = sum((v - mean) ** 2 for v in values) / len(values)
    std = math.sqrt(var)
    if std == 0.0:
        return []
    return [v for v in values if abs(v - mean) / std > z_threshold]


def ex_adv_032(commits: list[str]) -> dict[str, list[str]]:
    """Categorize Conventional Commits into feat, fix, sec, and other.

    Input: list of commit messages. Output: categorized dict.
    Constraints: Match prefix before ':'. Hint: startswith checks.
    """
    out: dict[str, list[str]] = {"feat": [], "fix": [], "sec": [], "other": []}
    for c in commits:
        prefix = c.split(":", 1)[0].strip().lower()
        out[prefix if prefix in out else "other"].append(c)
    return out


def ex_adv_033(services: dict[str, str]) -> dict[str, Any]:
    """Aggregate dependency health checks into HEALTHY, DEGRADED, or DOWN.

    Input: dict mapping dep -> 'UP'|'DOWN'. Output: {'status': str, 'down': list[str]}.
    Constraints: All UP -> HEALTHY, all DOWN -> DOWN, mixed -> DEGRADED. Hint: Check counts.
    """
    down = sorted(k for k, v in services.items() if v != "UP")
    if not down:
        status = "HEALTHY"
    elif len(down) == len(services):
        status = "DOWN"
    else:
        status = "DEGRADED"
    return {"status": status, "down": down}


def ex_adv_034(raw_text: str) -> str:
    """Redact emails and synthetic IBANs from free-form text prior to LLM invocation.

    Input: raw_text. Output: redacted str.
    Constraints: Replace emails with '[EMAIL]' and IBANs with '[IBAN]'. Hint: re.sub.
    """
    import re

    out = re.sub(r"[\w.+-]+@[\w-]+\.[\w.-]+", "[EMAIL]", raw_text)
    return re.sub(r"\b[A-Z]{2}\d{2}[A-Z0-9]{11,30}\b", "[IBAN]", out)


def ex_adv_035(schema: dict[str, type], record: dict[str, Any]) -> list[str]:
    """Validate a record against a typed schema contract returning list of error messages.

    Input: schema dict, record dict. Output: list of error strings (empty = valid).
    Constraints: Check presence and isinstance. Hint: Iterate schema.items().
    """
    errors: list[str] = []
    for field_name, expected_type in schema.items():
        if field_name not in record:
            errors.append(f"missing:{field_name}")
        elif not isinstance(record[field_name], expected_type):
            errors.append(f"type_mismatch:{field_name}")
    return errors


def ex_adv_036(events: list[dict[str, Any]], key_field: str = "account_id", partitions: int = 8) -> dict[int, list[str]]:
    """Route events across partitions preserving per-key ordering.

    Input: events with 'id' and key_field. Output: dict[partition, list[event_id]].
    Constraints: Deterministic SHA-256 partition assignment. Hint: defaultdict(list).
    """
    routed: defaultdict[int, list[str]] = defaultdict(list)
    for e in events:
        p = int(hashlib.sha256(str(e[key_field]).encode()).hexdigest(), 16) % partitions
        routed[p].append(str(e["id"]))
    return dict(routed)


def ex_adv_037(sla_minutes: int, observed_minutes: list[int]) -> dict[str, Any]:
    """Evaluate batch pipeline SLA attainment percentage and breach count.

    Input: sla_minutes, observed_minutes list. Output: {'attainment_pct': float, 'breaches': int}.
    Constraints: observed <= sla_minutes counts as met. Hint: Round to 2 decimals.
    """
    breaches = sum(1 for m in observed_minutes if m > sla_minutes)
    met = len(observed_minutes) - breaches
    pct = round((met / len(observed_minutes)) * 100, 2) if observed_minutes else 100.0
    return {"attainment_pct": pct, "breaches": breaches}


def ex_adv_038(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Enrich payment rows with fee tier (LOW/MED/HIGH) using DuckDB CASE expression.

    Input: list of {'id': str, 'cents': int}. Output: enriched rows ordered by id.
    Constraints: >=100000 HIGH, >=10000 MED, else LOW. Hint: DuckDB over Polars Arrow.
    """
    con = duckdb.connect(":memory:")
    con.register("p", pl.DataFrame(rows).to_arrow())
    out = con.execute(
        "SELECT id, cents, CASE WHEN cents >= 100000 THEN 'HIGH' WHEN cents >= 10000 THEN 'MED' ELSE 'LOW' END AS tier "
        "FROM p ORDER BY id"
    ).fetchall()
    con.close()
    return [{"id": r[0], "cents": int(r[1]), "tier": r[2]} for r in out]


def ex_adv_039(prev_hash: str, action: str, actor: str, payload: dict[str, Any]) -> str:
    """Compute next tamper-evident SHA-256 audit link from canonical payload JSON.

    Input: prev_hash, action, actor, payload. Output: 64-char hex digest.
    Constraints: Canonical JSON with sort_keys=True. Hint: hashlib.sha256.
    """
    body = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(f"{prev_hash}|{action}|{actor}|{body}".encode()).hexdigest()


def ex_adv_040(balances: dict[str, Decimal], transfers: list[tuple[str, str, Decimal]]) -> dict[str, str]:
    """Execute a batch of transfers atomically: commit all or rollback all on any overdraft.

    Input: balances dict, list of (src, dst, amount). Output: final string balances.
    Constraints: No partial commits allowed. Hint: Stage on copy, commit only if all succeed.
    """
    staged = dict(balances)
    for src, dst, amt in transfers:
        if staged.get(src, Decimal("0.00")) < amt:
            return {k: str(v.quantize(Decimal("0.01"))) for k, v in balances.items()}
        staged[src] -= amt
        staged[dst] = staged.get(dst, Decimal("0.00")) + amt
    return {k: str(v.quantize(Decimal("0.01"))) for k, v in staged.items()}
