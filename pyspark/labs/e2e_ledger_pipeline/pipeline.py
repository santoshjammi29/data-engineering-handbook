"""End-to-end PySpark-ready ledger reconciliation, security, and FinOps helper module.

Designed as pure Python stdlib so every invariant runs in <10ms during CI while
mirroring the exact contracts executed inside Databricks / Apache Spark 4.0 jobs.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from decimal import ROUND_HALF_EVEN, Decimal

SECRET_KEY_PATTERN = re.compile(r"(?i)(secret|password|token|account\.key|sas|pat)")


@dataclass(frozen=True)
class LedgerRow:
    txn_id: str
    email: str
    amount_eur: Decimal
    status: str


def mask_email(email: str) -> str:
    """Mask PII email for non-privileged logs and Bronze/Silver triage views."""
    local, sep, domain = email.partition("@")
    if not sep or not local:
        return "***"
    return f"{local[0]}***@{domain}"


def quantize_eur(value: str | Decimal) -> Decimal:
    """Enforce banking ROUND_HALF_EVEN precision to 2 decimal places."""
    return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)


def reconcile_ledger(source: list[LedgerRow], target: list[LedgerRow]) -> dict[str, object]:
    """Compare distinct PK sets and Decimal monetary totals (catches offset duplicates)."""
    src_ids = {r.txn_id for r in source if r.status in {"PAID", "SETTLED"}}
    tgt_ids = {r.txn_id for r in target}
    src_sum = quantize_eur(sum((r.amount_eur for r in source if r.status in {"PAID", "SETTLED"}), Decimal("0.00")))
    tgt_sum = quantize_eur(sum((r.amount_eur for r in target), Decimal("0.00")))
    return {
        "pk_match": src_ids == tgt_ids,
        "missing_ids": sorted(src_ids - tgt_ids),
        "extra_ids": sorted(tgt_ids - src_ids),
        "source_total_eur": src_sum,
        "target_total_eur": tgt_sum,
        "variance_eur": quantize_eur(tgt_sum - src_sum),
    }


def validate_spark_security_conf(conf: dict[str, str]) -> list[str]:
    """Return violations for missing Zero Trust Spark configs or leaked secret keys."""
    issues: list[str] = []
    required = {
        "spark.authenticate": "true",
        "spark.io.encryption.enabled": "true",
        "spark.network.crypto.enabled": "true",
        "spark.ssl.enabled": "true",
    }
    for key, expected in required.items():
        if conf.get(key, "").lower() != expected:
            issues.append(f"Missing or insecure {key} (expected {expected})")
    if "spark.redact.regex" not in conf:
        issues.append("Missing spark.redact.regex for Spark UI / event log scrubbing")
    for key in conf:
        if SECRET_KEY_PATTERN.search(key):
            issues.append(f"Potential static credential in Spark conf key: {key}")
    return issues


def cluster_wave_efficiency(tasks: int, executors: int, cores_per_executor: int) -> dict[str, float]:
    """Compute Spark execution waves and core utilization efficiency."""
    total_cores = executors * cores_per_executor
    if total_cores <= 0 or tasks <= 0:
        raise ValueError("tasks, executors, and cores_per_executor must be positive")
    waves = math.ceil(tasks / total_cores)
    total_slots = waves * total_cores
    efficiency_pct = (tasks / total_slots) * 100.0
    return {
        "total_cores": float(total_cores),
        "waves": float(waves),
        "idle_tail_slots": float(total_slots - tasks),
        "efficiency_pct": round(efficiency_pct, 2),
    }


def photon_breakeven_check(
    jvm_hours: float,
    jvm_hourly_usd: float,
    photon_hourly_usd: float,
    photon_speedup: float,
) -> dict[str, float | bool]:
    """Determine whether Photon saves total cost vs Classic JVM."""
    jvm_cost = jvm_hours * jvm_hourly_usd
    photon_hours = jvm_hours / photon_speedup
    photon_cost = photon_hours * photon_hourly_usd
    return {
        "jvm_cost_usd": round(jvm_cost, 2),
        "photon_cost_usd": round(photon_cost, 2),
        "savings_usd": round(jvm_cost - photon_cost, 2),
        "enable_photon": photon_cost < jvm_cost,
    }
