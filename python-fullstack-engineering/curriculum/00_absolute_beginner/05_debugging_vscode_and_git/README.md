# Module 00.05 — Debugging, Tracebacks, VS Code & Git Fundamentals

> **Navigation:** [← Module 04](../04_control_flow_and_loops/README.md) · [Level 00 Home](../README.md) · [Next: Level 01 Foundations →](../../01_python_foundations/README.md)

## Mental Model

Debugging is systematic evidence gathering, not guesswork. Read Python tracebacks **from the bottom up**: the bottom line states the exception type and message, and the frames above show the exact call chain that led there. Combine invariant assertions, structured state snapshots, VS Code breakpoints (`breakpoint()`), and atomic Git commits to isolate regressions in minutes.

```mermaid
flowchart TD
    A["Failure Occurs"] -->|"Read Bottom Line First"| B["Exception Type & Message"]
    B -->|"Inspect Stack Frames"| C["Locate Root-Cause Frame"]
    C -->|"Reproduce in Minimal Test"| D["Fix & Assert Invariant"]
    D -->|"Run Ruff + Pytest"| E["Clean Atomic Git Commit"]
```

## Progressive Concepts

1. **Reading Tracebacks Programmatically**: Extracting the failing frame, line number, and exception message via the `traceback` module.
2. **Double-Entry Invariant Assertions**: Using `assert` in tests and explicit `ValueError` checks in production (since `python -O` strips `assert`).
3. **Structured Error Context**: Capturing `correlation_id`, `account_id`, and `step` when an exception happens so on-call engineers can triage without guessing.
4. **Bisecting Buggy Transformations**: Logging intermediate values (or inspecting in VS Code's Watch panel) to pinpoint where a calculation diverges.
5. **VS Code Launch Configuration**: Modeling a reproducible `.vscode/launch.json` configuration for running scripts and `pytest` under the debugger.
6. **Git Commit Hygiene**: Validating conventional commit messages and pre-commit secret-hygiene checks before pushing.

## Run Locally

```bash
uv run python curriculum/00_absolute_beginner/05_debugging_vscode_and_git/debugging_vscode_and_git.py
```
