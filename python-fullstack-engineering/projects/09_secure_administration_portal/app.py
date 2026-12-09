"""Project 09: Secure Administration Portal with Maker-Checker & SHA-256 Hash-Chained Audit."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import UTC, datetime

GENESIS = "0" * 64


@dataclass(frozen=True)
class AuditEntry:
    actor: str
    action: str
    prev_hash: str
    event_hash: str
    timestamp: str


class SecureAdminWorkflow:
    def __init__(self) -> None:
        self.chain: list[AuditEntry] = []

    def _append_audit(self, actor: str, action: str) -> AuditEntry:
        prev = self.chain[-1].event_hash if self.chain else GENESIS
        ts = datetime.now(UTC).isoformat()
        digest = hashlib.sha256(f"{actor}|{action}|{ts}|{prev}".encode()).hexdigest()
        entry = AuditEntry(actor=actor, action=action, prev_hash=prev, event_hash=digest, timestamp=ts)
        self.chain.append(entry)
        return entry

    def approve_request(self, *, maker_id: str, checker_id: str, resource: str) -> str:
        if maker_id.strip().lower() == checker_id.strip().lower():
            self._append_audit(checker_id, f"SELF_APPROVAL_BLOCKED:{resource}")
            raise PermissionError("Maker-Checker violation: checker must differ from maker.")
        self._append_audit(checker_id, f"APPROVED:{resource}")
        return "APPROVED"

    def verify_chain(self) -> bool:
        expected_prev = GENESIS
        for entry in self.chain:
            if entry.prev_hash != expected_prev:
                return False
            recomputed = hashlib.sha256(
                f"{entry.actor}|{entry.action}|{entry.timestamp}|{entry.prev_hash}".encode()
            ).hexdigest()
            if recomputed != entry.event_hash:
                return False
            expected_prev = entry.event_hash
        return True


def run_demo() -> dict[str, object]:
    wf = SecureAdminWorkflow()
    self_blocked = False
    try:
        wf.approve_request(maker_id="alice@example.com", checker_id="alice@example.com", resource="gold.ledger")
    except PermissionError:
        self_blocked = True
    outcome = wf.approve_request(maker_id="alice@example.com", checker_id="bob@example.com", resource="gold.ledger")
    return {
        "project": "09_secure_administration_portal",
        "self_approval_blocked": self_blocked,
        "distinct_checker_outcome": outcome,
        "audit_chain_valid": wf.verify_chain(),
    }


if __name__ == "__main__":
    print(json.dumps(run_demo(), indent=2))
