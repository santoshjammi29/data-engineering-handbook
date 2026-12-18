"""Level 08, Module 03: Banking Controls & Regulatory Engineering."""

from __future__ import annotations

import re
from datetime import UTC, datetime, timedelta
from typing import Any


def example_authority_taxonomy_classifier() -> dict[str, str]:
    """Distinguish statutory law, supervisory principles, contractual mandates, and voluntary standards."""
    taxonomy = {
        "GDPR": "legal_statutory",
        "DORA": "legal_statutory",
        "RBI_Master_Directions": "supervisory_regulatory",
        "BCBS_239": "supervisory_principles",
        "Basel_Operational_Resilience": "supervisory_principles",
        "PCI_DSS_v4": "contractual_industry_standard",
        "ISO_27001": "voluntary_certifiable_standard",
        "ISO_22301": "voluntary_certifiable_standard",
        "NIST_SSDF": "voluntary_technical_guidance",
        "NIST_Zero_Trust": "voluntary_technical_guidance",
        "Internal_Hash_Chained_Audit": "illustrative_engineering_control",
    }
    assert taxonomy["DORA"] == "legal_statutory"
    assert taxonomy["BCBS_239"] == "supervisory_principles"
    assert taxonomy["NIST_SSDF"] == "voluntary_technical_guidance"
    return taxonomy


def example_bcbs239_risk_data_quality_gate() -> dict[str, Any]:
    """Verify BCBS 239 principles: accuracy, completeness, timeliness, and lineage."""
    report_meta = {
        "reconciliation_breaks": 0,
        "completeness_pct": 99.98,
        "sla_minutes_actual": 22,
        "sla_minutes_limit": 30,
        "openlineage_run_id": "00000000-0000-0000-0000-000000000239",
    }
    checks = {
        "accuracy": report_meta["reconciliation_breaks"] == 0,
        "completeness": report_meta["completeness_pct"] >= 99.9,
        "timeliness": report_meta["sla_minutes_actual"] <= report_meta["sla_minutes_limit"],
        "lineage": bool(report_meta["openlineage_run_id"]),
    }
    assert all(checks.values())
    return {"passed": all(checks.values()), "checks": checks}


def example_dora_ict_incident_classifier() -> dict[str, Any]:
    """Classify an ICT incident and compute illustrative DORA initial notification deadline."""
    detected_at = datetime(2026, 1, 15, 8, 0, tzinfo=UTC)
    incident = {"critical_function_impacted": True, "affected_clients_pct": 12.5, "duration_minutes": 95}
    is_major = incident["critical_function_impacted"] and (
        incident["affected_clients_pct"] >= 10.0 or incident["duration_minutes"] >= 60
    )
    initial_notice_due = detected_at + timedelta(hours=4)
    assert is_major is True
    return {"is_major_ict_incident": is_major, "initial_notice_due_utc": initial_notice_due.isoformat()}


def example_gdpr_erasure_vs_statutory_retention() -> dict[str, str]:
    """Apply GDPR erasure to marketing PII while preserving statutory financial ledger entries."""
    records = [
        {"domain": "marketing_preferences", "statutory_retention": False},
        {"domain": "aml_ledger_entries_7yr", "statutory_retention": True},
    ]
    actions = {
        r["domain"]: ("RETAIN_UNDER_STATUTORY_OBLIGATION" if r["statutory_retention"] else "ERASE_OR_CRYPTO_SHRED")
        for r in records
    }
    assert actions["marketing_preferences"] == "ERASE_OR_CRYPTO_SHRED"
    assert actions["aml_ledger_entries_7yr"] == "RETAIN_UNDER_STATUTORY_OBLIGATION"
    return actions


def example_pci_dss_pan_scope_validator() -> dict[str, Any]:
    """Scan non-CDE application log lines to ensure no raw 16-digit PAN leaks out of scope."""
    pan_regex = re.compile(r"\b(?:\d[ -]*?){13,19}\b")
    logs = [
        "INFO payment_settled tx_id=TX-1001 card_token=SYNTH-CARD-TOKEN-000001",
        "WARN card_retry pan=4000-0000-0000-1234",  # synthetic violation
    ]
    violations = [idx + 1 for idx, line in enumerate(logs) if pan_regex.search(line)]
    assert violations == [2]
    return {"pan_leak_lines": violations, "cde_scope_clean": len(violations) == 0}


def run_all() -> dict[str, Any]:
    return {
        "authority_taxonomy_classifier": example_authority_taxonomy_classifier(),
        "bcbs239_risk_data_quality_gate": example_bcbs239_risk_data_quality_gate(),
        "dora_ict_incident_classifier": example_dora_ict_incident_classifier(),
        "gdpr_erasure_vs_statutory_retention": example_gdpr_erasure_vs_statutory_retention(),
        "pci_dss_pan_scope_validator": example_pci_dss_pan_scope_validator(),
    }


if __name__ == "__main__":
    results = run_all()
    print(f"Executed {len(results)} examples successfully.")
