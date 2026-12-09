# 05.02 — Authentication & Authorization: OAuth 2.0, OIDC, JWT, RBAC & BOLA

> **Navigation:** [Level 05](../README.md) · [← FastAPI & ASGI](../01_fastapi_pydantic_asgi/README.md) · [Next: SQLAlchemy & ACID →](../03_sqlalchemy_alembic_acid_locking/README.md)

## Objectives
- Sign and verify **JWT** access tokens with **RS256** (asymmetric RSA key pairs via `cryptography` + `PyJWT`), validating `iss`, `aud`, `exp`, and `nbf`.
- Enforce **RBAC** (role-based access control) for coarse-grained permissions and **object-level authorization** to prevent **BOLA / IDOR** (OWASP API1:2023).
- Write mandatory **negative authentication & authorization tests** (expired token, wrong audience, tampered signature, cross-tenant object access).

## Runnable Examples

```bash
uv run python curriculum/05_backend_engineering/02_auth_oauth2_oidc_jwt_rbac/auth_oauth2_oidc_jwt_rbac.py
```

Functions in [`auth_oauth2_oidc_jwt_rbac.py`](auth_oauth2_oidc_jwt_rbac.py):
1. `example_rs256_jwt_issue_and_verify` — Generates an ephemeral RSA-2048 keypair, signs an RS256 JWT, and verifies claims.
2. `example_oidc_id_token_claims_validation` — Validates OIDC `iss`, `aud`, `nonce`, and `sub` claims.
3. `example_rbac_permission_evaluator` — Evaluates least-privilege RBAC scopes (`payments:read`, `payments:approve`).
4. `example_bola_object_level_defense` — Prevents tenant A from reading tenant B's account even with a valid `accounts:read` role.
5. `example_negative_auth_test_suite` — Verifies rejection of expired tokens, tampered payloads, wrong audiences, and `alg=none` downgrade attempts.
