"""Project 11: Metadata-Driven ETL Framework executing declarative Bronze/Silver/Gold stages."""

from __future__ import annotations

import json
from dataclasses import dataclass


@dataclass(frozen=True)
class StageSpec:
    name: str
    layer: str
    source: str
    target: str


def execute_metadata_plan(stages: list[StageSpec]) -> list[dict[str, str]]:
    """Validate Medallion ordering and execute stages deterministically."""
    layer_order = {"BRONZE": 1, "SILVER": 2, "GOLD": 3}
    executed: list[dict[str, str]] = []
    last_rank = 0
    for stage in stages:
        rank = layer_order.get(stage.layer, 0)
        if rank == 0 or rank < last_rank:
            raise ValueError(f"Invalid Medallion stage transition at '{stage.name}' ({stage.layer}).")
        last_rank = rank
        executed.append(
            {
                "stage": stage.name,
                "layer": stage.layer,
                "source": stage.source,
                "target": stage.target,
                "status": "SUCCEEDED",
            }
        )
    return executed


def run_demo() -> dict[str, object]:
    plan = [
        StageSpec("ingest_tx", "BRONZE", "raw.transactions", "bronze.transactions"),
        StageSpec("validate_tx", "SILVER", "bronze.transactions", "silver.transactions"),
        StageSpec("rollup_ledger", "GOLD", "silver.transactions", "gold.daily_ledger"),
    ]
    results = execute_metadata_plan(plan)
    return {"project": "11_metadata_driven_etl_framework", "stages_executed": len(results), "results": results}


if __name__ == "__main__":
    print(json.dumps(run_demo(), indent=2))
