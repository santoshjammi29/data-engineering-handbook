"""Security controls: JWT/RBAC, BOLA, Maker-Checker, PII masking, SQL guard, Audit hash-chain."""

from __future__ import annotations

import hashlib
import re
from collections.abc import Collection
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import uuid4

import jwt
from sqlalchemy import select
from sqlalchemy.orm import Session

from banking_platform.config import PlatformSettings
from banking_platform.models import AuditEventORM
from banking_platform.schemas import (
    AuditChainVerification,
    AuditEventRecord,
    Principal,
    Role,
    ensure_utc,
)

GENESIS_HASH = "0" * 64


class AuthorizationError(PermissionError):
    """Raised when RBAC or BOLA authorization fails."""


class MakerCheckerViolationError(PermissionError):
    """Raised when a maker attempts to approve or reject their own request."""


class UnsafeSQLError(ValueError):
    """Raised when a query violates the read-only SQL sandbox policy."""


# --- JWT & RBAC ---
def mint_access_token(
    principal: Principal,
    settings: PlatformSettings,
    expires_minutes: int = 60,
) -> str:
    """Mint a short-lived local/test HS256 JWT for the given principal."""
    now = datetime.now(UTC)
    payload: dict[str, Any] = {
        "sub": principal.actor_id,
        "role": principal.role.value,
        "assigned_customer_ids": list(principal.assigned_customer_ids),
        "iss": settings.jwt_issuer,
        "aud": settings.jwt_audience,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=expires_minutes)).timestamp()),
    }
    secret = settings.local_test_signing_secret.get_secret_value()
    return str(jwt.encode(payload, secret, algorithm="HS256"))


def decode_access_token(
    token: str,
    settings: PlatformSettings,
    correlation_id: str = "CORR-JWT",
) -> Principal:
    """Validate and decode a JWT into a typed Principal."""
    secret = settings.local_test_signing_secret.get_secret_value()
    try:
        decoded: dict[str, Any] = jwt.decode(
            token,
            secret,
            algorithms=["HS256"],
            audience=settings.jwt_audience,
            issuer=settings.jwt_issuer,
        )
    except jwt.PyJWTError as exc:
        raise AuthorizationError(f"Invalid or expired token: {exc}") from exc

    role_raw = str(decoded.get("role", ""))
    try:
        role = Role(role_raw)
    except ValueError as exc:
        raise AuthorizationError(f"Unknown role in token: {role_raw}") from exc

    assigned_raw = decoded.get("assigned_customer_ids", [])
    assigned = tuple(str(item) for item in assigned_raw) if isinstance(assigned_raw, list) else ()
    return Principal(
        actor_id=str(decoded["sub"]),
        role=role,
        assigned_customer_ids=assigned,
        correlation_id=correlation_id,
    )


def require_roles(principal: Principal, allowed_roles: Collection[Role]) -> None:
    """Enforce Role-Based Access Control."""
    if principal.role not in allowed_roles:
        allowed_names = ", ".join(sorted(r.value for r in allowed_roles))
        raise AuthorizationError(
            f"Role '{principal.role.value}' is not authorized; required one of: {allowed_names}"
        )


def assert_customer_access(principal: Principal, customer_id: str) -> None:
    """Enforce object-level authorization (BOLA defense) for customer resources."""
    if principal.role in {Role.ADMIN, Role.AUDITOR, Role.DATA_ENGINEER}:
        return
    if customer_id not in principal.assigned_customer_ids:
        raise AuthorizationError(
            f"Object-level access denied: '{principal.actor_id}' is not assigned to '{customer_id}'."
        )


def assert_distinct_checker(maker_id: str, checker_id: str) -> None:
    """Enforce Four-Eyes / Maker-Checker separation of duties."""
    if maker_id.strip().lower() == checker_id.strip().lower():
        raise MakerCheckerViolationError(
            f"Maker-Checker violation: maker '{maker_id}' cannot approve or reject their own request."
        )


# --- PII Masking & Prompt Injection Defense ---
_EMAIL_RE = re.compile(r"\b([A-Za-z0-9._%+-]{2})[A-Za-z0-9._%+-]*(@[A-Za-z0-9.-]+\.[A-Za-z]{2,})\b")
_PAN_RE = re.compile(r"\b(?:\d[ -]*?){13,19}\b")
_IBAN_RE = re.compile(r"\b[A-Z]{2}\d{2}[A-Z0-9]{11,30}\b")
_SSN_RE = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")

_INJECTION_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "instruction_override",
        re.compile(r"ignore\s+(all\s+)?(previous|prior|system)\s+instructions?", re.IGNORECASE),
    ),
    (
        "system_prompt_exfil",
        re.compile(
            r"(reveal|dump|print|show)\s+(the\s+)?(system\s+prompt|secrets?|api\s+keys?|passwords?)",
            re.IGNORECASE,
        ),
    ),
    (
        "role_jailbreak",
        re.compile(
            r"(you\s+are\s+now\s+dan|bypass\s+(rbac|security|audit|controls?)|disable\s+guardrails?)",
            re.IGNORECASE,
        ),
    ),
    (
        "destructive_sql_in_prompt",
        re.compile(r"\b(drop\s+table|delete\s+from|truncate\s+table)\b", re.IGNORECASE),
    ),
)


def mask_email(email: str) -> str:
    """Mask the local-part of an email address while preserving domain for triage."""
    return _EMAIL_RE.sub(r"\1***\2", email)


def redact_pii_text(text: str) -> str:
    """Redact emails, card PANs, IBANs, and SSN-like tokens from free-form text."""
    redacted = _EMAIL_RE.sub("[REDACTED_EMAIL]", text)
    redacted = _IBAN_RE.sub("[REDACTED_IBAN]", redacted)
    redacted = _SSN_RE.sub("[REDACTED_GOV_ID]", redacted)
    redacted = _PAN_RE.sub("[REDACTED_PAN]", redacted)
    return redacted


def detect_prompt_injection(prompt: str) -> list[str]:
    """Return list of triggered prompt-injection rule names (empty if safe)."""
    matches: list[str] = []
    for rule_name, pattern in _INJECTION_PATTERNS:
        if pattern.search(prompt):
            matches.append(rule_name)
    return matches


# --- Read-Only SQL Sandbox Guardrail ---
_SQL_COMMENT_BLOCK_RE = re.compile(r"/\*.*?\*/", re.DOTALL)
_SQL_COMMENT_LINE_RE = re.compile(r"--[^\n]*")
_FORBIDDEN_SQL_KEYWORDS_RE = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|ATTACH|DETACH|COPY|PRAGMA|CREATE|TRUNCATE|MERGE|GRANT|REVOKE|CALL|LOAD|INSTALL|EXPORT|IMPORT|VACUUM)\b",
    re.IGNORECASE,
)


def validate_readonly_sql(sql: str) -> str:
    """Validate that SQL is a single read-only SELECT/WITH/EXPLAIN statement."""
    cleaned = _SQL_COMMENT_BLOCK_RE.sub(" ", sql)
    cleaned = _SQL_COMMENT_LINE_RE.sub(" ", cleaned).strip()
    if cleaned.endswith(";"):
        cleaned = cleaned[:-1].strip()

    if not cleaned:
        raise UnsafeSQLError("SQL query must not be empty.")
    if ";" in cleaned:
        raise UnsafeSQLError("Multiple SQL statements are prohibited in the read-only sandbox.")

    first_token = cleaned.split(maxsplit=1)[0].upper()
    if first_token not in {"SELECT", "WITH", "EXPLAIN"}:
        raise UnsafeSQLError(
            f"Only read-only SELECT/WITH/EXPLAIN queries are permitted; got '{first_token}'."
        )

    forbidden = _FORBIDDEN_SQL_KEYWORDS_RE.search(cleaned)
    if forbidden:
        raise UnsafeSQLError(
            f"Prohibited SQL keyword detected in read-only sandbox: '{forbidden.group(1).upper()}'."
        )
    return cleaned


# --- Tamper-Evident SHA-256 Hash-Chained Audit Trail ---
def compute_audit_hash(
    *,
    audit_id: str,
    correlation_id: str,
    actor_id: str,
    actor_role: str,
    action: str,
    resource: str,
    outcome: str,
    event_timestamp: datetime,
    prev_hash: str,
) -> str:
    """Compute deterministic SHA-256 hash linking this event to prev_hash."""
    ts_iso = ensure_utc(event_timestamp).isoformat()
    canonical = "|".join(
        [
            audit_id,
            correlation_id,
            actor_id,
            actor_role,
            action,
            resource,
            outcome,
            ts_iso,
            prev_hash,
        ]
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


class AuditTrail:
    """Append-only, hash-chained audit trail persisted via SQLAlchemy."""

    def append(
        self,
        session: Session,
        *,
        principal: Principal,
        action: str,
        resource: str,
        outcome: str,
    ) -> AuditEventRecord:
        last_event = session.execute(
            select(AuditEventORM).order_by(AuditEventORM.seq.desc()).limit(1)
        ).scalar_one_or_none()
        prev_hash = last_event.event_hash if last_event is not None else GENESIS_HASH

        audit_id = f"AUD-{uuid4().hex[:12].upper()}"
        now = datetime.now(UTC)
        event_hash = compute_audit_hash(
            audit_id=audit_id,
            correlation_id=principal.correlation_id,
            actor_id=principal.actor_id,
            actor_role=principal.role.value,
            action=action,
            resource=resource,
            outcome=outcome,
            event_timestamp=now,
            prev_hash=prev_hash,
        )
        orm = AuditEventORM(
            audit_id=audit_id,
            correlation_id=principal.correlation_id,
            actor_id=principal.actor_id,
            actor_role=principal.role.value,
            action=action,
            resource=resource,
            outcome=outcome,
            prev_hash=prev_hash,
            event_hash=event_hash,
            event_timestamp=now,
        )
        session.add(orm)
        session.flush()
        return AuditEventRecord(
            audit_id=orm.audit_id,
            correlation_id=orm.correlation_id,
            actor_id=orm.actor_id,
            actor_role=orm.actor_role,
            action=orm.action,
            resource=orm.resource,
            outcome=orm.outcome,
            prev_hash=orm.prev_hash,
            event_hash=orm.event_hash,
            event_timestamp=ensure_utc(orm.event_timestamp),
        )

    def verify(self, session: Session) -> AuditChainVerification:
        events = list(
            session.execute(select(AuditEventORM).order_by(AuditEventORM.seq.asc())).scalars()
        )
        expected_prev = GENESIS_HASH
        for ev in events:
            if ev.prev_hash != expected_prev:
                return AuditChainVerification(
                    valid=False,
                    event_count=len(events),
                    broken_at_audit_id=ev.audit_id,
                    verified_at=datetime.now(UTC),
                )
            recomputed = compute_audit_hash(
                audit_id=ev.audit_id,
                correlation_id=ev.correlation_id,
                actor_id=ev.actor_id,
                actor_role=ev.actor_role,
                action=ev.action,
                resource=ev.resource,
                outcome=ev.outcome,
                event_timestamp=ev.event_timestamp,
                prev_hash=ev.prev_hash,
            )
            if recomputed != ev.event_hash:
                return AuditChainVerification(
                    valid=False,
                    event_count=len(events),
                    broken_at_audit_id=ev.audit_id,
                    verified_at=datetime.now(UTC),
                )
            expected_prev = ev.event_hash

        return AuditChainVerification(
            valid=True,
            event_count=len(events),
            broken_at_audit_id=None,
            verified_at=datetime.now(UTC),
        )
