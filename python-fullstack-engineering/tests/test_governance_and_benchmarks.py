"""Verification tests for matrices, banking controls, benchmarks, IaC/CI configs, and notebooks."""

from __future__ import annotations

import ast
import importlib.util
import json
import keyword
import re
import sys
from pathlib import Path

import yaml

ROOT_DIR = Path(__file__).resolve().parent.parent

REQUIRED_TECH_CATEGORIES = {
    "Frontend",
    "Backend",
    "Core Python",
    "Processing",
    "Ingestion",
    "Streaming",
    "Orchestration",
    "Storage",
    "Governance",
    "Quality",
    "Security",
    "Network and API",
    "DevSecOps",
    "Supply chain",
    "Infrastructure",
    "Testing",
    "Code quality",
    "Observability",
    "Profiling",
    "AI engineering",
    "Documentation",
}

REQUIRED_TECH_FIELDS = {
    "name",
    "category",
    "layer",
    "capabilities",
    "problem_solved",
    "industry_usage",
    "banking_usage",
    "python_sdk",
    "maturity",
    "deployment",
    "license",
    "difficulty",
    "prerequisites",
    "advantages",
    "limitations",
    "security",
    "performance",
    "cost_ops",
    "alternatives",
    "when_to_use",
    "when_not_to_use",
    "priority",
    "proficiency_ladder",
    "controls",
    "docs_url",
    "example_ref",
    "interview_ref",
    "last_verified",
}


def _load_module(module_name: str, file_path: Path):
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_technologies_catalog_has_200_plus_valid_entries_across_21_categories() -> None:
    tech_json = ROOT_DIR / "datasets" / "catalog" / "technologies.json"
    tech_md = ROOT_DIR / "TECHNOLOGY_MATRIX.md"
    assert tech_json.exists()
    assert tech_md.exists()

    payload = json.loads(tech_json.read_text(encoding="utf-8"))
    techs = payload["technologies"]
    assert len(techs) >= 200
    assert len(techs) == 210

    categories = {t["category"] for t in techs}
    assert categories == REQUIRED_TECH_CATEGORIES

    names: set[str] = set()
    for t in techs:
        assert REQUIRED_TECH_FIELDS.issubset(t.keys())
        assert t["priority"] in {"P0", "P1", "P2"}
        assert t["last_verified"] == "2026-12-09"
        key = t["name"].lower()
        assert key not in names, f"Duplicate technology: {t['name']}"
        names.add(key)


def test_python_matrix_has_500_plus_entries_and_exact_reserved_keywords() -> None:
    py_json = ROOT_DIR / "datasets" / "catalog" / "python_matrix.json"
    py_md = ROOT_DIR / "PYTHON_KEYWORD_MATRIX.md"
    assert py_json.exists()
    assert py_md.exists()

    payload = json.loads(py_json.read_text(encoding="utf-8"))
    entries = payload["entries"]
    assert len(entries) >= 500

    reserved = {e["symbol"] for e in entries if e["kind"] == "reserved_keyword"}
    assert reserved == set(keyword.kwlist), (
        "reserved_keyword must match Python keyword.kwlist exactly"
    )

    soft = {e["symbol"] for e in entries if e["kind"] == "soft_keyword"}
    assert {"match", "case", "_", "type"}.issubset(soft)

    required_fields = {
        "symbol",
        "kind",
        "syntax",
        "explanation",
        "minimal_example",
        "practical_example",
        "common_mistake",
        "difficulty",
        "learning_link",
    }
    for e in entries:
        assert required_fields.issubset(e.keys())
        assert all(bool(e[f]) for f in required_fields)


def test_all_32_banking_controls_pass_and_match_control_matrix() -> None:
    controls_py = ROOT_DIR / "governance" / "control-matrix" / "controls.py"
    matrix_md = ROOT_DIR / "governance" / "control-matrix" / "CONTROL_MATRIX.md"
    assert controls_py.exists()
    assert matrix_md.exists()

    controls_mod = _load_module("banking_controls", controls_py)
    results = controls_mod.evaluate_all_controls()
    assert len(results) == 32

    matrix_text = matrix_md.read_text(encoding="utf-8")
    for idx, res in enumerate(results, start=1):
        expected_id = f"CTRL-{idx:02d}"
        assert res.control_id == expected_id
        assert res.passed, f"{res.control_id} ({res.name}) failed: {res.evidence}"
        assert f"| {expected_id} |" in matrix_text


def test_benchmarks_and_real_measured_results_exist() -> None:
    bench_py = ROOT_DIR / "experiments" / "benchmarks.py"
    results_md = ROOT_DIR / "experiments" / "BENCHMARK_RESULTS.md"
    assert bench_py.exists()
    assert results_md.exists()

    bench_mod = _load_module("perf_benchmarks", bench_py)
    assert len(bench_mod.ALL_BENCHMARKS) == 25
    assert all(fn.__name__.startswith("bench_") for fn in bench_mod.ALL_BENCHMARKS)

    md_text = results_md.read_text(encoding="utf-8")
    assert "Benchmarks Run" in md_text
    assert "`25`" in md_text
    assert re.search(r"\*\*\d+\.\d{2} ms\*\*", md_text), (
        "Expected real measured millisecond timings"
    )
    assert re.search(r"\d+\.\d KiB", md_text), "Expected real measured tracemalloc KiB values"


def test_all_notebooks_are_valid_json_with_cleared_outputs_and_valid_python() -> None:
    nb_dir = ROOT_DIR / "notebooks"
    notebooks = sorted(nb_dir.glob("*.ipynb"))
    assert len(notebooks) == 3

    for nb_path in notebooks:
        nb = json.loads(nb_path.read_text(encoding="utf-8"))
        assert nb["nbformat"] == 4
        code_cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
        assert len(code_cells) >= 2
        for cell in code_cells:
            assert cell["outputs"] == [], f"{nb_path.name} has non-empty cell outputs"
            assert cell["execution_count"] is None, f"{nb_path.name} has non-null execution_count"
            ast.parse("".join(cell["source"]))


def test_infrastructure_and_devsecops_yaml_manifests_parse_cleanly() -> None:
    yaml_files = [
        ROOT_DIR / "infrastructure" / "pulumi" / "Pulumi.yaml",
        ROOT_DIR / "infrastructure" / "kubernetes" / "deployment-api.yaml",
        ROOT_DIR / "infrastructure" / "kubernetes" / "service-api.yaml",
        ROOT_DIR / "infrastructure" / "kubernetes" / "networkpolicy.yaml",
        ROOT_DIR / "infrastructure" / "kubernetes" / "hpa.yaml",
        ROOT_DIR / "infrastructure" / "databricks" / "databricks.yml",
        ROOT_DIR / "devsecops" / "azure-pipelines" / "ci-build-test.yml",
        ROOT_DIR / "devsecops" / "azure-pipelines" / "cd-promote-environments.yml",
        ROOT_DIR / "devsecops" / "github-actions" / "python-fullstack-ci.yml",
    ]
    for yf in yaml_files:
        assert yf.exists(), f"Missing YAML file: {yf}"
        parsed = yaml.safe_load(yf.read_text(encoding="utf-8"))
        assert isinstance(parsed, dict) and parsed
