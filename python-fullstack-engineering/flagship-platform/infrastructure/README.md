# Infrastructure & Schema Migrations (`flagship-platform/infrastructure/`)

Database migration scaffolding for SQLAlchemy 2.0 + Alembic.

- **Local Development**: `sqlite:///./flagship-platform/local_bdeip.db` (zero Docker required).
- **Containerized / Cloud**: PostgreSQL 16 via `compose.yml` or Azure Database for PostgreSQL Flexible Server with Managed Identity.

## Running Migrations
```bash
uv run alembic -c flagship-platform/infrastructure/alembic.ini upgrade head
```
