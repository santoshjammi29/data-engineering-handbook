"""Level 08, Module 02: DevSecOps, Supply Chain & Regulated CI/CD."""

from __future__ import annotations

import re
from typing import Any


def example_sca_cvss_release_gate() -> dict[str, Any]:
    """Block CI/CD release if any CRITICAL or unwaived HIGH vulnerability is detected."""
    findings = [
        {"cve": "CVE-2026-0001", "severity": "MEDIUM", "cvss": 5.4, "waived": False},
        {"cve": "CVE-2026-0002", "severity": "CRITICAL", "cvss": 9.8, "waived": False},
    ]
    blocking = [f["cve"] for f in findings if f["severity"] in {"CRITICAL", "HIGH"} and not f["waived"]]
    gate_passed = len(blocking) == 0
    assert gate_passed is False
    assert blocking == ["CVE-2026-0002"]
    return {"gate_passed": gate_passed, "blocking_cves": blocking}


def example_secret_scanner_detector() -> dict[str, list[int]]:
    """Detect accidentally committed secret patterns in source lines."""
    patterns = [
        re.compile(r"-----BEGIN (RSA |EC )?PRIVATE KEY-----"),
        re.compile(r"ghp_[A-Za-z0-9]{20,}"),
        re.compile(r"AccountKey=[A-Za-z0-9+/=]{20,}"),
    ]
    sample_lines = [
        "SERVICE_URL = 'https://api.example.com'",
        "TOKEN = 'ghp_ExampleSyntheticToken1234567890'",  # synthetic violation
        "KEY_VAULT = 'https://kv-demo.vault.azure.net/'",
    ]
    flagged_lines = [
        idx + 1
        for idx, line in enumerate(sample_lines)
        if any(p.search(line) for p in patterns)
    ]
    assert flagged_lines == [2]
    return {"flagged_lines": flagged_lines}


def example_cyclonedx_sbom_generator() -> dict[str, Any]:
    """Generate a minimal CycloneDX 1.5 JSON Software Bill of Materials."""
    sbom = {
        "bomFormat": "CycloneDX",
        "specVersion": "1.5",
        "version": 1,
        "components": [
            {"type": "library", "name": "fastapi", "version": "0.115.0", "purl": "pkg:pypi/fastapi@0.115.0"},
            {"type": "library", "name": "pydantic", "version": "2.9.2", "purl": "pkg:pypi/pydantic@2.9.2"},
            {"type": "library", "name": "polars", "version": "1.9.0", "purl": "pkg:pypi/polars@1.9.0"},
        ],
    }
    assert sbom["bomFormat"] == "CycloneDX"
    assert len(sbom["components"]) == 3
    return {"bom_format": sbom["bomFormat"], "component_count": len(sbom["components"])}


def example_cosign_digest_attestation_verifier() -> dict[str, bool]:
    """Verify container images use immutable sha256 digests and signed OIDC provenance."""
    image_ref = "acrbdeip.azurecr.io/ledger-api@sha256:" + "a" * 64
    attestation = {
        "issuer": "https://token.actions.githubusercontent.com",
        "verified_signature": True,
        "predicate_type": "https://slsa.dev/provenance/v1",
    }
    digest_pinned = "@sha256:" in image_ref
    provenance_ok = attestation["verified_signature"] and "slsa.dev/provenance" in attestation["predicate_type"]
    assert digest_pinned and provenance_ok
    return {"digest_pinned": digest_pinned, "provenance_ok": provenance_ok}


def example_maker_checker_change_control_gate() -> dict[str, bool]:
    """Enforce 4-eyes Maker-Checker approval plus approved ServiceNow CHG ticket."""
    def approve_release(maker: str, checker: str, change_ticket: dict[str, str]) -> bool:
        if maker == checker:
            return False
        if not re.match(r"^CHG\d{7}$", change_ticket.get("number", "")):
            return False
        return change_ticket.get("state") == "APPROVED"

    self_approval = approve_release("dev1@example.com", "dev1@example.com", {"number": "CHG0012345", "state": "APPROVED"})
    valid_4eyes = approve_release("dev1@example.com", "lead2@example.com", {"number": "CHG0012345", "state": "APPROVED"})
    assert self_approval is False
    assert valid_4eyes is True
    return {"self_approval_allowed": self_approval, "four_eyes_allowed": valid_4eyes}


def run_all() -> dict[str, Any]:
    return {
        "sca_cvss_release_gate": example_sca_cvss_release_gate(),
        "secret_scanner_detector": example_secret_scanner_detector(),
        "cyclonedx_sbom_generator": example_cyclonedx_sbom_generator(),
        "cosign_digest_attestation_verifier": example_cosign_digest_attestation_verifier(),
        "maker_checker_change_control_gate": example_maker_checker_change_control_gate(),
    }


if __name__ == "__main__":
    results = run_all()
    print(f"Executed {len(results)} examples successfully.")
