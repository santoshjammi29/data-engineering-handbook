"""Stdlib-only Zero Trust policy gate for Terraform + Bicep lakehouse starters."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main() -> int:
    tf = (ROOT / "main.tf").read_text(encoding="utf-8")
    bicep = (ROOT / "main.bicep").read_text(encoding="utf-8")

    # Terraform checks
    assert "is_hns_enabled                = true" in tf, "ADLS Gen2 must enable hierarchical namespace"
    assert 'min_tls_version               = "TLS1_2"' in tf, "TLS 1.2+ required"
    assert "https_traffic_only_enabled    = true" in tf, "HTTPS-only required"
    assert "purge_protection_enabled   = true" in tf, "Key Vault purge protection required"
    assert "rbac_authorization_enabled = true" in tf, "Key Vault must use RBAC (not legacy access policies)"
    assert "public_network_access_enabled = false" in tf, "Private network posture required"

    # Bicep checks
    assert "isHnsEnabled: true" in bicep, "Bicep ADLS must enable HNS"
    assert "minimumTlsVersion: 'TLS1_2'" in bicep, "Bicep TLS 1.2+ required"
    assert "supportsHttpsTrafficOnly: true" in bicep, "Bicep HTTPS-only required"
    assert "publicNetworkAccess: 'Disabled'" in bicep, "Bicep public network must be disabled"

    print("✓ Terraform + Bicep Zero Trust IaC policy checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
