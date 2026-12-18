"""Reference solution for PY-BE-023 TTL-aware idempotency store."""

from __future__ import annotations


class TtlIdempotencyStore:
    def __init__(self, ttl_seconds: int = 86400) -> None:
        self.ttl_seconds = ttl_seconds
        self._entries: dict[str, tuple[str, int]] = {}

    def put_if_absent(self, key: str, payload_hash: str, now_epoch: int) -> str:
        existing = self._entries.get(key)
        if existing is not None:
            saved_hash, created_at = existing
            if now_epoch - created_at <= self.ttl_seconds:
                if saved_hash != payload_hash:
                    raise ValueError("Conflict: idempotency key reused with different payload")
                return "REPLAY"
        self._entries[key] = (payload_hash, now_epoch)
        return "CREATED"
