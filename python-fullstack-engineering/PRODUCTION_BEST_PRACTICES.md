# Production Best Practices — Python Full-Stack Data Engineering

> **Navigation:** [Track Home](README.md) · [Banking Standards](BANKING_ENGINEERING_STANDARDS.md) · [Bad vs. Good vs. Best Comparisons](docs/comparisons/README.md) · [Runbooks](runbooks/README.md)

## 1. Non-Negotiable Coding Standards
1. **Exact Monetary Arithmetic**: Use `decimal.Decimal` (or integer minor units) with explicit `ROUND_HALF_EVEN` quantization. Never compute balances, interest, fees, or reconciliation sums with IEEE-754 binary `float`.
2. **Timezone-Aware Temporal Discipline**: Store all event and processing timestamps in UTC (`datetime.now(UTC)`). Model `business_date: date` separately from `event_timestamp: datetime` and `processed_at: datetime`.
3. **Strict Boundary Validation**: Validate every external payload (HTTP, Kafka, CSV/Parquet, CLI) with Pydantic v2 models or explicit schema contracts before business logic executes.
4. **Bounded Everything**: Bound HTTP timeouts, DB connection pools, `asyncio.Semaphore` concurrency, retry attempts (with exponential backoff + jitter), pagination page sizes, and SQL analytical query row limits.
5. **Structured Observability**: Emit JSON logs with `structlog` carrying `correlation_id`, `actor_id`, `business_date`, and `operation`. Never log raw PII, tokens, passwords, or full card numbers.
6. **Zero-Trust Secret Hygiene**: Load configuration via `pydantic-settings` from environment variables or Azure Key Vault / Managed Identity. Never hardcode secrets or commit `.env` files.
7. **Idempotency by Design**: Every mutating API endpoint and batch ingestion job must accept a deterministic `idempotency_key` (or `batch_id` + `business_date`) and enforce uniqueness in durable storage.
8. **Safe Analytical Execution**: Never expose `eval()`, `exec()`, or unrestricted SQL strings to end users. Use parameterized SQL, AST/read-only query guards, and dedicated read-only database roles.

## 2. Bad vs. Good vs. Best Index (20 Core Engineering Topics)
See [`docs/comparisons/README.md`](docs/comparisons/README.md) and executable Python modules in [`recipes/`](recipes/README.md) for side-by-side **Bad**, **Good**, and **Best** implementations covering:
1. Exception handling · 2. Memory-efficient processing · 3. Financial arithmetic · 4. SQL injection prevention · 5. Database transactions · 6. API validation · 7. Async concurrency · 8. Retry policies · 9. Connection pooling · 10. Idempotency · 11. Spark transformations · 12. Data quality · 13. Secrets management · 14. Configuration management · 15. Structured logging · 16. Pipeline recovery · 17. API authentication · 18. Data reconciliation · 19. Testing strategy · 20. Distributed event processing.
