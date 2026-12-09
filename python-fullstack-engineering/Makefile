.PHONY: setup test test-unit test-integration lint typecheck validate docs demo benchmark security

UV ?= uv

setup:
	$(UV) sync --extra dev

test:
	$(UV) run pytest -q

test-unit:
	$(UV) run pytest -q -m "unit or not integration"

test-integration:
	$(UV) run pytest -q flagship-platform/tests

lint:
	$(UV) run ruff check --select E,F,W,B,UP --ignore E501 .
	$(UV) run ruff format --check flagship-platform/src flagship-platform/apps scripts tests

typecheck:
	$(UV) run mypy

validate:
	$(UV) run python scripts/validate_track.py

docs:
	$(UV) run python scripts/generate_matrices.py
	$(UV) run python scripts/generate_inventory.py

demo:
	@echo "Starting Banking Data Engineering & Intelligence Platform API (http://127.0.0.1:8000/docs)"
	$(UV) run uvicorn flagship-platform.apps.api.main:app --host 127.0.0.1 --port 8000 --reload

demo-ui:
	@echo "Starting Streamlit Control Centre (http://127.0.0.1:8501)"
	$(UV) run streamlit run flagship-platform/apps/frontend/app.py --server.port 8501

benchmark:
	$(UV) run python experiments/run_benchmarks.py

security:
	$(UV) run pytest -q -m security
	$(UV) run python scripts/validate_track.py --security-only
	$(UV) run bandit -r flagship-platform/src flagship-platform/apps projects infrastructure/pulumi governance/control-matrix scripts -q
	$(UV) run pip-audit --skip-editable
