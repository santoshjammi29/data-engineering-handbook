"""
Local Spark + Delta Lake Execution Runner for The Databricks Handbook.

Executes Databricks source notebook (.py) code cells sequentially against an isolated
local Delta-enabled SparkSession so T2 notebooks are genuinely verified at runtime.
"""

from __future__ import annotations

import contextlib
import os
import tempfile
from pathlib import Path
from typing import Any
from uuid import uuid4

from handbook.audit import collect_audit_records


def _ensure_java_home() -> None:
    """Sets JAVA_HOME to Homebrew OpenJDK 17 on macOS when unset."""
    if os.environ.get("JAVA_HOME"):
        return
    for candidate in (
        Path("/opt/homebrew/opt/openjdk@17/libexec/openjdk.jdk/Contents/Home"),
        Path("/usr/local/opt/openjdk@17/libexec/openjdk.jdk/Contents/Home"),
    ):
        if (candidate / "bin" / "java").exists():
            os.environ["JAVA_HOME"] = str(candidate)
            os.environ["PATH"] = f"{candidate / 'bin'}:{os.environ.get('PATH', '')}"
            return


def create_local_spark(tmp_root: Path) -> Any:
    """Creates a local Delta Lake 3.2 enabled SparkSession isolated inside tmp_root."""
    _ensure_java_home()
    from delta import configure_spark_with_delta_pip
    from pyspark.sql import SparkSession

    warehouse_dir = (tmp_root / "spark-warehouse").resolve()
    derby_dir = (tmp_root / "derby").resolve()
    warehouse_dir.mkdir(parents=True, exist_ok=True)
    derby_dir.mkdir(parents=True, exist_ok=True)

    builder = (
        SparkSession.builder.master("local[2]")
        .appName("DatabricksHandbookLocalRunner")
        .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
        .config(
            "spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog"
        )
        .config("spark.sql.adaptive.enabled", "true")
        .config("spark.sql.shuffle.partitions", "4")
        .config("spark.sql.warehouse.dir", str(warehouse_dir))
        .config("spark.ui.enabled", "false")
        .config("spark.driver.extraJavaOptions", f"-Dderby.system.home={derby_dir}")
    )
    spark = configure_spark_with_delta_pip(builder).getOrCreate()
    spark.sparkContext.setLogLevel("ERROR")
    return spark


def extract_executable_cells(nb_path: Path) -> list[str]:
    """Splits a Databricks source notebook into ordered executable Python code cells."""
    content = nb_path.read_text(encoding="utf-8")
    cells: list[str] = []
    for cmd in content.split("# COMMAND ----------"):
        cmd_s = cmd.strip()
        if not cmd_s or "# MAGIC %md" in cmd_s or cmd_s.startswith("# MAGIC"):
            continue
        code_lines = [
            line
            for line in cmd_s.splitlines()
            if not line.strip().startswith("# MAGIC")
            and not line.strip().startswith("%")
            and not line.strip().startswith("# Databricks notebook source")
        ]
        cleaned = "\n".join(code_lines).strip()
        if cleaned:
            cells.append(cleaned)
    return cells


@contextlib.contextmanager
def _temp_cwd(target_dir: Path):
    prev = Path.cwd()
    os.chdir(target_dir)
    try:
        yield
    finally:
        os.chdir(prev)


def run_notebook_local(nb_path: Path, spark: Any | None = None) -> tuple[bool, str]:
    """
    Executes all Python code cells of nb_path inside an isolated temporary directory.
    Returns (success, error_message).
    """
    cells = extract_executable_cells(nb_path)
    if not cells:
        return False, f"{nb_path.name}: No executable Python code cells found."

    owns_spark = spark is None
    session_owner = spark
    phase = "initialize local Spark"
    with tempfile.TemporaryDirectory(prefix="handbook_run_") as tmp_str:
        tmp_dir = Path(tmp_str)
        try:
            if session_owner is None:
                session_owner = create_local_spark(tmp_dir)
            # Spark shares its catalog across newSession() calls. Give each run a
            # unique database and keep temp views, settings and default database
            # scoped to its child session.
            active_spark = session_owner.newSession()
            database = f"handbook_{uuid4().hex}"
            location = (tmp_dir / "database").as_uri().replace("'", "%27")
            phase = "create isolated database"
            active_spark.sql(f"CREATE DATABASE `{database}` LOCATION '{location}'")
            try:
                active_spark.catalog.setCurrentDatabase(database)
                namespace: dict[str, Any] = {
                    "spark": active_spark,
                    "__name__": "__main__",
                    "HANDBOOK_TMP_DIR": str(tmp_dir),
                }
                with _temp_cwd(tmp_dir):
                    for idx, cell_code in enumerate(cells, 1):
                        phase = f"cell {idx}"
                        compiled = compile(cell_code, f"{nb_path.name}:cell_{idx}", "exec")
                        exec(compiled, namespace)  # noqa: S102
            finally:
                active_spark.sql(f"DROP DATABASE `{database}` CASCADE")
            return True, ""
        except Exception as exc:
            return False, f"{nb_path.name} ({phase}): {type(exc).__name__}: {exc}"
        finally:
            if owns_spark and session_owner is not None:
                with contextlib.suppress(Exception):
                    session_owner.stop()


def resolve_notebook_by_id(base_dir: Path, nb_id: str) -> Path | None:
    """Resolves a 3-digit or unpadded notebook ID to its .py file path."""
    if not (nb_id.isascii() and nb_id.isdecimal() and len(nb_id) <= 3):
        return None
    padded = nb_id.zfill(3)
    matches = sorted((base_dir / "notebooks").glob(f"*/{padded}_*.py"))
    return matches[0] if matches else None


def run_tier_local(
    base_dir: Path, tier: str = "T2", spark: Any | None = None, verbose: bool = True
) -> tuple[bool, list[str]]:
    """Executes all notebooks belonging to the specified verification tier locally."""
    if tier != "T2":
        return False, [f"{tier} is outside the T2 local Spark verification suite"]
    records = [r for r in collect_audit_records(base_dir) if r.declared_tier == tier]
    if not records:
        return False, [f"No notebooks found for tier {tier}"]

    owns_spark = spark is None
    errors: list[str] = []
    with tempfile.TemporaryDirectory(prefix="handbook_tier_") as tmp_str:
        try:
            active_spark = spark if spark is not None else create_local_spark(Path(tmp_str))
        except Exception as exc:
            return False, [f"Local Spark setup failed: {type(exc).__name__}: {exc}"]
        try:
            for rec in records:
                ok, err = run_notebook_local(base_dir / rec.rel_path, spark=active_spark)
                if ok:
                    if verbose:
                        print(f"  ✅ [{rec.declared_tier}] {rec.nb_id}: {rec.title}")
                else:
                    if verbose:
                        print(f"  ❌ [{rec.declared_tier}] {rec.nb_id}: {err}")
                    errors.append(err)
        finally:
            if owns_spark:
                with contextlib.suppress(Exception):
                    active_spark.stop()

    return len(errors) == 0, errors
