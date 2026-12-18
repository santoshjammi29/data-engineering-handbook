# Module 00.01 — Python Runtime, REPL, Scripts, Modules & Packages

> **Navigation:** [Level 00 Home](../README.md) · [Next: Variables, Types & Precision →](../02_variables_types_and_precision/README.md)

## Mental Model

When you run `python python_runtime_and_repl.py`, CPython reads your `.py` source file, compiles it to bytecode (`.pyc`), and executes that bytecode inside the Python Virtual Machine (PVM). Understanding the distinction between an **interactive REPL**, a **standalone script** (`__name__ == "__main__"`), an **importable module**, and a **package** (`__init__.py` or namespace package) is essential before building multi-file banking pipelines.

```mermaid
flowchart TB
    A["Source File<br/>(python_runtime_and_repl.py)"] -->|"Compile"| B["Bytecode (Code Object)"]
    B -->|"Execute"| C["CPython VM"]
    C -->|"__name__ == __main__"| D["Script Entrypoint"]
    C -->|"import module"| E["Reusable Module"]
```

## Progressive Concepts

1. **Interpreter & Runtime Metadata**: Inspecting `sys.version_info`, `sys.executable`, and platform details to guarantee reproducible runs across laptops and CI runners.
2. **REPL vs Script Execution**: Using the REPL for quick expression checks while placing repeatable logic inside scripts guarded by `if __name__ == "__main__":`.
3. **Module Search Path (`sys.path`)**: How Python resolves imports from the current directory, standard library, and `.venv` site-packages.
4. **Scripts vs Modules vs Packages**: Structuring code so functions can be both imported by tests and executed from the terminal.
5. **Exit Codes & CLI Arguments**: Returning `0` on success and non-zero on failure so orchestrators (Airflow, Lakeflow Jobs, GitHub Actions) detect failures reliably.
6. **Isolated Environments**: Why virtual environments (`uv`) isolate dependencies per project.

## Run Locally

```bash
uv run python curriculum/00_absolute_beginner/01_python_runtime_and_repl/python_runtime_and_repl.py
```
