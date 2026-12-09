"""Level 07, Module 03: Kafka, Debezium CDC, Airflow, Dagster, Prefect & dlt."""

from __future__ import annotations

import hashlib
from collections import deque
from typing import Any


def example_kafka_deterministic_partitioner() -> dict[str, Any]:
    """Deterministically partition account events across Kafka partitions to preserve key order."""
    num_partitions = 6
    keys = ["ACC-100001", "ACC-100001", "ACC-200002", "ACC-300003"]

    def partition_for(key: str) -> int:
        digest = int(hashlib.sha256(key.encode()).hexdigest(), 16)
        return digest % num_partitions

    assigned = [(k, partition_for(k)) for k in keys]
    assert assigned[0][1] == assigned[1][1]  # identical keys always land on same partition
    return {"partitions": num_partitions, "assignments": assigned}


def example_debezium_cdc_envelope_parser() -> list[dict[str, Any]]:
    """Parse Debezium Postgres CDC envelopes (c=create, u=update, d=delete)."""
    envelopes = [
        {"op": "c", "ts_ms": 1736935200000, "before": None, "after": {"id": 1, "status": "OPEN"}},
        {"op": "u", "ts_ms": 1736935260000, "before": {"id": 1, "status": "OPEN"}, "after": {"id": 1, "status": "CLOSED"}},
        {"op": "d", "ts_ms": 1736935320000, "before": {"id": 2, "status": "TEMP"}, "after": None},
    ]
    normalized = []
    for env in envelopes:
        record = env["after"] if env["op"] != "d" else env["before"]
        normalized.append({"op": env["op"], "entity_id": record["id"], "is_deleted": env["op"] == "d"})
    assert normalized[2]["is_deleted"] is True
    return normalized


def example_airflow_dag_topological_validator() -> list[str]:
    """Validate an Airflow DAG is acyclic (Kahn's algorithm) and return execution order."""
    edges = [
        ("extract_core_sql", "validate_bronze_dq"),
        ("validate_bronze_dq", "transform_silver_ledger"),
        ("transform_silver_ledger", "publish_gold_liquidity"),
        ("transform_silver_ledger", "run_reconciliation"),
    ]
    nodes = sorted({u for u, _ in edges} | {v for _, v in edges})
    indegree = {n: 0 for n in nodes}
    adj: dict[str, list[str]] = {n: [] for n in nodes}
    for u, v in edges:
        adj[u].append(v)
        indegree[v] += 1

    queue = deque(n for n in nodes if indegree[n] == 0)
    order: list[str] = []
    while queue:
        curr = queue.popleft()
        order.append(curr)
        for nxt in sorted(adj[curr]):
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                queue.append(nxt)

    assert len(order) == len(nodes)
    assert order[0] == "extract_core_sql"
    return order


def example_dagster_software_defined_asset_graph() -> dict[str, Any]:
    """Model Dagster Software-Defined Assets with upstream dependencies and freshness SLAs."""
    assets = {
        "bronze_payments": {"deps": [], "freshness_sla_min": 15},
        "silver_payments": {"deps": ["bronze_payments"], "freshness_sla_min": 30},
        "gold_daily_settlement": {"deps": ["silver_payments"], "freshness_sla_min": 60},
    }
    assert assets["gold_daily_settlement"]["deps"] == ["silver_payments"]
    return {"asset_count": len(assets), "leaf_asset": "gold_daily_settlement"}


def example_dlt_incremental_merge_simulator() -> dict[str, Any]:
    """Simulate a dlt (data load tool) incremental primary-key merge with cursor tracking."""
    state_cursor = "2026-01-15T00:00:00Z"
    warehouse: dict[str, dict[str, str]] = {"P1": {"id": "P1", "status": "PENDING", "updated_at": "2026-01-14T23:00:00Z"}}
    incoming = [
        {"id": "P1", "status": "SETTLED", "updated_at": "2026-01-15T01:00:00Z"},
        {"id": "P2", "status": "SETTLED", "updated_at": "2026-01-15T02:00:00Z"},
    ]
    for row in incoming:
        if row["updated_at"] > state_cursor:
            warehouse[row["id"]] = row
            state_cursor = row["updated_at"]

    assert warehouse["P1"]["status"] == "SETTLED"
    assert len(warehouse) == 2
    assert state_cursor == "2026-01-15T02:00:00Z"
    return {"merged_rows": len(warehouse), "new_cursor": state_cursor}


def run_all() -> dict[str, Any]:
    return {
        "kafka_deterministic_partitioner": example_kafka_deterministic_partitioner(),
        "debezium_cdc_envelope_parser": example_debezium_cdc_envelope_parser(),
        "airflow_dag_topological_validator": example_airflow_dag_topological_validator(),
        "dagster_software_defined_asset_graph": example_dagster_software_defined_asset_graph(),
        "dlt_incremental_merge_simulator": example_dlt_incremental_merge_simulator(),
    }


if __name__ == "__main__":
    results = run_all()
    print(f"Executed {len(results)} examples successfully.")
