# Level 05 — Backend Engineering with Python

> **Navigation:** [Curriculum Index](../README.md) · [← Level 04](../04_frontend_engineering/README.md) · [Level 06 →](../06_data_engineering/README.md)

## Level Overview

Level 05 covers production-grade Python backend services for financial and data platforms: FastAPI + Pydantic v2 + ASGI internals, OAuth 2.0 / OIDC / JWT / RBAC / BOLA defense, SQLAlchemy 2.0 + Alembic + ACID locking, Redis caching + HTTPX + background workers + resilience patterns, and idempotency + distributed rate limiting + observability.

```mermaid
flowchart TB
    A["01 FastAPI & Pydantic v2<br/>ASGI + OpenAPI"] --> B["02 Auth & Security<br/>OAuth2 / OIDC / JWT /<br/>BOLA"]
    B --> C["03 SQLAlchemy 2 &<br/>Alembic<br/>ACID + Locking"]
    C --> D["04 Caching, Workers &<br/>HTTPX<br/>Retries + Circuit<br/>Breakers"]
    D --> E["05 Idempotency & Rate<br/>Limit<br/>RFC 9457 + Graceful<br/>Shutdown"]
```

## Modules

| # | Module | Key Topics | Runnable Examples |
| :--- | :--- | :--- | :--- |
| 01 | [FastAPI, Pydantic v2 & ASGI](01_fastapi_pydantic_asgi/README.md) | REST, status codes, Pydantic Settings, Uvicorn/ASGI, Django/Flask comparison, OpenAPI | [`examples.py`](01_fastapi_pydantic_asgi/fastapi_pydantic_asgi.py) |
| 02 | [Auth: OAuth 2.0, OIDC, JWT & RBAC](02_auth_oauth2_oidc_jwt_rbac/README.md) | JWT signing/verification, OIDC claims, RBAC, BOLA defense, negative auth tests | [`examples.py`](02_auth_oauth2_oidc_jwt_rbac/auth_oauth2_oidc_jwt_rbac.py) |
| 03 | [SQLAlchemy 2.0, Alembic, ACID & Locking](03_sqlalchemy_alembic_acid_locking/README.md) | ORM 2.0, Alembic migrations, pooling, isolation levels, optimistic & pessimistic locking | [`examples.py`](03_sqlalchemy_alembic_acid_locking/sqlalchemy_alembic_acid_locking.py) |
| 04 | [Caching, Workers, HTTPX & Resilience](04_caching_workers_httpx_resilience/README.md) | Cache-aside/TTL, HTTPX async/mock, Celery/Service Bus, SSE/WS, retries, circuit breaker | [`examples.py`](04_caching_workers_httpx_resilience/caching_workers_httpx_resilience.py) |
| 05 | [Idempotency, Rate Limiting & Observability](05_idempotency_ratelimit_observability/README.md) | Idempotency keys, token bucket, API gateway, RFC 9457 errors, correlation IDs, shutdown | [`examples.py`](05_idempotency_ratelimit_observability/idempotency_ratelimit_observability.py) |

## Verification

```bash
uv run pytest -q tests/test_curriculum_l4_l9.py -k "05_backend_engineering"
```
