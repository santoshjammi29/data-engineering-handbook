"""Level 08, Module 01: Zero Trust, OWASP ASVS/API, STRIDE & Envelope Encryption."""

from __future__ import annotations

import hmac
import hashlib
import os
from typing import Any

from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def example_zero_trust_policy_engine() -> dict[str, bool]:
    """Evaluate Zero Trust posture explicitly on every request (never trust network perimeter)."""
    def evaluate(ctx: dict[str, Any]) -> bool:
        return (
            ctx.get("identity_verified") is True
            and ctx.get("mfa_passed") is True
            and ctx.get("device_compliant") is True
            and ctx.get("scope") in ctx.get("granted_scopes", set())
        )

    allowed = evaluate(
        {"identity_verified": True, "mfa_passed": True, "device_compliant": True, "scope": "ledger:read", "granted_scopes": {"ledger:read"}}
    )
    denied_unmanaged = evaluate(
        {"identity_verified": True, "mfa_passed": True, "device_compliant": False, "scope": "ledger:read", "granted_scopes": {"ledger:read"}}
    )
    assert allowed is True and denied_unmanaged is False
    return {"managed_device_allowed": allowed, "unmanaged_device_allowed": denied_unmanaged}


def example_abac_jurisdiction_guard() -> dict[str, bool]:
    """Enforce ABAC combining role, data classification, and legal jurisdiction."""
    def can_access(user: dict[str, str], resource: dict[str, str]) -> bool:
        if resource["classification"] == "RESTRICTED_PII":
            return user["jurisdiction"] == resource["jurisdiction"] and user["clearance"] == "HIGH"
        return True

    uk_analyst = {"jurisdiction": "UK", "clearance": "HIGH"}
    uk_pii = {"jurisdiction": "UK", "classification": "RESTRICTED_PII"}
    eu_pii = {"jurisdiction": "EU", "classification": "RESTRICTED_PII"}
    assert can_access(uk_analyst, uk_pii) is True
    assert can_access(uk_analyst, eu_pii) is False
    return {"uk_to_uk": True, "uk_to_eu": False}


def example_owasp_api_security_checks() -> dict[str, list[str]]:
    """Audit endpoint definitions against OWASP API Security Top 10 controls."""
    endpoints = [
        {"path": "/api/v1/payments", "auth": True, "rate_limited": True, "explicit_schema": True},
        {"path": "/api/v1/debug/export", "auth": False, "rate_limited": False, "explicit_schema": False},
    ]
    findings = [
        ep["path"]
        for ep in endpoints
        if not (ep["auth"] and ep["rate_limited"] and ep["explicit_schema"])
    ]
    assert findings == ["/api/v1/debug/export"]
    return {"non_compliant_endpoints": findings}


def example_stride_threat_model_builder() -> dict[str, str]:
    """Generate a STRIDE threat-to-control mapping for a payment API."""
    stride_controls = {
        "Spoofing": "Entra ID OIDC + RS256 JWT + mTLS",
        "Tampering": "TLS 1.3 + idempotency payload SHA-256 + immutable audit chain",
        "Repudiation": "Append-only WORM audit logs with actor OID and UTC timestamp",
        "Information_Disclosure": "Envelope encryption (AES-256-GCM) + PAN/IBAN masking",
        "Denial_of_Service": "Token-bucket rate limiting + WAF + bounded payload size",
        "Elevation_of_Privilege": "Least-privilege RBAC + object-level BOLA enforcement",
    }
    assert len(stride_controls) == 6
    return stride_controls


def example_envelope_encryption_and_masking() -> dict[str, Any]:
    """Perform real AES-256-GCM envelope encryption (DEK wrapped by KEK) plus PAN masking."""
    kek = AESGCM.generate_key(bit_length=256)
    dek = AESGCM.generate_key(bit_length=256)

    # Wrap DEK with KEK
    kek_nonce = os.urandom(12)
    wrapped_dek = AESGCM(kek).encrypt(kek_nonce, dek, None)

    # Encrypt synthetic payload with DEK
    data_nonce = os.urandom(12)
    plaintext = b"SYNTHETIC-IBAN-GB00EXAM00000000000000"
    ciphertext = AESGCM(dek).encrypt(data_nonce, plaintext, b"aad:customer-vault")

    # Unwrap DEK and decrypt
    unwrapped_dek = AESGCM(kek).decrypt(kek_nonce, wrapped_dek, None)
    recovered = AESGCM(unwrapped_dek).decrypt(data_nonce, ciphertext, b"aad:customer-vault")
    assert recovered == plaintext

    # Mask and deterministically tokenize synthetic PAN
    synthetic_pan = "4000000000001234"
    masked = f"{'*' * 12}{synthetic_pan[-4:]}"
    token = hmac.new(b"vault-hmac-key-demo", synthetic_pan.encode(), hashlib.sha256).hexdigest()[:16]
    assert masked == "************1234"
    return {"decrypted_ok": recovered == plaintext, "masked_pan": masked, "token_prefix": token}


def run_all() -> dict[str, Any]:
    return {
        "zero_trust_policy_engine": example_zero_trust_policy_engine(),
        "abac_jurisdiction_guard": example_abac_jurisdiction_guard(),
        "owasp_api_security_checks": example_owasp_api_security_checks(),
        "stride_threat_model_builder": example_stride_threat_model_builder(),
        "envelope_encryption_and_masking": example_envelope_encryption_and_masking(),
    }


if __name__ == "__main__":
    results = run_all()
    print(f"Executed {len(results)} examples successfully.")
