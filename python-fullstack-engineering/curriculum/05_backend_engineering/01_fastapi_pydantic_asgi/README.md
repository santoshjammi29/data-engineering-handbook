# 05.01 — FastAPI, Pydantic v2, Settings & ASGI

> **Navigation:** [Level 05](../README.md) · [Next: Auth & RBAC →](../02_auth_oauth2_oidc_jwt_rbac/README.md)

## Objectives
- Design RESTful, URI-versioned (`/api/v1/`) financial endpoints with exact HTTP status codes (`201 Created`, `422 Unprocessable Entity`, `409 Conflict`).
- Enforce `Decimal` precision and strict input validation via **Pydantic v2** and typed configuration via **Pydantic Settings**.
- Inspect generated **OpenAPI 3.1** contracts and add **ASGI** timing middleware.
- Compare **FastAPI**, **Django**, and **Flask** for enterprise Python services.

## Runnable Examples

```bash
uv run python curriculum/05_backend_engineering/01_fastapi_pydantic_asgi/fastapi_pydantic_asgi.py
```

Functions in [`fastapi_pydantic_asgi.py`](fastapi_pydantic_asgi.py):
1. `example_fastapi_versioned_payment_endpoint` — Runs a real FastAPI `/api/v1/payments` endpoint via `TestClient` with `Decimal` validation.
2. `example_pydantic_settings_config` — Loads typed, validated service settings with `pydantic_settings.BaseSettings`.
3. `example_openapi_schema_contract` — Generates and validates the OpenAPI 3.1 schema for versioned endpoints.
4. `example_asgi_timing_middleware` — Attaches an ASGI HTTP middleware injecting `X-Process-Time-Ms`.
5. `example_fastapi_django_flask_comparison` — Compares FastAPI, Django, and Flask across async support, ORM/admin, and API-first strengths.
