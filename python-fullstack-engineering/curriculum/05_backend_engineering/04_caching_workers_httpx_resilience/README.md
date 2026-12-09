# 05.04 — Caching, Background Workers, HTTPX & Resilience

> **Navigation:** [Level 05](../README.md) · [← SQLAlchemy & ACID](../03_sqlalchemy_alembic_acid_locking/README.md) · [Next: Idempotency & Rate Limiting →](../05_idempotency_ratelimit_observability/README.md)

## Objectives
- Implement **cache-aside** with TTL expiration and single-flight/stampede protection (Redis pattern).
- Build resilient outbound HTTP clients with **HTTPX**, explicit connect/read timeouts, and `MockTransport` unit testing.
- Design asynchronous background worker queues (**Celery** / **Azure Service Bus**) with retry counters and **Dead-Letter Queues (DLQ)**.
- Frame **Server-Sent Events (SSE)** for real-time streaming updates and combine **Tenacity** retries with a **Circuit Breaker**.

## Runnable Examples

```bash
uv run python curriculum/05_backend_engineering/04_caching_workers_httpx_resilience/caching_workers_httpx_resilience.py
```

Functions in [`caching_workers_httpx_resilience.py`](caching_workers_httpx_resilience.py):
1. `example_cache_aside_with_ttl` — Simulates Redis cache-aside hits, misses, and TTL expiry.
2. `example_httpx_mock_transport_client` — Exercises a real `httpx.Client` with `MockTransport` and strict timeout configuration.
3. `example_worker_queue_and_dlq` — Processes messages with max-delivery attempts and routes poison pills to a DLQ.
4. `example_sse_event_stream_framing` — Formats RFC-compliant Server-Sent Event (`id:`, `event:`, `data:`) frames.
5. `example_tenacity_retry_and_circuit_breaker` — Combines `tenacity.retry` for transient errors with a stateful Circuit Breaker.
