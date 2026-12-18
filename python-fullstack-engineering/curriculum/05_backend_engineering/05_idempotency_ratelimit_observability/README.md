# 05.05 — Idempotency, Rate Limiting, Structured Errors & Graceful Shutdown

> **Navigation:** [Level 05](../README.md) · [← Caching & Workers](../04_caching_workers_httpx_resilience/README.md) · [Level 06 →](../../06_data_engineering/README.md)

## Objectives
- Implement payment-safe **Idempotency-Key** handling with SHA-256 request-body fingerprinting (`201` on first call, cached replay on identical retry, `409 Conflict` on mismatched payload).
- Enforce **token-bucket rate limiting** with standard `Retry-After` / `X-RateLimit-Remaining` headers.
- Emit **RFC 9457 Problem Details** (`application/problem+json`) structured errors with `X-Correlation-ID` propagation.
- Implement **graceful shutdown** draining in-flight requests before terminating workers.

## Runnable Examples

```bash
uv run python curriculum/05_backend_engineering/05_idempotency_ratelimit_observability/idempotency_ratelimit_observability.py
```

Functions in [`idempotency_ratelimit_observability.py`](idempotency_ratelimit_observability.py):
1. `example_idempotency_key_store` — Replays identical retries and rejects payload tampering with `409 Conflict`.
2. `example_token_bucket_rate_limiter` — Enforces burst capacity and sustained refill rate, returning `429` when exhausted.
3. `example_rfc9457_problem_details` — Formats machine-readable RFC 9457 error responses without leaking stack traces.
4. `example_correlation_id_propagation` — Propagates `X-Correlation-ID` across service hops via `contextvars`.
5. `example_graceful_shutdown_drain` — Transitions readiness probes to `503` while draining active requests cleanly.
