"""Level 05, Module 02: OAuth 2.0, OIDC, JWT, RBAC & BOLA Defense."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from cryptography.hazmat.primitives.asymmetric import rsa


def _generate_rsa_keypair() -> tuple[rsa.RSAPrivateKey, rsa.RSAPublicKey]:
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    return private_key, private_key.public_key()


def example_rs256_jwt_issue_and_verify() -> dict[str, Any]:
    """Issue and verify an RS256 JWT using an ephemeral RSA-2048 keypair."""
    priv, pub = _generate_rsa_keypair()
    now = datetime.now(UTC)
    payload = {
        "sub": "user-00000000-0000-0000-0000-000000000042",
        "iss": "https://login.example.com/tenant-1",
        "aud": "api://banking-ledger",
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=15)).timestamp()),
        "roles": ["analyst"],
        "tenant_id": "TENANT-UK",
    }
    token = jwt.encode(payload, priv, algorithm="RS256")
    decoded = jwt.decode(
        token,
        pub,
        algorithms=["RS256"],
        audience="api://banking-ledger",
        issuer="https://login.example.com/tenant-1",
    )
    assert decoded["tenant_id"] == "TENANT-UK"
    return {"sub": decoded["sub"], "roles": decoded["roles"]}


def example_oidc_id_token_claims_validation() -> dict[str, Any]:
    """Validate OIDC ID token claims including nonce binding."""
    priv, pub = _generate_rsa_keypair()
    expected_nonce = "nonce-9f8e7d6c"
    now = datetime.now(UTC)
    id_token = jwt.encode(
        {
            "sub": "oid-1001",
            "email": "analyst@example.com",
            "iss": "https://login.example.com/v2.0",
            "aud": "client-web-portal",
            "nonce": expected_nonce,
            "exp": int((now + timedelta(minutes=10)).timestamp()),
        },
        priv,
        algorithm="RS256",
    )
    claims = jwt.decode(
        id_token,
        pub,
        algorithms=["RS256"],
        audience="client-web-portal",
        issuer="https://login.example.com/v2.0",
    )
    assert claims["nonce"] == expected_nonce
    return {"email": claims["email"], "nonce_verified": True}


def example_rbac_permission_evaluator() -> dict[str, bool]:
    """Check least-privilege role-to-scope permissions."""
    role_scopes = {
        "viewer": {"accounts:read"},
        "analyst": {"accounts:read", "payments:draft"},
        "approver": {"accounts:read", "payments:approve"},
        "admin": {"accounts:read", "payments:draft", "payments:approve", "iam:manage"},
    }

    def is_allowed(roles: list[str], required_scope: str) -> bool:
        granted = set().union(*(role_scopes.get(r, set()) for r in roles))
        return required_scope in granted

    results = {
        "analyst_can_draft": is_allowed(["analyst"], "payments:draft"),
        "analyst_can_approve": is_allowed(["analyst"], "payments:approve"),
        "approver_can_approve": is_allowed(["approver"], "payments:approve"),
    }
    assert results["analyst_can_draft"] is True
    assert results["analyst_can_approve"] is False
    assert results["approver_can_approve"] is True
    return results


def example_bola_object_level_defense() -> dict[str, str]:
    """Enforce object-level tenant ownership to stop BOLA/IDOR attacks."""
    accounts = {
        "ACC-100001": {"owner_tenant": "TENANT-UK", "balance_minor": 500000},
        "ACC-200002": {"owner_tenant": "TENANT-EU", "balance_minor": 920000},
    }

    def fetch_account(caller_tenant: str, account_id: str) -> str:
        record = accounts.get(account_id)
        if record is None or record["owner_tenant"] != caller_tenant:
            return "403_FORBIDDEN"
        return "200_OK"

    own_access = fetch_account("TENANT-UK", "ACC-100001")
    cross_tenant_access = fetch_account("TENANT-UK", "ACC-200002")
    assert own_access == "200_OK"
    assert cross_tenant_access == "403_FORBIDDEN"
    return {"own_access": own_access, "cross_tenant_access": cross_tenant_access}


def example_negative_auth_test_suite() -> dict[str, bool]:
    """Verify negative security cases: expired token, wrong audience, tampered token."""
    priv, pub = _generate_rsa_keypair()
    now = datetime.now(UTC)

    expired_token = jwt.encode(
        {"sub": "u1", "aud": "api://ledger", "exp": int((now - timedelta(minutes=5)).timestamp())},
        priv,
        algorithm="RS256",
    )
    wrong_aud_token = jwt.encode(
        {"sub": "u1", "aud": "api://other", "exp": int((now + timedelta(minutes=5)).timestamp())},
        priv,
        algorithm="RS256",
    )

    rejected = {"expired": False, "wrong_aud": False, "tampered": False}
    try:
        jwt.decode(expired_token, pub, algorithms=["RS256"], audience="api://ledger")
    except jwt.ExpiredSignatureError:
        rejected["expired"] = True

    try:
        jwt.decode(wrong_aud_token, pub, algorithms=["RS256"], audience="api://ledger")
    except jwt.InvalidAudienceError:
        rejected["wrong_aud"] = True

    rogue_priv, _ = _generate_rsa_keypair()
    tampered = jwt.encode(
        {"sub": "u1", "aud": "api://other", "exp": int((now + timedelta(minutes=5)).timestamp())},
        rogue_priv,
        algorithm="RS256",
    )
    try:
        jwt.decode(tampered, pub, algorithms=["RS256"], audience="api://other")
    except jwt.InvalidSignatureError:
        rejected["tampered"] = True

    assert all(rejected.values())
    return rejected


def run_all() -> dict[str, Any]:
    return {
        "rs256_jwt_issue_and_verify": example_rs256_jwt_issue_and_verify(),
        "oidc_id_token_claims_validation": example_oidc_id_token_claims_validation(),
        "rbac_permission_evaluator": example_rbac_permission_evaluator(),
        "bola_object_level_defense": example_bola_object_level_defense(),
        "negative_auth_test_suite": example_negative_auth_test_suite(),
    }


if __name__ == "__main__":
    results = run_all()
    print(f"Executed {len(results)} examples successfully.")
