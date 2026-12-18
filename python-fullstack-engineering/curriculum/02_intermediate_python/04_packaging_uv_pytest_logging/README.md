# Module 02.04 — Packaging, uv, Pytest, Mocking, Config & Structured Logging

> **Navigation:** [← Module 03](../03_typing_protocols_and_generics/README.md) · [Level 02 Home](../README.md) · [Next: SQL & HTTP Connectors →](../05_sql_and_http_connectors/README.md)

## Mental Model

Production Python projects are packaged declaratively via `pyproject.toml` and locked reproducibly with `uv.lock`. Runtime configuration comes from environment variables (never hardcoded secrets), observability relies on structured JSON logs carrying `correlation_id`, failures use a clean custom exception hierarchy, and unit tests isolate external dependencies with `unittest.mock` / `pytest` fixtures.

```mermaid
flowchart TB
    A["pyproject.toml + uv.lock"] -->|"Reproducible Env"| B["Typed AppConfig"]
    B -->|"Structured JSON<br/>Logger"| C["Service Layer"]
    C -->|"Mocked External<br/>Gateway"| D["Deterministic Pytest<br/>Suite"]
```

## Progressive Concepts

1. **Parsing `pyproject.toml` with `tomllib` (Python 3.11+ stdlib)**: Inspecting project metadata, Python version bounds, and tool configs natively.
2. **Environment-Driven Typed Config**: Loading defaults and overrides safely without leaking secrets in `__repr__`.
3. **Structured JSON Logging**: Formatting log records as single-line JSON with `correlation_id`, UTC timestamp, and zero raw PII.
4. **Custom Domain Exception Hierarchy**: Distinguishing retryable `TransientGatewayError` from non-retryable `ComplianceViolationError`.
5. **Deterministic Mocking (`unittest.mock.MagicMock`)**: Testing a settlement service against a mocked FX provider with zero network calls.
6. **Dependency Version Pinning & `uv` Workflow**: Modeling semantic version ranges (`>=2.9.0,<3.0.0`) for reproducible builds.

## Run Locally

```bash
uv run python curriculum/02_intermediate_python/04_packaging_uv_pytest_logging/packaging_uv_pytest_logging.py
```
