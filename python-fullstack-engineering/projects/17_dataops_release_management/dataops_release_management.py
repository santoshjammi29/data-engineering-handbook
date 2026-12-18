"""Project 17: DataOps Release Management with SemVer, Change Ticket & Four-Eyes Promotion Gate."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass

_SEMVER_RE = re.compile(r"^v\d+\.\d+\.\d+$")
_TICKET_RE = re.compile(r"^CHG-\d{4,}$")


@dataclass(frozen=True)
class ReleaseCandidate:
    version: str
    component: str
    change_ticket: str
    maker_id: str
    approver_id: str
    tests_passed: bool


def evaluate_release_gate(candidate: ReleaseCandidate) -> dict[str, object]:
    """Validate SemVer, change ticket, CI pass status, and Maker-Checker separation."""
    reasons: list[str] = []
    if not _SEMVER_RE.match(candidate.version):
        reasons.append("Invalid SemVer format (expected vX.Y.Z).")
    if not _TICKET_RE.match(candidate.change_ticket):
        reasons.append("Invalid change ticket format (expected CHG-xxxx).")
    if not candidate.tests_passed:
        reasons.append("CI test suite did not pass.")
    if candidate.maker_id.strip().lower() == candidate.approver_id.strip().lower():
        reasons.append("Maker-Checker violation: approver must differ from maker.")

    return {
        "version": candidate.version,
        "component": candidate.component,
        "approved_for_prod": len(reasons) == 0,
        "blocking_reasons": reasons,
    }


def run_demo() -> dict[str, object]:
    decision = evaluate_release_gate(
        ReleaseCandidate(
            version="v1.4.0",
            component="banking-medallion-etl",
            change_ticket="CHG-4096",
            maker_id="engineer_1@example.com",
            approver_id="release_mgr@example.com",
            tests_passed=True,
        )
    )
    return {"project": "17_dataops_release_management", **decision}


if __name__ == "__main__":
    print(json.dumps(run_demo(), indent=2))
