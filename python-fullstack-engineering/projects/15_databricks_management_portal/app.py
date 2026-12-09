"""Project 15: Databricks Management Portal (SDK Contract, Job Simulator & DBU FinOps)."""

from __future__ import annotations

import json
from dataclasses import dataclass
from decimal import ROUND_HALF_EVEN, Decimal


@dataclass(frozen=True)
class DatabricksJobSpec:
    job_key: str
    cluster_profile: str
    estimated_runtime_minutes: int


CLUSTER_DBU_PER_HOUR: dict[str, Decimal] = {
    "serverless_standard": Decimal("4.00"),
    "photon_medium": Decimal("12.00"),
    "photon_large": Decimal("28.00"),
}
USD_PER_DBU = Decimal("0.55")


def simulate_job_trigger(spec: DatabricksJobSpec) -> dict[str, str]:
    """Simulate a Databricks job run and compute exact Decimal DBU cost estimate."""
    dbu_rate = CLUSTER_DBU_PER_HOUR.get(spec.cluster_profile, Decimal("6.00"))
    hours = Decimal(spec.estimated_runtime_minutes) / Decimal("60")
    dbus = (dbu_rate * hours).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
    cost = (dbus * USD_PER_DBU).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
    return {
        "job_key": spec.job_key,
        "workspace": "https://adb-0000000000000000.0.azuredatabricks.net",
        "cluster_profile": spec.cluster_profile,
        "lifecycle_state": "TERMINATED",
        "result_state": "SUCCESS",
        "estimated_dbus": str(dbus),
        "estimated_cost_usd": str(cost),
    }


def run_demo() -> dict[str, object]:
    res = simulate_job_trigger(
        DatabricksJobSpec(
            job_key="silver_accounts_scd2",
            cluster_profile="photon_medium",
            estimated_runtime_minutes=30,
        )
    )
    return {"project": "15_databricks_management_portal", **res}


if __name__ == "__main__":
    print(json.dumps(run_demo(), indent=2))
