# Banking-Grade Engineering Standards & Regulatory Mapping

> **Navigation:** [Track Home](README.md) · [Control Matrix](governance/control-matrix/CONTROL_MATRIX.md) · [Threat Models](governance/threat-models/README.md) · [Compliance Mapping](governance/compliance-mapping/README.md)

> **Important Disclaimer**: This handbook demonstrates illustrative engineering controls using synthetic data. It does **not** represent legal advice, regulatory certification, or production approval for any financial institution. Always verify current jurisdictional requirements with Legal, Risk, and Compliance teams.

## 1. Distinction of Control Sources

| Source Type | Examples | Engineering Implication |
| :--- | :--- | :--- |
| **Legal / Statutory Requirements** | GDPR (EU 2016/679), EU DORA (Regulation 2022/2554), RBI Master Directions (IT Governance, Outsourcing, Data Localisation) | Mandatory obligations within applicable jurisdictions; non-compliance carries regulatory sanctions |
| **Supervisory Principles** | BCBS 239 (Risk Data Aggregation & Risk Reporting), Basel Principles for Operational Resilience | Supervisory expectations enforced via national regulators (PRA, ECB, DNB, Fed, RBI) |
| **Industry Standards** | PCI DSS v4.0.1, ISO/IEC 27001:2022, ISO 22301:2019 | Contractual or certifiable control baselines |
| **Voluntary Frameworks** | NIST SSDF (SP 800-218), NIST Zero Trust (SP 800-207), OWASP ASVS / API Security Top 10 | Authoritative engineering control catalogs |
| **Illustrative Engineering Practices** | Hash-chained local audit log, simulated Maker-Checker API | Demonstrable educational implementations inside this repo |

## 2. Mandatory Banking Controls Implemented in Code
All 30+ controls are implemented, unit-tested, and mapped to evidence in [`governance/control-matrix/CONTROL_MATRIX.md`](governance/control-matrix/CONTROL_MATRIX.md):
- **Financial Accuracy**: `Decimal` ledger math, double-entry balance invariants, control-total reconciliation.
- **Idempotency & Replay Safety**: Durable `idempotency_key` deduplication with payload hash verification.
- **RBAC + Object-Level Authorization (BOLA Defense)**: Role checks + resource ownership/scope enforcement with negative tests.
- **Maker-Checker (Four-Eyes Control)**: Independent approver enforcement where `maker_id != checker_id` is cryptographically and logically enforced.
- **Tamper-Evident Audit Trail**: Append-only SHA-256 hash-chained audit events with correlation IDs.
- **Data Privacy & Classification**: Automated PII masking (`PUBLIC` / `INTERNAL` / `CONFIDENTIAL` / `RESTRICTED`), synthetic tokenization, and retention policies.
- **Governed AI Safety**: Prompt-injection detection, PII redaction before model invocation, read-only tool allowlists, and human-in-the-loop approval for state-changing recommendations.
