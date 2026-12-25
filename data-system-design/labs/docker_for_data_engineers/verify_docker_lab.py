"""Verification suite for Docker for Data Engineers lab (pure stdlib)."""
from __future__ import annotations

import sqlite3
import sys
import tempfile
from pathlib import Path

LAB_DIR = Path(__file__).resolve().parent
APP_DIR = LAB_DIR / "app"
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from pipeline import OrderEvent, run_pipeline, transform_and_deduplicate  # noqa: E402


def verify_dockerfile(dockerfile_path: Path) -> None:
    text = dockerfile_path.read_text(encoding="utf-8")
    assert text.count("FROM ") >= 2, "Dockerfile must use multi-stage build (2+ FROM clauses)"
    assert "AS builder" in text and "AS runtime" in text
    assert "PYTHONDONTWRITEBYTECODE=1" in text
    assert "PYTHONUNBUFFERED=1" in text
    assert "USER 10001:10001" in text, "Dockerfile must run as non-root UID 10001"
    assert "HEALTHCHECK " in text


def verify_compose(compose_path: Path) -> None:
    text = compose_path.read_text(encoding="utf-8")
    for required_token in (
        "postgres:",
        "etl-worker:",
        "service_healthy",
        "pgdata:",
        "etl_output:",
        "data_net:",
        "driver: bridge",
        "no-new-privileges:true",
        "read_only: true",
        "memory: 512M",
    ):
        assert required_token in text, f"docker-compose.yml missing '{required_token}'"


def verify_etl_execution() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = Path(tmp)
        summary = run_pipeline(out_dir)
        # Re-run to verify idempotent upsert produces exact same counts
        summary_rerun = run_pipeline(out_dir)

        assert summary["valid_count"] == 3
        assert summary["quarantined_count"] == 1
        assert summary == summary_rerun
        assert (out_dir / "silver_orders.db").exists()
        assert (out_dir / "run_summary.json").exists()

        by_region = {r["region"]: r for r in summary["by_region"]}  # type: ignore[index]
        assert by_region["eu-west"]["revenue_usd"] == 335.0
        assert by_region["us-east"]["revenue_usd"] == 89.0

    # Regression: NaN / Inf amounts must be quarantined and never written to SQLite
    nan_batch = [
        OrderEvent("O1", "us", 42.0, 1),
        OrderEvent("O2", "us", float("nan"), 1),
        OrderEvent("O3", "us", float("inf"), 1),
    ]
    valid, quarantined = transform_and_deduplicate(nan_batch)
    assert [ev.order_id for ev in valid] == ["O1"]
    assert [ev.order_id for ev in quarantined] == ["O2", "O3"]

    with tempfile.TemporaryDirectory() as tmp_nan:
        nan_out = Path(tmp_nan)
        nan_summary = run_pipeline(nan_out, events=nan_batch)
        assert nan_summary["valid_count"] == 1
        assert nan_summary["quarantined_count"] == 2
        with sqlite3.connect(nan_out / "silver_orders.db") as conn:
            ids = [r[0] for r in conn.execute("SELECT order_id FROM silver_orders").fetchall()]
            assert ids == ["O1"]


def main() -> None:
    verify_dockerfile(LAB_DIR / "Dockerfile")
    verify_compose(LAB_DIR / "docker-compose.yml")
    verify_etl_execution()
    print("PASS: verify_docker_lab verified Dockerfile, docker-compose.yml, and idempotent ETL.")


if __name__ == "__main__":
    main()
