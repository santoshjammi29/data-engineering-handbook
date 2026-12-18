"""Orchestration & Workflow Recipes (22 runnable DAG/retry/SLA/backfill recipes)."""

from __future__ import annotations

from collections import deque
from typing import Any


def recipe_dag_topological_sort() -> dict[str, Any]:
    deps = {"bronze": [], "silver": ["bronze"], "gold": ["silver"]}
    indeg = {k: len(v) for k, v in deps.items()}
    q = deque([k for k, d in indeg.items() if d == 0])
    order = []
    while q:
        node = q.popleft()
        order.append(node)
        for k, v in deps.items():
            if node in v:
                indeg[k] -= 1
                if indeg[k] == 0:
                    q.append(k)
    return {"order": order}


def recipe_dag_cycle_detector() -> dict[str, Any]:
    deps = {"a": ["b"], "b": ["a"]}
    indeg = {k: len(v) for k, v in deps.items()}
    roots = [k for k, d in indeg.items() if d == 0]
    return {"has_cycle": len(roots) == 0}


def recipe_exponential_backoff_schedule() -> dict[str, Any]:
    delays = [min(60, 2**i) for i in range(5)]
    return {"delays": delays}


def recipe_idempotent_task_run_key() -> dict[str, Any]:
    dag_id, logical_date = "daily_recon", "2026-04-01"
    return {"run_key": f"{dag_id}__{logical_date}"}


def recipe_sla_breach_evaluator() -> dict[str, Any]:
    elapsed_sec, sla_sec = 420, 300
    return {"breached": elapsed_sec > sla_sec, "overrun_sec": max(0, elapsed_sec - sla_sec)}


def recipe_dynamic_task_mapping_fanout() -> dict[str, Any]:
    partitions = ["EUR", "GBP", "USD"]
    tasks = [f"process_{p}" for p in partitions]
    return {"mapped_tasks": tasks}


def recipe_branch_operator_selector() -> dict[str, Any]:
    row_count = 0
    branch = "skip_gold" if row_count == 0 else "build_gold"
    return {"branch": branch}


def recipe_sensor_readiness_poll() -> dict[str, Any]:
    available = [False, False, True]
    attempts = 0
    for ready in available:
        attempts += 1
        if ready:
            break
    return {"ready": True, "attempts": attempts}


def recipe_backfill_window_chunker() -> dict[str, Any]:
    days = [f"2026-04-{d:02d}" for d in range(1, 11)]
    chunks = [days[i : i + 3] for i in range(0, len(days), 3)]
    return {"chunk_count": len(chunks)}


def recipe_circuit_breaker_pipeline_gate() -> dict[str, Any]:
    dq_pass_rate = 0.92
    return {"proceed": dq_pass_rate >= 0.99}


def recipe_concurrency_slot_limiter() -> dict[str, Any]:
    max_active, running = 4, 3
    return {"can_schedule": running < max_active}


def recipe_checkpoint_state_resume() -> dict[str, Any]:
    completed = {"extract", "validate"}
    all_steps = ["extract", "validate", "transform", "load"]
    remaining = [s for s in all_steps if s not in completed]
    return {"remaining": remaining}


def recipe_upstream_dependency_check() -> dict[str, Any]:
    upstream = {"fx_rates": "SUCCESS", "core_ledger": "SUCCESS"}
    return {"all_green": all(v == "SUCCESS" for v in upstream.values())}


def recipe_trigger_rule_all_done() -> dict[str, Any]:
    states = ["SUCCESS", "FAILED"]
    return {"cleanup_runs": all(s in {"SUCCESS", "FAILED", "SKIPPED"} for s in states)}


def recipe_xcom_metadata_payload() -> dict[str, Any]:
    meta = {"rows_written": 1500, "parquet_uri": "abfss://silver/txns.parquet"}
    return {"small_metadata_only": len(str(meta)) < 1024}


def recipe_cron_expression_validator() -> dict[str, Any]:
    expr = "0 2 * * *"
    return {"valid_fields": len(expr.split()) == 5}


def recipe_lock_lease_guard() -> dict[str, Any]:
    locks: set[str] = set()
    acquired = "job-1" not in locks
    locks.add("job-1")
    second = "job-1" not in locks
    return {"first": acquired, "second_blocked": not second}


def recipe_dead_letter_reprocess_plan() -> dict[str, Any]:
    dlq_ids = ["T1", "T2", "T3"]
    return {"replay_count": len(dlq_ids)}


def recipe_cost_guardrail_cluster_selector() -> dict[str, Any]:
    gb = 12
    cluster = "small_serverless" if gb < 50 else "large_photon"
    return {"cluster": cluster}


def recipe_alert_escalation_matrix() -> dict[str, Any]:
    severity = "P1"
    channel = "pagerduty" if severity == "P1" else "slack"
    return {"channel": channel}


def recipe_dry_run_plan_preview() -> dict[str, Any]:
    dry_run = True
    return {"executed_writes": 0 if dry_run else 10, "dry_run": dry_run}


def recipe_run_summary_manifest() -> dict[str, Any]:
    return {"status": "SUCCEEDED", "tasks_ok": 4, "tasks_failed": 0}
