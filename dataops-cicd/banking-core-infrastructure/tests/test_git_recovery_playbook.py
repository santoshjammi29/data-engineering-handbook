"""Unit tests for Git recovery decision rules and bisect math."""

from __future__ import annotations

import math


def bisect_max_steps(commit_count: int) -> int:
    if commit_count <= 1:
        return 0
    return math.ceil(math.log2(commit_count))


def recommended_recovery(scenario: str) -> str:
    matrix = {
        "bad_commit_on_shared_main": "git revert",
        "deleted_local_branch": "git reflog",
        "leaked_secret": "rotate-first-then-filter-repo",
        "bad_local_rebase": "git reset --hard ORIG_HEAD",
        "parallel_hotfix": "git worktree add",
    }
    return matrix[scenario]


def test_bisect_logarithmic_bound() -> None:
    assert bisect_max_steps(1) == 0
    assert bisect_max_steps(1000) == 10
    assert bisect_max_steps(1024) == 10


def test_recovery_never_recommends_force_push_on_main() -> None:
    action = recommended_recovery("bad_commit_on_shared_main")
    assert action == "git revert"
    assert "force" not in action


def test_secret_remediation_rotates_before_rewrite() -> None:
    action = recommended_recovery("leaked_secret")
    assert action.startswith("rotate-first")


def test_parallel_hotfix_uses_worktree() -> None:
    assert recommended_recovery("parallel_hotfix") == "git worktree add"
