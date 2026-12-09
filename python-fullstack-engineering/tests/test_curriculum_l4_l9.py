"""Pytest verification suite for Curriculum Levels 04–09 (26 modules, 130+ runnable examples)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

CURRICULUM_ROOT = Path(__file__).resolve().parent.parent / "curriculum"

EXPECTED_MODULES: list[tuple[str, str]] = [
    # Level 04 — Frontend Engineering (4 modules)
    ("04_frontend_engineering", "01_web_fundamentals_jinja_htmx"),
    ("04_frontend_engineering", "02_streamlit_and_dash_apps"),
    ("04_frontend_engineering", "03_reflex_nicegui_panel_comparison"),
    ("04_frontend_engineering", "04_enterprise_ui_rbac_a11y_audit"),
    # Level 05 — Backend Engineering (5 modules)
    ("05_backend_engineering", "01_fastapi_pydantic_asgi"),
    ("05_backend_engineering", "02_auth_oauth2_oidc_jwt_rbac"),
    ("05_backend_engineering", "03_sqlalchemy_alembic_acid_locking"),
    ("05_backend_engineering", "04_caching_workers_httpx_resilience"),
    ("05_backend_engineering", "05_idempotency_ratelimit_observability"),
    # Level 06 — Data Engineering (5 modules)
    ("06_data_engineering", "01_pandas_polars_arrow_duckdb"),
    ("06_data_engineering", "02_file_formats_and_ingestion"),
    ("06_data_engineering", "03_cdc_watermarking_contracts_dq"),
    ("06_data_engineering", "04_medallion_scd_bitemporal_reconciliation"),
    ("06_data_engineering", "05_distributed_pyspark_streaming_lineage"),
    # Level 07 — Cloud & Platform Engineering (4 modules)
    ("07_cloud_platform_engineering", "01_azure_sdk_identity_storage_sql"),
    ("07_cloud_platform_engineering", "02_databricks_sdk_dabs_lakeflow_uc"),
    ("07_cloud_platform_engineering", "03_kafka_debezium_airflow_dagster_dlt"),
    ("07_cloud_platform_engineering", "04_containers_k8s_terraform_pulumi"),
    # Level 08 — Production Engineering (4 modules)
    ("08_production_engineering", "01_zero_trust_owasp_stride_appsec"),
    ("08_production_engineering", "02_devsecops_supply_chain_cicd"),
    ("08_production_engineering", "03_banking_controls_and_regulations"),
    ("08_production_engineering", "04_observability_sre_bcdr_finops"),
    # Level 09 — Staff & Principal Architecture (4 modules)
    ("09_staff_principal_architecture", "01_enterprise_and_distributed_architecture"),
    ("09_staff_principal_architecture", "02_multi_region_multitenancy_data_mesh"),
    ("09_staff_principal_architecture", "03_governance_modernization_adrs"),
    ("09_staff_principal_architecture", "04_governed_ai_rag_and_mrm"),
]


def _load_examples_module(level: str, module: str):
    path = CURRICULUM_ROOT / level / module / f"{module[3:]}.py"
    module_name = f"curr_{level}_{module}"
    spec = importlib.util.spec_from_file_location(module_name, path)
    assert spec is not None and spec.loader is not None, f"Failed to load spec for {path}"
    loaded = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = loaded
    spec.loader.exec_module(loaded)
    return loaded


def test_curriculum_index_and_level_readmes_exist() -> None:
    assert (CURRICULUM_ROOT / "README.md").is_file()
    levels = sorted({level for level, _ in EXPECTED_MODULES})
    assert len(levels) == 6
    for level in levels:
        assert (CURRICULUM_ROOT / level / "README.md").is_file(), f"Missing {level}/README.md"


@pytest.mark.parametrize(("level", "module"), EXPECTED_MODULES)
def test_module_readme_and_all_examples_run(level: str, module: str) -> None:
    module_dir = CURRICULUM_ROOT / level / module
    py_name = f"{module[3:]}.py"
    assert (module_dir / "README.md").is_file(), f"Missing README.md in {module_dir}"
    assert (module_dir / py_name).is_file(), f"Missing {py_name} in {module_dir}"

    loaded = _load_examples_module(level, module)
    example_funcs = [
        name for name, obj in vars(loaded).items() if name.startswith("example_") and callable(obj)
    ]
    assert len(example_funcs) >= 5, f"{level}/{module} has only {len(example_funcs)} examples"

    for fn_name in example_funcs:
        result = getattr(loaded, fn_name)()
        assert result is not None, f"{level}/{module}.{fn_name}() returned None"

    if hasattr(loaded, "run_all") and callable(loaded.run_all):
        summary = loaded.run_all()
        assert len(summary) >= 5
