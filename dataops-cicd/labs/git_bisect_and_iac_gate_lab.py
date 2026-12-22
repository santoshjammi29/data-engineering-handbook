"""Runnable DataOps Lab: Simulated Binary-Search Bisect & IaC Policy Gate.

Run: python3 dataops-cicd/labs/git_bisect_and_iac_gate_lab.py
"""
from __future__ import annotations


def simulated_git_bisect(commits: list[str], is_bad: set[str]) -> tuple[str, int]:
    """Return (first_bad_commit, steps_checked) using binary search."""
    lo, hi = 0, len(commits) - 1
    steps = 0
    while lo < hi:
        mid = (lo + hi) // 2
        steps += 1
        if commits[mid] in is_bad:
            hi = mid
        else:
            lo = mid + 1
    return commits[lo], steps


def check_iac_storage_policy(config: dict[str, object]) -> list[str]:
    """Minimal policy-as-code check mirroring checkov/tflint storage controls."""
    violations: list[str] = []
    if config.get("allow_public_access") is True:
        violations.append("STORAGE_PUBLIC_ACCESS_ENABLED")
    if config.get("encryption_enabled") is not True:
        violations.append("STORAGE_ENCRYPTION_DISABLED")
    if config.get("private_endpoint") is not True:
        violations.append("PRIVATE_ENDPOINT_MISSING")
    return violations


def main() -> None:
    commits = [f"c{i:04d}" for i in range(1024)]
    first_bad = "c0731"
    bad_set = {c for c in commits if c >= first_bad}
    found, steps = simulated_git_bisect(commits, bad_set)
    assert found == first_bad
    assert steps <= 10, f"Expected <=10 bisect steps for 1024 commits, got {steps}"

    bad_cfg = {"allow_public_access": True, "encryption_enabled": True, "private_endpoint": False}
    assert check_iac_storage_policy(bad_cfg) == [
        "STORAGE_PUBLIC_ACCESS_ENABLED",
        "PRIVATE_ENDPOINT_MISSING",
    ]
    good_cfg = {"allow_public_access": False, "encryption_enabled": True, "private_endpoint": True}
    assert check_iac_storage_policy(good_cfg) == []
    print(f"PASS: git_bisect_and_iac_gate_lab verified (found {found} in {steps} steps, IaC policy green).")


if __name__ == "__main__":
    main()
