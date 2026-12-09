"""Automated verification suite for Curriculum Levels 00 through 03.

Imports and executes all 20 learning modules (120+ distinct example_* functions),
verifies level/module README structure, and checks deterministic CLI output.
"""

from __future__ import annotations

import importlib.util
import inspect
import sys
from pathlib import Path
from types import ModuleType

import pytest

TRACK_ROOT = Path(__file__).resolve().parents[1]
CURRICULUM_ROOT = TRACK_ROOT / "curriculum"

EXPECTED_MODULES: list[tuple[str, str]] = [
    # Level 00 — Absolute Beginner
    ("00_absolute_beginner", "01_python_runtime_and_repl"),
    ("00_absolute_beginner", "02_variables_types_and_precision"),
    ("00_absolute_beginner", "03_operators_io_and_fstrings"),
    ("00_absolute_beginner", "04_control_flow_and_loops"),
    ("00_absolute_beginner", "05_debugging_vscode_and_git"),
    # Level 01 — Python Foundations
    ("01_python_foundations", "01_collections_and_mutability"),
    ("01_python_foundations", "02_functions_scope_and_functional"),
    ("01_python_foundations", "03_exceptions_and_defensive_code"),
    ("01_python_foundations", "04_files_csv_json_xml_pathlib"),
    ("01_python_foundations", "05_datetime_decimal_regex_algorithms"),
    # Level 02 — Intermediate Python
    ("02_intermediate_python", "01_oop_classes_and_composition"),
    ("02_intermediate_python", "02_dataclasses_enums_and_properties"),
    ("02_intermediate_python", "03_typing_protocols_and_generics"),
    ("02_intermediate_python", "04_packaging_uv_pytest_logging"),
    ("02_intermediate_python", "05_sql_and_http_connectors"),
    # Level 03 — Advanced Python
    ("03_advanced_python", "01_iterators_generators_decorators_context"),
    ("03_advanced_python", "02_cpython_memory_gil_and_gc"),
    ("03_advanced_python", "03_concurrency_threads_processes_asyncio"),
    ("03_advanced_python", "04_profiling_caching_vectorization_serialization"),
    ("03_advanced_python", "05_clean_architecture_solid_ddd_testing"),
]

EXPECTED_LEVELS: list[str] = [
    "00_absolute_beginner",
    "01_python_foundations",
    "02_intermediate_python",
    "03_advanced_python",
]


def _load_module(level: str, module_name: str) -> ModuleType:
    """Dynamically import a curriculum module by its domain-specific filename."""
    py_name = f"{module_name[3:]}.py"
    examples_path = CURRICULUM_ROOT / level / module_name / py_name
    assert examples_path.is_file(), f"Missing {py_name}: {examples_path}"
    unique_name = f"curriculum_{level}_{module_name}"
    spec = importlib.util.spec_from_file_location(unique_name, examples_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[unique_name] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.unit
@pytest.mark.parametrize("level", EXPECTED_LEVELS)
def test_level_readme_navigation(level: str) -> None:
    """Each level README must exist and link all 5 of its modules."""
    readme = CURRICULUM_ROOT / level / "README.md"
    assert readme.is_file(), f"Missing level README: {readme}"
    content = readme.read_text(encoding="utf-8")
    level_modules = [m for lvl, m in EXPECTED_MODULES if lvl == level]
    assert len(level_modules) == 5
    for mod in level_modules:
        py_name = f"{mod[3:]}.py"
        assert f"{mod}/README.md" in content, f"{level}/README.md missing link to {mod}/README.md"
        assert f"{mod}/{py_name}" in content, f"{level}/README.md missing link to {mod}/{py_name}"


@pytest.mark.unit
@pytest.mark.parametrize(("level", "module_name"), EXPECTED_MODULES)
def test_module_readme_exists_and_has_mermaid(level: str, module_name: str) -> None:
    """Each module README must exist, include a Mermaid diagram, and show a run command."""
    readme = CURRICULUM_ROOT / level / module_name / "README.md"
    assert readme.is_file(), f"Missing module README: {readme}"
    content = readme.read_text(encoding="utf-8")
    py_name = f"{module_name[3:]}.py"
    assert "```mermaid" in content, f"Missing Mermaid diagram in {readme}"
    assert py_name in content, f"Missing execution reference to {py_name} in {readme}"


@pytest.mark.unit
@pytest.mark.parametrize(("level", "module_name"), EXPECTED_MODULES)
def test_module_examples_execute_and_pass(
    level: str,
    module_name: str,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Import each module, run all example_* functions (>=6), and verify main() output."""
    mod = _load_module(level, module_name)
    example_fns = [
        (name, fn)
        for name, fn in inspect.getmembers(mod, inspect.isfunction)
        if name.startswith("example_") and fn.__module__ == mod.__name__
    ]
    assert len(example_fns) >= 6, (
        f"{level}/{module_name}/examples.py has {len(example_fns)} example_* functions (expected >= 6)"
    )

    for name, fn in example_fns:
        result = fn()
        assert result is not None, f"{level}/{module_name}.{name}() returned None"

    main_fn = getattr(mod, "main", None)
    assert callable(main_fn), f"{level}/{module_name}/examples.py missing main()"
    main_fn()
    captured = capsys.readouterr()
    assert len(captured.out.strip().splitlines()) >= 6
