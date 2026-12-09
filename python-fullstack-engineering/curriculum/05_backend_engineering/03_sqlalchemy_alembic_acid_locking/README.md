# 05.03 — SQLAlchemy 2.0, Alembic, ACID Transactions & Locking

> **Navigation:** [Level 05](../README.md) · [← Auth & RBAC](../02_auth_oauth2_oidc_jwt_rbac/README.md) · [Next: Caching & Workers →](../04_caching_workers_httpx_resilience/README.md)

## Objectives
- Model financial accounts with **SQLAlchemy 2.0** typed `Mapped[]` columns using `Numeric(18, 2)` mapped to `Decimal`.
- Enforce **ACID** atomicity so failed multi-leg ledger transfers roll back completely.
- Prevent lost updates using **optimistic locking** (`version_id` compare-and-swap) and **pessimistic locking** (`SELECT ... FOR UPDATE`).
- Understand connection pooling (`pool_size`, `max_overflow`, `pool_pre_ping`), SQL isolation levels (`READ COMMITTED`, `REPEATABLE READ`, `SERIALIZABLE`), and **Alembic** forward/rollback migration hygiene.

## Runnable Examples

```bash
uv run python curriculum/05_backend_engineering/03_sqlalchemy_alembic_acid_locking/sqlalchemy_alembic_acid_locking.py
```

Functions in [`sqlalchemy_alembic_acid_locking.py`](sqlalchemy_alembic_acid_locking.py):
1. `example_sqlalchemy2_decimal_ledger_crud` — Creates an in-memory SQLAlchemy 2.0 schema with `Numeric(18, 2)` and runs typed queries.
2. `example_acid_transfer_rollback` — Demonstrates full transaction rollback when the debit leg would overdraw an account.
3. `example_optimistic_locking_conflict` — Detects concurrent write conflicts using an integer `version` column.
4. `example_pessimistic_lock_and_isolation_matrix` — Generates a `SELECT ... FOR UPDATE` statement and maps isolation levels to prevented anomalies.
5. `example_alembic_migration_spec_validator` — Validates an expand-and-contract zero-downtime Alembic migration plan.
