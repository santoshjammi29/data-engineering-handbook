"""PY-SEC-001: RBAC + Maker-Checker Four-Eyes Authorization Engine."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any


@dataclass(frozen=True)
class Actor:
    actor_id: str
    roles: frozenset[str]


@dataclass
class ChangeProposal:
    proposal_id: str
    maker_id: str
    amount: Decimal
    status: str = "PENDING"
    checker_id: str | None = None


@dataclass
class RbacMakerCheckerEngine:
    audit_chain: list[dict[str, Any]] = field(default_factory=list)
    _last_hash: str = "GENESIS"

    def _record_audit(self, action: str, actor_id: str, proposal_id: str) -> None:
        raw = f"{self._last_hash}|{action}|{actor_id}|{proposal_id}".encode()
        digest = hashlib.sha256(raw).hexdigest()
        self._last_hash = digest
        self.audit_chain.append(
            {"action": action, "actor_id": actor_id, "proposal_id": proposal_id, "hash": digest}
        )

    def create_proposal(self, actor: Actor, proposal_id: str, amount: Decimal) -> ChangeProposal:
        if "PAYMENT_MAKER" not in actor.roles:
            raise PermissionError("Actor lacks PAYMENT_MAKER role")
        prop = ChangeProposal(proposal_id=proposal_id, maker_id=actor.actor_id, amount=amount)
        self._record_audit("PROPOSAL_CREATED", actor.actor_id, proposal_id)
        return prop

    def approve_proposal(self, checker: Actor, proposal: ChangeProposal) -> ChangeProposal:
        if "PAYMENT_CHECKER" not in checker.roles:
            raise PermissionError("Actor lacks PAYMENT_CHECKER role")
        if checker.actor_id == proposal.maker_id:
            raise PermissionError("Four-eyes violation: maker cannot approve own proposal")
        proposal.checker_id = checker.actor_id
        proposal.status = "APPROVED"
        self._record_audit("PROPOSAL_APPROVED", checker.actor_id, proposal.proposal_id)
        return proposal
