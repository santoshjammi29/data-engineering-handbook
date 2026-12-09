# 08.03 — Banking Controls & Regulatory Engineering

> **Navigation:** [Level 08](../README.md) · [← DevSecOps & Supply Chain](../02_devsecops_supply_chain_cicd/README.md) · [Next: Observability & SRE →](../04_observability_sre_bcdr_finops/README.md)

## Authority Classification (Mandatory Distinction)
Engineers in financial services must never conflate statutory law with supervisory expectations, contractual industry mandates, or voluntary technical standards:

| Framework | Authority Category | Scope & Engineering Implication |
| :--- | :--- | :--- |
| **GDPR** (EU/UK) | **Legal / Statutory** | Lawful basis, data minimization, right to erasure (balanced against statutory ledger retention), 72h breach notification |
| **DORA** (EU Regulation 2022/2554) | **Legal / Statutory** | ICT risk management, major incident reporting, resilience testing, third-party concentration risk |
| **RBI Master Directions** (India) | **Supervisory / Regulatory** | Data localization, outsourcing controls, cyber resilience & auditability for regulated entities |
| **BCBS 239 & Basel Operational Resilience** | **Supervisory Principles** | Risk data aggregation accuracy, lineage, timeliness, adaptability, impact tolerances |
| **PCI DSS v4.0** | **Contractual / Industry Standard** | Cardholder data (PAN) protection, CDE scope minimization, tokenization, encryption |
| **ISO/IEC 27001 & 22301** | **Voluntary / Certifiable Standard** | ISMS controls & Business Continuity Management System (BCMS) |
| **NIST SSDF (SP 800-218) & Zero Trust (SP 800-207)** | **Voluntary Technical Guidance** | Secure software development lifecycle & Zero Trust architecture patterns |
| **Internal 4-Eyes / SHA-256 Ledger Chaining** | **Illustrative Engineering Control** | Concrete Python implementation patterns supporting auditability |

## Runnable Examples

```bash
uv run python curriculum/08_production_engineering/03_banking_controls_and_regulations/banking_controls_and_regulations.py
```

Functions in [`banking_controls_and_regulations.py`](banking_controls_and_regulations.py):
1. `example_authority_taxonomy_classifier` — Classifies regulatory and technical frameworks by legal vs supervisory vs contractual vs voluntary authority.
2. `example_bcbs239_risk_data_quality_gate` — Evaluates BCBS 239 accuracy, completeness, timeliness, and lineage readiness for a risk report.
3. `example_dora_ict_incident_classifier` — Classifies an ICT incident as major/non-major and computes initial notification deadlines.
4. `example_gdpr_erasure_vs_statutory_retention` — Crypto-shreds marketing PII while preserving statutory 7-year financial ledger records.
5. `example_pci_dss_pan_scope_validator` — Verifies non-CDE logs and payloads contain zero raw 16-digit PANs.
