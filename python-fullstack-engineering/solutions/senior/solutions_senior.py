"""Senior Tier Solutions — 40 Verified Banking & Data Engineering Exercises."""

from __future__ import annotations

import hashlib
import json
import sqlite3
from collections import defaultdict
from decimal import ROUND_HALF_EVEN, Decimal
from typing import Any

import duckdb
import polars as pl


def ex_sen_001(ledger: list[dict[str, Any]], gl_totals: dict[str, Decimal]) -> dict[str, Any]:
    """Reconcile sub-ledger entries rolled up by account_type against General Ledger control totals.

    Input: ledger rows ({account_type, amount}), gl_totals dict. Output: recon summary dict.
    Constraints: Exact Decimal math. Hint: Group sub-ledger by account_type and diff against gl_totals.
    """
    sub: defaultdict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
    for row in ledger:
        sub[row["account_type"]] += Decimal(str(row["amount"]))
    breaks = {
        k: str(sub.get(k, Decimal("0.00")) - gl_totals.get(k, Decimal("0.00")))
        for k in sorted(set(sub) | set(gl_totals))
        if sub.get(k, Decimal("0.00")) != gl_totals.get(k, Decimal("0.00"))
    }
    return {"reconciled": len(breaks) == 0, "breaks": breaks}


def ex_sen_002(orders: list[dict[str, Any]], balance_cap: Decimal) -> dict[str, Any]:
    """Process prioritized payment queue (URGENT before STANDARD) respecting liquidity cap.

    Input: orders ({id, priority, amount}), balance_cap. Output: {'settled': [...], 'queued': [...]}.
    Constraints: Stable order within same priority. Hint: Sort URGENT first, greedily settle.
    """
    rank = {"URGENT": 0, "STANDARD": 1}
    ordered = sorted(orders, key=lambda o: (rank.get(o["priority"], 2), o["id"]))
    rem = balance_cap
    settled, queued = [], []
    for o in ordered:
        amt = Decimal(str(o["amount"]))
        if amt <= rem:
            rem -= amt
            settled.append(o["id"])
        else:
            queued.append(o["id"])
    return {"settled": settled, "queued": queued, "remaining_liquidity": str(rem)}


def ex_sen_003(events: list[dict[str, Any]]) -> dict[str, Any]:
    """Build an append-only SQLite audit log with DELETE/UPDATE prevention triggers and verify tamper resistance.

    Input: list of {'actor': str, 'action': str}. Output: {'rows': int, 'update_blocked': bool, 'delete_blocked': bool}.
    Constraints: Use SQLite BEFORE UPDATE / BEFORE DELETE triggers. Hint: SELECT RAISE(ABORT, ...).
    """
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE audit (id INTEGER PRIMARY KEY, actor TEXT, action TEXT)")
    con.execute("CREATE TRIGGER no_upd BEFORE UPDATE ON audit BEGIN SELECT RAISE(ABORT, 'immutable'); END")
    con.execute("CREATE TRIGGER no_del BEFORE DELETE ON audit BEGIN SELECT RAISE(ABORT, 'immutable'); END")
    con.executemany("INSERT INTO audit (actor, action) VALUES (?, ?)", [(e["actor"], e["action"]) for e in events])
    upd_blocked = del_blocked = False
    try:
        con.execute("UPDATE audit SET action = 'tampered' WHERE id = 1")
    except sqlite3.IntegrityError:
        upd_blocked = True
    try:
        con.execute("DELETE FROM audit WHERE id = 1")
    except sqlite3.IntegrityError:
        del_blocked = True
    cnt = con.execute("SELECT COUNT(*) FROM audit").fetchone()[0]
    con.close()
    return {"rows": cnt, "update_blocked": upd_blocked, "delete_blocked": del_blocked}


def ex_sen_004(bronze_rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Run an end-to-end Bronze -> Silver -> Gold medallion pipeline in Polars + DuckDB.

    Input: raw bronze rows ({txn_id, acct, ccy, cents}). Output: {'silver_rows': int, 'gold': list[dict]}.
    Constraints: Dedup txn_id, filter cents > 0, aggregate Gold by ccy. Hint: Polars Lazy -> DuckDB.
    """
    silver = (
        pl.DataFrame(bronze_rows)
        .lazy()
        .unique(subset=["txn_id"], keep="first")
        .filter(pl.col("cents") > 0)
        .with_columns(pl.col("ccy").str.to_uppercase())
        .collect()
    )
    con = duckdb.connect(":memory:")
    con.register("silver", silver.to_arrow())
    gold = con.execute("SELECT ccy, COUNT(*) AS cnt, SUM(cents) AS vol FROM silver GROUP BY ccy ORDER BY ccy").fetchall()
    con.close()
    return {
        "silver_rows": silver.height,
        "gold": [{"ccy": r[0], "cnt": int(r[1]), "vol": int(r[2])} for r in gold],
    }


def ex_sen_005(current_rows: list[dict[str, Any]], incoming_rows: list[dict[str, Any]], as_of: str) -> list[dict[str, Any]]:
    """Apply an SCD Type 2 merge closing changed current rows and inserting new current versions.

    Input: current_rows ({id, attr, from, to, is_current}), incoming_rows ({id, attr}), as_of date str.
    Output: merged SCD2 table sorted by (id, from).
    Constraints: Unchanged rows stay untouched. Hint: Close old row with to=as_of, is_current=False.
    """
    result = [dict(r) for r in current_rows]
    active_by_id = {r["id"]: r for r in result if r["is_current"]}
    for inc in incoming_rows:
        existing = active_by_id.get(inc["id"])
        if existing is None:
            result.append({"id": inc["id"], "attr": inc["attr"], "from": as_of, "to": "9999-12-31", "is_current": True})
        elif existing["attr"] != inc["attr"]:
            existing["to"] = as_of
            existing["is_current"] = False
            result.append({"id": inc["id"], "attr": inc["attr"], "from": as_of, "to": "9999-12-31", "is_current": True})
    return sorted(result, key=lambda r: (r["id"], r["from"]))


def ex_sen_006(messages: list[dict[str, Any]], max_retries: int = 3) -> dict[str, list[str]]:
    """Route streaming messages to processed, retry, or dlq based on validity and retry_count.

    Input: list of {'id', 'valid', 'retries'}. Output: 3-way dict of IDs.
    Constraints: Invalid with retries >= max_retries -> dlq, else retry. Hint: Partition loop.
    """
    processed, retry, dlq = [], [], []
    for m in messages:
        if m["valid"]:
            processed.append(m["id"])
        elif int(m.get("retries", 0)) >= max_retries:
            dlq.append(m["id"])
        else:
            retry.append(m["id"])
    return {"processed": processed, "retry": retry, "dlq": dlq}


def ex_sen_007(txns: list[dict[str, Any]], velocity_limit: Decimal, count_limit: int) -> list[str]:
    """Flag accounts breaching either daily volume limit or transaction count limit.

    Input: txns ({account_id, amount}), velocity_limit, count_limit. Output: sorted flagged account IDs.
    Constraints: Exact Decimal sum. Hint: Track sum and count per account.
    """
    vol: defaultdict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
    cnt: defaultdict[str, int] = defaultdict(int)
    for t in txns:
        vol[t["account_id"]] += Decimal(str(t["amount"]))
        cnt[t["account_id"]] += 1
    return sorted(a for a in vol if vol[a] > velocity_limit or cnt[a] > count_limit)


def ex_sen_008(baseline_dist: dict[str, float], current_dist: dict[str, float]) -> float:
    """Compute Population Stability Index (PSI) to detect feature/data drift.

    Input: baseline_dist, current_dist mapping bucket -> proportion (>0). Output: float rounded to 4 decimals.
    Constraints: PSI = sum((curr - base) * ln(curr / base)). Hint: math.log.
    """
    import math

    psi = 0.0
    for k, b in baseline_dist.items():
        c = current_dist.get(k, 1e-6)
        b_safe = max(b, 1e-6)
        c_safe = max(c, 1e-6)
        psi += (c_safe - b_safe) * math.log(c_safe / b_safe)
    return round(psi, 4)


def ex_sen_009(schema_v1: dict[str, str], schema_v2: dict[str, str]) -> dict[str, Any]:
    """Check backward compatibility of schema evolution (no removed fields, no type changes).

    Input: schema_v1, schema_v2 mapping col -> type_str. Output: {'compatible': bool, 'breaking': list[str]}.
    Constraints: Adding new nullable columns is compatible. Hint: Check removed and changed types.
    """
    breaking: list[str] = []
    for col, dtype in schema_v1.items():
        if col not in schema_v2:
            breaking.append(f"removed:{col}")
        elif schema_v2[col] != dtype:
            breaking.append(f"type_changed:{col}")
    return {"compatible": len(breaking) == 0, "breaking": sorted(breaking)}


def ex_sen_010(claims: dict[str, Any], required_scopes: set[str], now_epoch: int) -> dict[str, Any]:
    """Validate OAuth2/JWT token expiry and required scopes.

    Input: claims ({exp, scopes}), required_scopes, now_epoch. Output: {'authorized': bool, 'reason': str}.
    Constraints: Check exp > now_epoch first, then scope subset. Hint: set(claims['scopes']).
    """
    if int(claims.get("exp", 0)) <= now_epoch:
        return {"authorized": False, "reason": "TOKEN_EXPIRED"}
    scopes = set(claims.get("scopes", []))
    if not required_scopes.issubset(scopes):
        return {"authorized": False, "reason": "INSUFFICIENT_SCOPE"}
    return {"authorized": True, "reason": "OK"}


def ex_sen_011(partitions: dict[int, int], consumers: list[str]) -> dict[str, list[int]]:
    """Assign Kafka partitions to consumers in balanced round-robin order.

    Input: partitions dict (id -> lag), consumers list. Output: dict[consumer, sorted partition IDs].
    Constraints: Sort partition IDs first. Hint: consumers[i % len(consumers)].
    """
    assignment: dict[str, list[int]] = {c: [] for c in consumers}
    for idx, pid in enumerate(sorted(partitions)):
        assignment[consumers[idx % len(consumers)]].append(pid)
    return assignment


def ex_sen_012(query_cost_gb: float, price_per_tb: Decimal = Decimal("5.00")) -> Decimal:
    """Estimate FinOps query cost in USD from scanned gigabytes.

    Input: query_cost_gb, price_per_tb. Output: Decimal rounded to 0.0001.
    Constraints: 1 TB = 1024 GB. Hint: Decimal(str(gb)) / Decimal('1024') * price_per_tb.
    """
    cost = Decimal(str(query_cost_gb)) / Decimal("1024") * price_per_tb
    return cost.quantize(Decimal("0.0001"), rounding=ROUND_HALF_EVEN)


def ex_sen_013(jobs: list[dict[str, Any]], max_slots: int) -> list[list[str]]:
    """Schedule batch jobs into waves respecting max_slots concurrency.

    Input: jobs ({id, slots}), max_slots. Output: list of wave job ID lists.
    Constraints: Greedy bin-packing preserving order. Hint: Start new wave when current + slots > max_slots.
    """
    waves: list[list[str]] = []
    curr_wave: list[str] = []
    used = 0
    for j in jobs:
        s = int(j["slots"])
        if curr_wave and used + s > max_slots:
            waves.append(curr_wave)
            curr_wave = [j["id"]]
            used = s
        else:
            curr_wave.append(j["id"])
            used += s
    if curr_wave:
        waves.append(curr_wave)
    return waves


def ex_sen_014(records: list[dict[str, Any]], pk: str) -> dict[str, Any]:
    """Compute Delta-style table statistics (row count, min/max pk, null counts per column).

    Input: records list, pk col name. Output: stats dict.
    Constraints: Handle empty records cleanly. Hint: Track nulls per column.
    """
    if not records:
        return {"row_count": 0, "min_pk": None, "max_pk": None, "nulls": {}}
    pks = [r[pk] for r in records if r.get(pk) is not None]
    cols = sorted({k for r in records for k in r})
    nulls = {c: sum(1 for r in records if r.get(c) is None) for c in cols}
    return {"row_count": len(records), "min_pk": min(pks), "max_pk": max(pks), "nulls": nulls}


def ex_sen_015(files_mb: list[int], target_mb: int = 128) -> dict[str, Any]:
    """Plan Delta Lake OPTIMIZE compaction bins to eliminate small-file proliferation.

    Input: list of file sizes in MB, target_mb. Output: {'input_files': int, 'output_files': int}.
    Constraints: Bin-pack sequentially up to target_mb. Hint: Track current bin sum.
    """
    if not files_mb:
        return {"input_files": 0, "output_files": 0}
    bins = 1
    curr = 0
    for sz in files_mb:
        if curr + sz > target_mb and curr > 0:
            bins += 1
            curr = sz
        else:
            curr += sz
    return {"input_files": len(files_mb), "output_files": bins}


def ex_sen_016(entries: list[dict[str, Any]]) -> dict[str, Any]:
    """Detect hot-key skew in a partition distribution (max_count / avg_count > 3.0).

    Input: entries with 'key'. Output: {'skewed': bool, 'hottest_key': str, 'skew_ratio': float}.
    Constraints: Round ratio to 2 decimals. Hint: Counter on key.
    """
    from collections import Counter

    counts = Counter(str(e["key"]) for e in entries)
    hottest, max_c = counts.most_common(1)[0]
    avg = len(entries) / len(counts)
    ratio = round(max_c / avg, 2)
    return {"skewed": ratio > 3.0, "hottest_key": hottest, "skew_ratio": ratio}


def ex_sen_017(keys: list[str], salt_buckets: int = 4) -> list[str]:
    """Apply deterministic salting ('<key>#<bucket>') to mitigate join skew.

    Input: keys list, salt_buckets. Output: salted keys list.
    Constraints: Bucket = idx % salt_buckets. Hint: enumerate(keys).
    """
    return [f"{k}#{idx % salt_buckets}" for idx, k in enumerate(keys)]


def ex_sen_018(alerts: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Deduplicate operational alerts by fingerprint keeping earliest first_seen and total count.

    Input: alerts ({fingerprint, ts}). Output: deduplicated list sorted by fingerprint.
    Constraints: Include 'count' and 'first_seen'. Hint: Group by fingerprint.
    """
    grouped: dict[str, list[int]] = defaultdict(list)
    for a in alerts:
        grouped[a["fingerprint"]].append(int(a["ts"]))
    return [
        {"fingerprint": fp, "first_seen": min(ts_list), "count": len(ts_list)}
        for fp, ts_list in sorted(grouped.items())
    ]


def ex_sen_019(error_rates: list[float], max_err: float = 0.01) -> dict[str, Any]:
    """Evaluate multi-stage canary rollout deciding PROMOTE or ROLLBACK.

    Input: list of stage error rates, max_err. Output: {'decision': str, 'failed_stage': int | None}.
    Constraints: Rollback immediately at first stage > max_err. Hint: Enumerate starting at 1.
    """
    for idx, err in enumerate(error_rates, start=1):
        if err > max_err:
            return {"decision": "ROLLBACK", "failed_stage": idx}
    return {"decision": "PROMOTE", "failed_stage": None}


def ex_sen_020(chunks: list[dict[str, Any]], query_terms: set[str]) -> list[str]:
    """Score RAG chunks by keyword overlap and return top 3 chunk IDs.

    Input: chunks ({id, text}), query_terms. Output: top 3 chunk IDs.
    Constraints: Case-insensitive token match, tie-break by id. Hint: len(tokens & query_terms).
    """
    q = {t.lower() for t in query_terms}
    scored = []
    for c in chunks:
        toks = set(str(c["text"]).lower().split())
        scored.append((len(toks & q), str(c["id"])))
    scored.sort(key=lambda x: (-x[0], x[1]))
    return [cid for _, cid in scored[:3]]


def ex_sen_021(ledger_rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Verify multi-currency trial balance ensuring every currency nets to 0.00 independently.

    Input: rows ({currency, side: 'DR'|'CR', amount}). Output: {'balanced': bool, 'imbalances': dict}.
    Constraints: Exact Decimal math. Hint: Accumulate per currency.
    """
    nets: defaultdict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
    for r in ledger_rows:
        amt = Decimal(str(r["amount"]))
        nets[r["currency"]] += amt if r["side"] == "DR" else -amt
    imbalances = {k: str(v) for k, v in nets.items() if v != Decimal("0.00")}
    return {"balanced": len(imbalances) == 0, "imbalances": imbalances}


def ex_sen_022(requests: list[dict[str, Any]], limit: int) -> dict[str, int]:
    """Compute per-tenant rate-limit allow/deny counts from a request stream.

    Input: requests ({tenant}), limit per tenant. Output: {'allowed': int, 'denied': int}.
    Constraints: Track seen count per tenant. Hint: defaultdict(int).
    """
    counts: defaultdict[str, int] = defaultdict(int)
    allowed = denied = 0
    for r in requests:
        t = str(r["tenant"])
        if counts[t] < limit:
            counts[t] += 1
            allowed += 1
        else:
            denied += 1
    return {"allowed": allowed, "denied": denied}


def ex_sen_023(dag_edges: list[tuple[str, str]], failed_node: str) -> list[str]:
    """Compute downstream blast radius (all transitive dependents) of a failed data asset.

    Input: list of (upstream, downstream) edges, failed_node. Output: sorted impacted downstream nodes.
    Constraints: BFS/DFS traversal excluding failed_node itself. Hint: Build adjacency map.
    """
    adj: defaultdict[str, list[str]] = defaultdict(list)
    for up, down in dag_edges:
        adj[up].append(down)
    visited: set[str] = set()
    stack = list(adj.get(failed_node, []))
    while stack:
        n = stack.pop()
        if n not in visited:
            visited.add(n)
            stack.extend(adj.get(n, []))
    return sorted(visited)


def ex_sen_024(secret_versions: list[dict[str, Any]], now_epoch: int) -> str:
    """Select the active non-expired secret version with the highest version number for zero-downtime rotation.

    Input: list of {'version': int, 'value': str, 'expires_at': int}, now_epoch. Output: active value str.
    Constraints: Raise ValueError if none active. Hint: Filter expires_at > now_epoch, take max version.
    """
    active = [s for s in secret_versions if int(s["expires_at"]) > now_epoch]
    if not active:
        raise ValueError("No active secret version available")
    return str(max(active, key=lambda s: int(s["version"]))["value"])


def ex_sen_025(records: list[dict[str, Any]], retention_days: int, current_day: int) -> dict[str, int]:
    """Enforce GDPR/regulatory retention policy separating retained vs. purged records.

    Input: records ({id, age_days}), retention_days, current_day (unused offset=0). Output: counts dict.
    Constraints: Purge where age_days > retention_days. Hint: Partition by age_days.
    """
    _ = current_day
    retained = sum(1 for r in records if int(r["age_days"]) <= retention_days)
    return {"retained": retained, "purged": len(records) - retained}


def ex_sen_026(sbom_pkgs: list[dict[str, str]], blocked_licenses: set[str]) -> dict[str, Any]:
    """Audit SBOM package licenses flagging any disallowed copyleft/restricted licenses.

    Input: list of {'name', 'license'}, blocked_licenses. Output: {'compliant': bool, 'violations': list[str]}.
    Constraints: Sorted package names. Hint: Filter license in blocked_licenses.
    """
    violations = sorted(p["name"] for p in sbom_pkgs if p["license"] in blocked_licenses)
    return {"compliant": len(violations) == 0, "violations": violations}


def ex_sen_027(events: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute Kafka exactly-once transactional commit ledger over Polars DataFrame.

    Input: events ({txn_id, committed: bool, cents: int}). Output: {'committed_cents': int, 'aborted_count': int}.
    Constraints: Sum only committed=True events. Hint: Polars filter.
    """
    df = pl.DataFrame(events)
    committed = int(df.filter(pl.col("committed"))["cents"].sum())
    aborted = int(df.filter(~pl.col("committed")).height)
    return {"committed_cents": committed, "aborted_count": aborted}


def ex_sen_028(metrics: list[dict[str, Any]]) -> dict[str, float]:
    """Compute DORA Change Failure Rate (%) and Mean Time to Restore (min).

    Input: deploys ({failed: bool, mttr_min: int}). Output: {'cfr_pct': float, 'mttr_min': float}.
    Constraints: Round to 2 decimals. Hint: Average mttr only over failed deploys.
    """
    failed = [m for m in metrics if m["failed"]]
    cfr = round((len(failed) / len(metrics)) * 100, 2) if metrics else 0.0
    mttr = round(sum(int(m["mttr_min"]) for m in failed) / len(failed), 2) if failed else 0.0
    return {"cfr_pct": cfr, "mttr_min": mttr}


def ex_sen_029(payload: dict[str, Any], schema_version: int) -> dict[str, Any]:
    """Upcast a v1 payment event payload to v2 canonical schema adding default currency='EUR' and schema_version=2.

    Input: payload dict, schema_version. Output: v2 payload dict.
    Constraints: Do not mutate input. Hint: Copy and set defaults if v1.
    """
    out = dict(payload)
    if schema_version == 1:
        out.setdefault("currency", "EUR")
        out["schema_version"] = 2
    else:
        out["schema_version"] = schema_version
    return out


def ex_sen_030(spans: list[dict[str, Any]]) -> dict[str, Any]:
    """Reconstruct the critical path (slowest root-to-leaf duration) from trace spans.

    Input: spans ({id, parent, ms}). Output: {'total_ms': int, 'slowest_span': str}.
    Constraints: Identify max ms span and total summed ms. Hint: max(spans, key=...).
    """
    slowest = max(spans, key=lambda s: int(s["ms"]))
    return {"total_ms": sum(int(s["ms"]) for s in spans), "slowest_span": str(slowest["id"])}


def ex_sen_031(buckets: dict[str, Decimal], stress_shocks: dict[str, Decimal]) -> Decimal:
    """Apply Basel liquidity stress haircut factors to HQLA asset buckets.

    Input: buckets ({tier: amount}), stress_shocks ({tier: haircut_pct e.g. 0.15}). Output: stressed HQLA Decimal.
    Constraints: value * (1 - haircut). Hint: Sum quantized results.
    """
    total = Decimal("0.00")
    for tier, amt in buckets.items():
        haircut = stress_shocks.get(tier, Decimal("0.00"))
        total += (amt * (Decimal("1") - haircut)).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
    return total


def ex_sen_032(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Build a deterministic Merkle-like batch root hash over sorted canonical record hashes.

    Input: records list. Output: {'root_hash': str, 'record_count': int}.
    Constraints: Order-independent across input permutation. Hint: Sort individual SHA-256 digests, then hash joined.
    """
    hashes = sorted(
        hashlib.sha256(json.dumps(r, sort_keys=True, separators=(",", ":")).encode()).hexdigest() for r in records
    )
    root = hashlib.sha256("|".join(hashes).encode()).hexdigest()
    return {"root_hash": root, "record_count": len(records)}


def ex_sen_033(table_columns: dict[str, list[str]], pii_patterns: set[str]) -> dict[str, list[str]]:
    """Scan a catalog of tables and classify columns matching PII naming patterns.

    Input: table_columns dict, pii_patterns set. Output: dict[table, sorted pii columns].
    Constraints: Substring match case-insensitive. Hint: any(p in col.lower()).
    """
    return {
        tbl: sorted(c for c in cols if any(p.lower() in c.lower() for p in pii_patterns))
        for tbl, cols in table_columns.items()
    }


def ex_sen_034(eval_cases: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute LLM evaluation pass rate across faithfulness and grounding checks.

    Input: list of {'faithful': bool, 'grounded': bool}. Output: {'pass_rate': float, 'passed': int}.
    Constraints: Both must be True to pass. Hint: Count both True / total.
    """
    passed = sum(1 for c in eval_cases if c["faithful"] and c["grounded"])
    rate = round(passed / len(eval_cases), 4) if eval_cases else 1.0
    return {"pass_rate": rate, "passed": passed}


def ex_sen_035(requests: list[dict[str, Any]], max_cost_usd: Decimal) -> list[str]:
    """Enforce AI token/cost budget guardrail approving requests until budget is exhausted.

    Input: requests ({id, est_cost}), max_cost_usd. Output: approved request IDs.
    Constraints: Exact Decimal comparison. Hint: Track remaining budget.
    """
    rem = max_cost_usd
    approved = []
    for r in requests:
        c = Decimal(str(r["est_cost"]))
        if c <= rem:
            rem -= c
            approved.append(r["id"])
    return approved


def ex_sen_036(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Compute 3-row moving average amount_cents per account using DuckDB window frame.

    Input: records ({account_id, seq, amount_cents}). Output: rows with ma3 float rounded to 2 decimals.
    Constraints: ROWS BETWEEN 2 PRECEDING AND CURRENT ROW. Hint: DuckDB over Polars Arrow.
    """
    con = duckdb.connect(":memory:")
    con.register("r", pl.DataFrame(records).to_arrow())
    rows = con.execute(
        "SELECT account_id, seq, ROUND(AVG(amount_cents) OVER "
        "(PARTITION BY account_id ORDER BY seq ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS ma3 "
        "FROM r ORDER BY account_id, seq"
    ).fetchall()
    con.close()
    return [{"account_id": r[0], "seq": int(r[1]), "ma3": float(r[2])} for r in rows]


def ex_sen_037(endpoints: list[dict[str, Any]]) -> dict[str, Any]:
    """Validate Zero-Trust API posture: TLS required, auth required, no wildcard CORS.

    Input: list of {'path', 'tls', 'auth', 'cors'}. Output: {'compliant': bool, 'violations': list[str]}.
    Constraints: Flag any endpoint violating any rule. Hint: Check tls and auth and cors != '*'.
    """
    bad = [e["path"] for e in endpoints if not (e["tls"] and e["auth"] and e["cors"] != "*")]
    return {"compliant": len(bad) == 0, "violations": sorted(bad)}


def ex_sen_038(dr_rto_min: int, dr_rpo_min: int, actual_restore_min: int, backup_interval_min: int) -> bool:
    """Verify Disaster Recovery compliance against RTO and RPO targets.

    Input: four ints. Output: True if actual_restore <= RTO and backup_interval <= RPO.
    Constraints: Both bounds inclusive. Hint: Simple conjunction.
    """
    return actual_restore_min <= dr_rto_min and backup_interval_min <= dr_rpo_min


def ex_sen_039(shards: dict[str, int], new_item_weight: int) -> str:
    """Select least-loaded shard for balanced multi-tenant placement.

    Input: shards dict (shard_id -> current_load), new_item_weight. Output: chosen shard_id.
    Constraints: Tie-break by shard_id ascending. Hint: min(shards, key=lambda k: (shards[k], k)).
    """
    _ = new_item_weight
    return min(shards, key=lambda k: (shards[k], k))


def ex_sen_040(control_results: dict[str, bool]) -> dict[str, Any]:
    """Compute regulatory release readiness gate across mandatory banking controls.

    Input: dict mapping control_id -> passed bool. Output: {'release_ready': bool, 'failed_controls': list[str]}.
    Constraints: Zero failed controls required for release_ready=True. Hint: Collect False keys.
    """
    failed = sorted(k for k, ok in control_results.items() if not ok)
    return {"release_ready": len(failed) == 0, "failed_controls": failed}
