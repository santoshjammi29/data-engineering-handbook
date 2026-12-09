# Level 00 — Absolute Beginner: Python Runtime, Precision & Engineering Setup

> **Navigation:** [Track Home](../../README.md) · **Level 00** · [Level 01 →](../01_python_foundations/README.md)

## Overview

Level 00 establishes rock-solid Python fundamentals from first principles using synthetic banking and financial engineering examples. Rather than toy "hello world" scripts, every example teaches production habits from day one: `Decimal` with `ROUND_HALF_EVEN` for currency math, UTC timestamps, deterministic assertions, and structured debugging.

## Prerequisites

- Python 3.11+ installed (managed via `uv` in this repository).
- Basic familiarity with opening a terminal (`zsh`, `bash`, or PowerShell).
- No prior programming experience required.

## Learning Modules

| # | Module | Core Concepts | Runnable Examples |
| :--- | :--- | :--- | :--- |
| 01 | [Python Runtime & REPL](01_python_runtime_and_repl/README.md) | CPython interpreter, REPL, scripts vs modules vs packages, `sys.path`, terminal execution | [`examples.py`](01_python_runtime_and_repl/python_runtime_and_repl.py) |
| 02 | [Variables, Types & Precision](02_variables_types_and_precision/README.md) | Dynamic typing, `int`, `float`, `str`, `bool`, `None`, binary float drift vs `Decimal` | [`examples.py`](02_variables_types_and_precision/variables_types_and_precision.py) |
| 03 | [Operators, I/O & f-Strings](03_operators_io_and_fstrings/README.md) | Arithmetic, comparison, logical, membership, buffered I/O, formatted statements | [`examples.py`](03_operators_io_and_fstrings/operators_io_and_fstrings.py) |
| 04 | [Control Flow & Loops](04_control_flow_and_loops/README.md) | `if`/`elif`/`else`, `for`, `while`, `break`, `continue`, `pass`, ledger batch scanning | [`examples.py`](04_control_flow_and_loops/control_flow_and_loops.py) |
| 05 | [Debugging, VS Code & Git](05_debugging_vscode_and_git/README.md) | Reading tracebacks, `assert` invariants, debugger workflows, Git hygiene | [`examples.py`](05_debugging_vscode_and_git/debugging_vscode_and_git.py) |

## Quick Verification

Run any module directly from the repository root:

```bash
uv run python curriculum/00_absolute_beginner/01_python_runtime_and_repl/python_runtime_and_repl.py
```

Or run the entire Level 00–03 automated verification suite:

```bash
uv run pytest -q tests/test_curriculum_l0_l3.py
```
