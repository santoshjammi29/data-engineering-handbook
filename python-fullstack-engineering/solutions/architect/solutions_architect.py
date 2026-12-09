"""Architect Tier Solutions — 35 Verified Enterprise Banking & Lakehouse Architecture Exercises."""

from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from decimal import ROUND_HALF_EVEN, Decimal
from typing import Any


def ex_arc_001(regions: list[dict[str, Any]], target_rpo_sec: int) -> dict[str, Any]:
    """Select active-active vs. active-passive multi-region DR topology based on RPO and replication lag.

    Input: regions ({name, lag_sec, healthy}), target_rpo_sec. Output: architecture recommendation dict.
    Constraints: Active-active if >=2 healthy regions within RPO. Hint: Filter healthy & lag <= target_rpo_sec.
    """
    eligible = [r["name"] for r in regions if r["healthy"] and int(r["lag_sec"]) <= target_rpo_sec]
    mode = "ACTIVE_ACTIVE" if len(eligible) >= 2 else "ACTIVE_PASSIVE"
    return {"mode": mode, "eligible_regions": sorted(eligible)}


def ex_arc_002(data_residency_rules: dict[str, str], customer_country: str, storage_region: str) -> bool:
    """Enforce sovereign data-residency routing policy (e.g., EU->eu-west, IN->in-central).

    Input: rules dict, customer_country, storage_region. Output: True if compliant.
    Constraints: Unmapped countries default to allowed. Hint: Check rules.get(country).
    """
    required = data_residency_rules.get(customer_country)
    return required is None or required == storage_region


def ex_arc_003(domains: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Audit Data Mesh domain products for required SLA, owner, and schema contract metadata.

    Input: dict mapping domain -> metadata dict. Output: {'compliant': bool, 'missing': dict}.
    Constraints: Required keys: {'owner', 'sla_minutes', 'schema_version'}. Hint: Set difference per domain.
    """
    req = {"owner", "sla_minutes", "schema_version"}
    missing = {d: sorted(req - set(meta)) for d, meta in domains.items() if not req.issubset(meta)}
    return {"compliant": len(missing) == 0, "missing": missing}


def ex_arc_004(daily_gb: float, retention_days: int, compression_ratio: float = 0.25) -> dict[str, Any]:
    """Model Medallion (Bronze/Silver/Gold) storage footprint and monthly ADLS/S3 cost.

    Input: daily_gb, retention_days, compression_ratio. Output: {'total_tb': float, 'monthly_usd': str}.
    Constraints: Assume 3x medallion multiplier before compression and $20/TB-month. Hint: Decimal for USD.
    """
    total_gb = daily_gb * retention_days * 3.0 * compression_ratio
    total_tb = round(total_gb / 1024.0, 3)
    cost = (Decimal(str(total_tb)) * Decimal("20.00")).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
    return {"total_tb": total_tb, "monthly_usd": str(cost)}


def ex_arc_005(workload: dict[str, Any]) -> str:
    """Recommend compute engine (DUCKDB_SINGLE_NODE, POLARS_WORKER, SPARK_PHOTON) by data volume and SLA.

    Input: workload ({data_gb: float, distributed_join: bool}). Output: engine str.
    Constraints: >200GB or distributed_join -> SPARK_PHOTON; <=20GB -> DUCKDB_SINGLE_NODE; else POLARS_WORKER.
    Hint: Decision tree.
    """
    gb = float(workload["data_gb"])
    if gb > 200.0 or workload.get("distributed_join"):
        return "SPARK_PHOTON"
    if gb <= 20.0:
        return "DUCKDB_SINGLE_NODE"
    return "POLARS_WORKER"


def ex_arc_006(throughput_rps: int, avg_payload_kb: int, retention_hours: int) -> dict[str, Any]:
    """Size Kafka topic partitions and disk footprint for peak payment throughput.

    Input: throughput_rps, avg_payload_kb, retention_hours. Output: {'partitions': int, 'storage_gb': float}.
    Constraints: 1 partition per 1000 RPS (min 3), RF=3. Hint: math.ceil.
    """
    import math

    parts = max(3, math.ceil(throughput_rps / 1000))
    total_kb = throughput_rps * avg_payload_kb * retention_hours * 3600 * 3
    return {"partitions": parts, "storage_gb": round(total_kb / (1024 * 1024), 2)}


def ex_arc_007(services: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute composite end-to-end SLA availability for serial vs. parallel redundant services.

    Input: list of {'name', 'sla': float, 'mode': 'SERIAL'|'PARALLEL'}. Output: {'composite_sla': float}.
    Constraints: Serial multiplies SLAs; parallel computes 1 - (1 - sla)^2. Hint: Round to 6 decimals.
    """
    avail = 1.0
    for s in services:
        p = float(s["sla"])
        avail *= p if s["mode"] == "SERIAL" else (1.0 - (1.0 - p) ** 2)
    return {"composite_sla": round(avail, 6)}


def ex_arc_008(tables: dict[str, list[str]]) -> dict[str, Any]:
    """Validate Medallion layer dependency direction (Bronze -> Silver -> Gold, zero backward edges).

    Input: dict mapping layer ('bronze'|'silver'|'gold') -> list of upstream layers read.
    Output: {'valid': bool, 'violations': list[str]}.
    Constraints: bronze reads none; silver reads bronze/silver; gold reads silver/gold. Hint: Check rank order.
    """
    rank = {"bronze": 0, "silver": 1, "gold": 2}
    violations = []
    for layer, upstreams in tables.items():
        for up in upstreams:
            if rank[up] > rank[layer]:
                violations.append(f"{layer}<-{up}")
    return {"valid": len(violations) == 0, "violations": sorted(violations)}


def ex_arc_009(access_requests: list[dict[str, Any]], policy: dict[str, set[str]]) -> dict[str, Any]:
    """Evaluate Unity Catalog / ABAC column-masking & row-filter access decisions.

    Input: requests ({principal_role, classification}), policy ({role: allowed_classifications}).
    Output: {'allowed': int, 'masked_or_denied': int}.
    Constraints: Exact classification match in role allowlist. Hint: Count allowed vs denied.
    """
    allowed = sum(1 for r in access_requests if r["classification"] in policy.get(r["principal_role"], set()))
    return {"allowed": allowed, "masked_or_denied": len(access_requests) - allowed}


def ex_arc_010(legacy_calls: int, modern_calls: int) -> dict[str, Any]:
    """Track Strangler Fig legacy core-banking migration progress percentage.

    Input: legacy_calls, modern_calls. Output: {'migrated_pct': float, 'cutover_ready': bool}.
    Constraints: cutover_ready when migrated_pct >= 95.0. Hint: modern / total * 100.
    """
    total = legacy_calls + modern_calls
    pct = round((modern_calls / total) * 100, 2) if total else 0.0
    return {"migrated_pct": pct, "cutover_ready": pct >= 95.0}


def ex_arc_011(shadow_diffs: list[dict[str, Any]]) -> dict[str, Any]:
    """Evaluate shadow-mode parity between legacy and new settlement engines before cutover.

    Input: list of {'txn_id', 'legacy_amt', 'new_amt'}. Output: {'parity_pct': float, 'mismatches': list[str]}.
    Constraints: Exact Decimal equality. Hint: Compare Decimal(legacy) == Decimal(new).
    """
    mismatches = [d["txn_id"] for d in shadow_diffs if Decimal(str(d["legacy_amt"])) != Decimal(str(d["new_amt"]))]
    pct = round(((len(shadow_diffs) - len(mismatches)) / len(shadow_diffs)) * 100, 2) if shadow_diffs else 100.0
    return {"parity_pct": pct, "mismatches": sorted(mismatches)}


def ex_arc_012(tenants: list[dict[str, Any]]) -> dict[str, list[str]]:
    """Assign tenants to isolation tiers (DEDICATED_CELL vs. POOLED_RLS) based on regulatory tier and volume.

    Input: tenants ({id, regulated_tier1: bool, daily_txns: int}). Output: {'DEDICATED_CELL': [...], 'POOLED_RLS': [...]}.
    Constraints: Tier-1 regulated or >= 1_000_000 daily txns -> DEDICATED_CELL. Hint: Partition loop.
    """
    dedicated, pooled = [], []
    for t in tenants:
        if t["regulated_tier1"] or int(t["daily_txns"]) >= 1_000_000:
            dedicated.append(t["id"])
        else:
            pooled.append(t["id"])
    return {"DEDICATED_CELL": sorted(dedicated), "POOLED_RLS": sorted(pooled)}


def ex_arc_013(events: list[dict[str, Any]]) -> dict[str, Any]:
    """Validate CQRS eventual consistency lag between write-side sequence and read-side projection.

    Input: list of {'write_seq': int, 'read_seq': int}. Output: {'max_lag': int, 'within_sla': bool}.
    Constraints: within_sla if max_lag <= 5. Hint: max(w - r).
    """
    max_lag = max((int(e["write_seq"]) - int(e["read_seq"]) for e in events), default=0)
    return {"max_lag": max_lag, "within_sla": max_lag <= 5}


def ex_arc_014(controls: list[dict[str, Any]]) -> dict[str, float]:
    """Compute regulatory framework coverage percentage per standard (BCBS-239, DORA, PCI-DSS).

    Input: list of {'framework', 'implemented': bool}. Output: dict[framework, pct].
    Constraints: Round to 2 decimals. Hint: Group by framework.
    """
    by_fw: defaultdict[str, list[bool]] = defaultdict(list)
    for c in controls:
        by_fw[c["framework"]].append(bool(c["implemented"]))
    return {fw: round((sum(vals) / len(vals)) * 100, 2) for fw, vals in by_fw.items()}


def ex_arc_015(pipelines: list[dict[str, Any]]) -> dict[str, Any]:
    """Identify FinOps cost optimization candidates (idle clusters or >30% over-provisioned compute).

    Input: list of {'name', 'cpu_util_pct', 'monthly_usd'}. Output: {'candidates': list[str], 'est_savings': str}.
    Constraints: Candidate if cpu_util_pct < 30; est savings = 40% of candidate spend. Hint: Decimal math.
    """
    cands = [p for p in pipelines if float(p["cpu_util_pct"]) < 30.0]
    savings = sum((Decimal(str(p["monthly_usd"])) * Decimal("0.40") for p in cands), Decimal("0.00")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_EVEN
    )
    return {"candidates": sorted(p["name"] for p in cands), "est_savings": str(savings)}


def ex_arc_016(api_contracts: dict[str, set[str]], consumers: dict[str, set[str]]) -> dict[str, list[str]]:
    """Perform consumer-driven contract impact analysis before deprecating API fields.

    Input: api_contracts ({endpoint: deprecated_fields}), consumers ({consumer: used_fields}).
    Output: dict[consumer, sorted impacted fields].
    Constraints: Only include consumers with non-empty intersection. Hint: Set intersection.
    """
    all_deprecated = set().union(*api_contracts.values()) if api_contracts else set()
    impacted = {}
    for consumer, used in consumers.items():
        hit = sorted(used & all_deprecated)
        if hit:
            impacted[consumer] = hit
    return impacted


def ex_arc_017(nodes: list[str], key: str) -> str:
    """Route a key to a storage node using deterministic rendezvous (HRW) hashing.

    Input: nodes list, key str. Output: winning node str.
    Constraints: Maximize sha256(f'{node}:{key}'). Hint: max(nodes, key=...).
    """
    return max(nodes, key=lambda n: hashlib.sha256(f"{n}:{key}".encode()).hexdigest())


def ex_arc_018(threats: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Prioritize STRIDE threat model entries by risk score = likelihood * impact descending.

    Input: list of {'id', 'likelihood': int, 'impact': int}. Output: sorted list with 'risk_score'.
    Constraints: Tie-break by id ascending. Hint: Sort by (-score, id).
    """
    enriched = [{**t, "risk_score": int(t["likelihood"]) * int(t["impact"])} for t in threats]
    return sorted(enriched, key=lambda x: (-x["risk_score"], x["id"]))


def ex_arc_019(models: list[dict[str, Any]]) -> dict[str, Any]:
    """Select governed LLM routing tier (LOCAL_SMALL vs. CLOUD_FRONTIER) enforcing PII boundary.

    Input: list of {'id', 'contains_restricted_pii': bool, 'complexity': 'LOW'|'HIGH'}.
    Output: dict mapping id -> chosen model tier.
    Constraints: Restricted PII MUST stay on LOCAL_PRIVATE regardless of complexity. Hint: Check PII first.
    """
    routes = {}
    for m in models:
        if m["contains_restricted_pii"]:
            routes[m["id"]] = "LOCAL_PRIVATE"
        elif m["complexity"] == "HIGH":
            routes[m["id"]] = "CLOUD_FRONTIER"
        else:
            routes[m["id"]] = "CLOUD_FAST"
    return routes


def ex_arc_020(tables: list[dict[str, Any]]) -> dict[str, list[str]]:
    """Recommend Delta Liquid Clustering keys vs. Partitioning based on table size and cardinality.

    Input: list of {'name', 'size_gb': float, 'high_cardinality_filters': bool}.
    Output: {'LIQUID_CLUSTERING': [...], 'STANDARD': [...]}.
    Constraints: >= 100GB or high_cardinality_filters -> LIQUID_CLUSTERING. Hint: Partition loop.
    """
    lc, std = [], []
    for t in tables:
        if float(t["size_gb"]) >= 100.0 or t["high_cardinality_filters"]:
            lc.append(t["name"])
        else:
            std.append(t["name"])
    return {"LIQUID_CLUSTERING": sorted(lc), "STANDARD": sorted(std)}


def ex_arc_021(keys_age_days: dict[str, int], max_age_days: int = 90) -> dict[str, Any]:
    """Audit KMS encryption key rotation compliance across environments.

    Input: keys_age_days dict, max_age_days. Output: {'compliant': bool, 'overdue': list[str]}.
    Constraints: Overdue if age > max_age_days. Hint: Sorted filter.
    """
    overdue = sorted(k for k, age in keys_age_days.items() if age > max_age_days)
    return {"compliant": len(overdue) == 0, "overdue": overdue}


def ex_arc_022(sla_tiers: dict[str, int], observed_p99_ms: dict[str, int]) -> dict[str, Any]:
    """Evaluate multi-tier API latency SLO compliance across Gold/Silver/Bronze services.

    Input: sla_tiers ({svc: max_ms}), observed_p99_ms ({svc: actual_ms}). Output: compliance report.
    Constraints: Breach when actual > max. Hint: Compare per service.
    """
    breaches = sorted(s for s, limit in sla_tiers.items() if observed_p99_ms.get(s, 0) > limit)
    return {"all_met": len(breaches) == 0, "breaches": breaches}


def ex_arc_023(events: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute immutable audit-log Merkle checkpoint manifest for regulatory submission.

    Input: events list. Output: {'count': int, 'manifest_sha256': str}.
    Constraints: Canonical JSON serialization. Hint: hashlib.sha256.
    """
    raw = json.dumps(events, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return {"count": len(events), "manifest_sha256": hashlib.sha256(raw).hexdigest()}


def ex_arc_024(dependencies: dict[str, list[str]]) -> dict[str, Any]:
    """Identify single points of failure (high fan-in nodes referenced by >= 3 downstream services).

    Input: dict mapping service -> list of upstream dependencies. Output: {'spofs': list[str]}.
    Constraints: Count inbound references per upstream. Hint: Counter over all upstream lists.
    """
    from collections import Counter

    fan_in = Counter(up for ups in dependencies.values() for up in ups)
    return {"spofs": sorted(n for n, c in fan_in.items() if c >= 3)}


def ex_arc_025(batch_sla_min: int, stream_sla_sec: int, required_freshness_sec: int) -> str:
    """Select ingestion architecture (STREAMING_KAFKA, MICROBATCH_AUTOLOADER, SCHEDULED_BATCH) by freshness SLA.

    Input: three ints. Output: architecture str.
    Constraints: <= stream_sla_sec -> STREAMING_KAFKA; <= batch_sla_min*60 -> MICROBATCH_AUTOLOADER; else SCHEDULED_BATCH.
    Hint: Threshold check.
    """
    if required_freshness_sec <= stream_sla_sec:
        return "STREAMING_KAFKA"
    if required_freshness_sec <= batch_sla_min * 60:
        return "MICROBATCH_AUTOLOADER"
    return "SCHEDULED_BATCH"


def ex_arc_026(monthly_budget: Decimal, actual_spend: dict[str, Decimal]) -> dict[str, Any]:
    """Compute FinOps chargeback variance and trigger alert if spend exceeds 90% of budget.

    Input: monthly_budget, actual_spend ({team: Decimal}). Output: {'total': str, 'utilization_pct': float, 'alert': bool}.
    Constraints: Exact Decimal sum. Hint: total / budget * 100.
    """
    total = sum(actual_spend.values(), Decimal("0.00")).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
    util = round(float(total / monthly_budget * Decimal("100")), 2)
    return {"total": str(total), "utilization_pct": util, "alert": util >= 90.0}


def ex_arc_027(zones: list[dict[str, Any]]) -> dict[str, Any]:
    """Validate Zero-Trust network segmentation ensuring private endpoints and no public DB ingress.

    Input: zones ({name, private_endpoint: bool, public_db_ingress: bool}). Output: {'secure': bool, 'findings': list[str]}.
    Constraints: Both private_endpoint=True and public_db_ingress=False required. Hint: Filter violations.
    """
    bad = sorted(z["name"] for z in zones if not z["private_endpoint"] or z["public_db_ingress"])
    return {"secure": len(bad) == 0, "findings": bad}


def ex_arc_028(producers: dict[str, str], consumers: dict[str, str]) -> dict[str, Any]:
    """Audit event schema version compatibility between producers and consumers (major version must match).

    Input: producers ({topic: 'v2.1'}), consumers ({topic: 'v2.0'}). Output: {'compatible': bool, 'mismatches': list[str]}.
    Constraints: Compare major version before '.'. Hint: split('.')[0].
    """
    mismatches = sorted(
        t for t in set(producers) & set(consumers) if producers[t].split(".")[0] != consumers[t].split(".")[0]
    )
    return {"compatible": len(mismatches) == 0, "mismatches": mismatches}


def ex_arc_029(read_qps: int, write_qps: int) -> str:
    """Recommend database scaling pattern (READ_REPLICAS, SHARDING, SINGLE_PRIMARY) from read/write QPS.

    Input: read_qps, write_qps. Output: pattern str.
    Constraints: write_qps > 5000 -> SHARDING; read_qps > 10000 -> READ_REPLICAS; else SINGLE_PRIMARY.
    Hint: Check write_qps first.
    """
    if write_qps > 5000:
        return "SHARDING"
    if read_qps > 10000:
        return "READ_REPLICAS"
    return "SINGLE_PRIMARY"


def ex_arc_030(golden_signals: dict[str, float]) -> dict[str, Any]:
    """Compute overall platform operational resilience score (0-100) from golden signals.

    Input: {'availability': 0..1, 'error_rate': 0..1, 'p95_ratio': <=1 ideal}. Output: {'score': float, 'tier': str}.
    Constraints: Tier GREEN >= 90, AMBER >= 75, RED < 75. Hint: Weighted formula clamped to [0, 100].
    """
    score = (
        golden_signals["availability"] * 60.0
        + (1.0 - golden_signals["error_rate"]) * 25.0
        + max(0.0, 1.0 - max(0.0, golden_signals["p95_ratio"] - 1.0)) * 15.0
    )
    score = round(min(100.0, max(0.0, score)), 2)
    tier = "GREEN" if score >= 90.0 else "AMBER" if score >= 75.0 else "RED"
    return {"score": score, "tier": tier}


def ex_arc_031(models_registry: list[dict[str, Any]]) -> dict[str, Any]:
    """Validate AI Model Risk Management (SR 11-7) governance gate before production promotion.

    Input: models ({id, validated: bool, bias_tested: bool, owner_signed: bool}).
    Output: {'approved': list[str], 'blocked': list[str]}.
    Constraints: All three flags must be True. Hint: Partition loop.
    """
    approved = sorted(m["id"] for m in models_registry if m["validated"] and m["bias_tested"] and m["owner_signed"])
    blocked = sorted(m["id"] for m in models_registry if m["id"] not in set(approved))
    return {"approved": approved, "blocked": blocked}


def ex_arc_032(lineage_edges: list[tuple[str, str]], target_report: str) -> list[str]:
    """Trace upstream BCBS-239 regulatory report lineage back to all source tables.

    Input: edges (src, dst), target_report. Output: sorted upstream ancestors.
    Constraints: Reverse graph traversal excluding target_report. Hint: Build reverse adjacency list.
    """
    rev: defaultdict[str, list[str]] = defaultdict(list)
    for src, dst in lineage_edges:
        rev[dst].append(src)
    visited: set[str] = set()
    stack = list(rev.get(target_report, []))
    while stack:
        n = stack.pop()
        if n not in visited:
            visited.add(n)
            stack.extend(rev.get(n, []))
    return sorted(visited)


def ex_arc_033(outage_cost_per_min: Decimal, annual_downtime_min: int, ha_upgrade_cost: Decimal) -> dict[str, Any]:
    """Evaluate ROI of high-availability architecture upgrade against expected outage loss.

    Input: outage_cost_per_min, annual_downtime_min, ha_upgrade_cost. Output: {'expected_loss': str, 'recommend_upgrade': bool}.
    Constraints: Recommend if expected_loss > ha_upgrade_cost. Hint: Exact Decimal math.
    """
    loss = (outage_cost_per_min * Decimal(annual_downtime_min)).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
    return {"expected_loss": str(loss), "recommend_upgrade": loss > ha_upgrade_cost}


def ex_arc_034(change_windows: list[dict[str, Any]]) -> list[str]:
    """Identify eligible low-risk maintenance windows (traffic_pct < 15 and no_settlement_cutoff).

    Input: list of {'window', 'traffic_pct', 'no_settlement_cutoff'}. Output: sorted eligible window names.
    Constraints: Both conditions required. Hint: Filter list.
    """
    return sorted(w["window"] for w in change_windows if float(w["traffic_pct"]) < 15.0 and w["no_settlement_cutoff"])


def ex_arc_035(pillar_scores: dict[str, int]) -> dict[str, Any]:
    """Evaluate Well-Architected Banking Platform readiness across 6 pillars (each 0-100).

    Input: dict of pillar -> score. Output: {'average': float, 'min_pillar': str, 'production_ready': bool}.
    Constraints: production_ready requires average >= 85 and every pillar >= 75. Hint: min & sum/len.
    """
    avg = round(sum(pillar_scores.values()) / len(pillar_scores), 2)
    min_pillar = min(pillar_scores, key=lambda k: (pillar_scores[k], k))
    ready = avg >= 85.0 and all(v >= 75 for v in pillar_scores.values())
    return {"average": avg, "min_pillar": min_pillar, "production_ready": ready}
