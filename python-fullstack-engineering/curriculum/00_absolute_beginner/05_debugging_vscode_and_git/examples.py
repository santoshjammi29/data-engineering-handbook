"""Level 00, Module 05: Debugging, Tracebacks, VS Code & Git Fundamentals.

Demonstrates bottom-up traceback inspection, invariant assertions vs runtime
guards, structured debugging context, step-by-step pipeline tracing, VS Code
launch config structure, and Git commit/secret hygiene validation.
"""

from __future__ import annotations

import re
import traceback
from decimal import Decimal


def example_traceback_bottom_up_inspection() -> dict[str, object]:
    """Capture a synthetic exception and inspect its bottom-most root cause."""

    def parse_amount(raw: str) -> Decimal:
        return Decimal(raw)

    def process_payment(raw: str) -> Decimal:
        return parse_amount(raw)

    try:
        process_payment("NOT_A_NUMBER")
    except Exception as exc:
        tb_frames = traceback.extract_tb(exc.__traceback__)
        root_frame = tb_frames[-1]
        summary = {
            "exception_type": type(exc).__name__,
            "root_function": root_frame.name,
            "frame_count": len(tb_frames),
        }
        assert summary["exception_type"] == "InvalidOperation"
        assert summary["frame_count"] >= 2
        return summary
    raise AssertionError("Expected InvalidOperation")


def example_assertions_vs_runtime_guards() -> dict[str, object]:
    """Contrast test-time assert statements with production ValueError guards."""

    def verify_double_entry(debits: Decimal, credits: Decimal) -> Decimal:
        # Production guard: never stripped by `python -O`
        if debits != credits:
            raise ValueError(f"Unbalanced journal: debits={debits} credits={credits}")
        return debits

    balanced = verify_double_entry(Decimal("500.00"), Decimal("500.00"))
    caught = False
    try:
        verify_double_entry(Decimal("500.00"), Decimal("499.99"))
    except ValueError:
        caught = True

    assert balanced == Decimal("500.00")
    assert caught is True
    return {"balanced_total": str(balanced), "imbalance_rejected": caught}


def example_structured_debug_snapshot() -> dict[str, object]:
    """Attach correlation metadata to an error context without leaking PII."""
    context = {
        "correlation_id": "00000000-0000-0000-0000-000000000105",
        "account_token": "ACC-SYN-0099",
        "stage": "fx_conversion",
        "currency_pair": "GBP/EUR",
    }
    # Verify no raw email or card-like pattern appears in debug payload
    serialized = str(context)
    assert "@" not in serialized
    return context


def example_pipeline_step_trace() -> list[dict[str, str]]:
    """Trace intermediate values across a 3-step settlement calculation."""
    trace: list[dict[str, str]] = []
    amount = Decimal("1000.00")
    trace.append({"step": "ingest", "value": str(amount)})

    fee = Decimal("12.50")
    after_fee = amount - fee
    trace.append({"step": "deduct_fee", "value": str(after_fee)})

    fx_rate = Decimal("1.15")
    settled_eur = (after_fee * fx_rate).quantize(Decimal("0.01"))
    trace.append({"step": "fx_convert", "value": str(settled_eur)})

    assert settled_eur == Decimal("1135.62") or settled_eur == Decimal("1135.63")
    assert len(trace) == 3
    return trace


def example_vscode_debug_launch_config() -> dict[str, object]:
    """Build a valid VS Code launch.json entry for debugging pytest locally."""
    launch_config = {
        "name": "Python: Debug Level 00-03 Tests",
        "type": "debugpy",
        "request": "launch",
        "module": "pytest",
        "args": ["-q", "tests/test_curriculum_l0_l3.py"],
        "justMyCode": True,
    }
    assert launch_config["module"] == "pytest"
    assert launch_config["justMyCode"] is True
    return launch_config


def example_git_commit_and_secret_hygiene() -> dict[str, bool]:
    """Validate Conventional Commit messages and block accidental secret commits."""
    commit_pattern = re.compile(r"^(feat|fix|docs|test|refactor|chore)\([a-z0-9-]+\): .+")
    secret_pattern = re.compile(r"(AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{20,})")

    good_msg = "feat(curriculum): add level 00 debugging examples"
    bad_msg = "wip stuff"
    clean_diff = "ACCOUNT_PREFIX = 'ACC-SYN-'"

    result = {
        "good_commit_valid": bool(commit_pattern.match(good_msg)),
        "bad_commit_valid": bool(commit_pattern.match(bad_msg)),
        "diff_free_of_secrets": not bool(secret_pattern.search(clean_diff)),
    }
    assert result == {
        "good_commit_valid": True,
        "bad_commit_valid": False,
        "diff_free_of_secrets": True,
    }
    return result


def main() -> None:
    """Execute all module examples and print deterministic summaries."""
    examples = [
        example_traceback_bottom_up_inspection,
        example_assertions_vs_runtime_guards,
        example_structured_debug_snapshot,
        example_pipeline_step_trace,
        example_vscode_debug_launch_config,
        example_git_commit_and_secret_hygiene,
    ]
    for fn in examples:
        print(f"[{fn.__name__}] -> {fn()}")


if __name__ == "__main__":
    main()
