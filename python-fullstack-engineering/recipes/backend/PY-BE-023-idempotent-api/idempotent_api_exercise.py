"""Exercise for PY-BE-023: Implement a TTL-aware idempotency key store."""

from __future__ import annotations


class TtlIdempotencyStore:
    """Store idempotency keys with an expiration TTL in seconds.

    Implement `put_if_absent(key, payload_hash, now_epoch)`:
    - If `key` does not exist or has expired (`now_epoch - created_at > ttl_seconds`),
      store `(payload_hash, now_epoch)` and return `"CREATED"`.
    - If `key` exists and matches `payload_hash`, return `"REPLAY"`.
    - If `key` exists with a different `payload_hash`, raise `ValueError("Conflict")`.
    """

    def __init__(self, ttl_seconds: int = 86400) -> None:
        self.ttl_seconds = ttl_seconds

    def put_if_absent(self, key: str, payload_hash: str, now_epoch: int) -> str:
        raise NotImplementedError("Implement TTL-aware idempotency key storage")
