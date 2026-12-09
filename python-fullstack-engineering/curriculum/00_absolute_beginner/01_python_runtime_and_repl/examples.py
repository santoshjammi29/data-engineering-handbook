"""Level 00, Module 01: Python Runtime, REPL, Scripts, Modules & Packages.

Demonstrates CPython runtime inspection, script vs module execution guards,
import resolution, bytecode compilation, and CLI exit semantics using synthetic
banking operations.
"""

from __future__ import annotations

import dis
import importlib.util
import sys
from decimal import ROUND_HALF_EVEN, Decimal
from pathlib import Path


def example_runtime_metadata() -> dict[str, object]:
    """Inspect CPython version, implementation, and virtual environment status."""
    in_venv = sys.prefix != getattr(sys, "base_prefix", sys.prefix)
    info: dict[str, object] = {
        "major_minor": f"{sys.version_info.major}.{sys.version_info.minor}",
        "implementation": sys.implementation.name,
        "in_venv": in_venv,
        "supports_python_311_plus": sys.version_info >= (3, 11),
    }
    assert info["supports_python_311_plus"] is True
    return info


def example_script_vs_module_guard() -> dict[str, str]:
    """Show how __name__ distinguishes direct script runs from module imports."""
    mode = "script_entrypoint" if __name__ == "__main__" else "imported_module"
    result = {
        "module_name": __name__,
        "execution_mode": mode,
        "package_name": __package__ or "<top-level>",
    }
    assert result["execution_mode"] in {"script_entrypoint", "imported_module"}
    return result


def example_repl_expression_vs_statement() -> dict[str, str]:
    """Contrast pure expressions (evaluated in REPL) with statements in scripts."""
    principal = Decimal("10000.00")
    annual_rate = Decimal("0.045")
    # Expression evaluates to a new Decimal value; quantize enforces 2 decimal places.
    annual_interest = (principal * annual_rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
    assert annual_interest == Decimal("450.00")
    return {
        "account_id": "ACC-SYN-0001",
        "principal": str(principal),
        "annual_interest": str(annual_interest),
    }


def example_module_search_path() -> dict[str, object]:
    """Inspect how Python locates standard library and local modules via sys.path."""
    decimal_spec = importlib.util.find_spec("decimal")
    assert decimal_spec is not None
    return {
        "sys_path_entries": len(sys.path),
        "decimal_origin": decimal_spec.origin or "built-in",
        "current_file_name": Path(__file__).name,
    }


def example_bytecode_inspection() -> dict[str, object]:
    """Demonstrate that Python compiles functions into bytecode instructions."""

    def compute_fee(amount: Decimal, rate: Decimal) -> Decimal:
        return (amount * rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)

    instructions = [instr.opname for instr in dis.get_instructions(compute_fee)]
    fee = compute_fee(Decimal("250.00"), Decimal("0.015"))
    assert fee == Decimal("3.75")
    assert len(instructions) > 0
    return {
        "computed_fee": str(fee),
        "instruction_count": len(instructions),
        "first_op": instructions[0],
    }


def example_cli_exit_code_semantics() -> dict[str, int]:
    """Model deterministic CLI exit codes for batch settlement jobs."""

    def simulate_batch_job(failed_records: int) -> int:
        # 0 = success, 1 = operational failure, 2 = invalid configuration
        if failed_records < 0:
            return 2
        return 0 if failed_records == 0 else 1

    codes = {
        "clean_batch": simulate_batch_job(0),
        "rejected_batch": simulate_batch_job(3),
        "invalid_arg": simulate_batch_job(-1),
    }
    assert codes == {"clean_batch": 0, "rejected_batch": 1, "invalid_arg": 2}
    return codes


def main() -> None:
    """Execute all module examples and print deterministic summaries."""
    examples = [
        example_runtime_metadata,
        example_script_vs_module_guard,
        example_repl_expression_vs_statement,
        example_module_search_path,
        example_bytecode_inspection,
        example_cli_exit_code_semantics,
    ]
    for fn in examples:
        print(f"[{fn.__name__}] -> {fn()}")


if __name__ == "__main__":
    main()
