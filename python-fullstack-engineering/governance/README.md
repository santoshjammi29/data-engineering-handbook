# Banking Governance, Risk & Compliance (GRC)

Audit-ready governance artifacts mapping engineering controls directly to runnable code, automated pytest assertions, and banking regulatory standards.

## Structure

| Path | Description |
| :--- | :--- |
| [`control-matrix/CONTROL_MATRIX.md`](control-matrix/CONTROL_MATRIX.md) | 32 implemented banking controls (`CTRL-01`..`CTRL-32`) mapped to code, tests, evidence, owners, and standards |
| [`control-matrix/controls.py`](control-matrix/controls.py) | Runnable Python control validators executed in CI (`tests/test_governance_and_benchmarks.py`) |
| [`data-classification/README.md`](data-classification/README.md) | 4-tier data classification policy (Public, Internal, Confidential, Restricted/PII/PCI) |
| [`threat-models/README.md`](threat-models/README.md) | STRIDE threat models for API, ETL Lakehouse, AI Assistant, and Analyst UI |
| [`risk-register/README.md`](risk-register/README.md) | Quantified platform risk register with likelihood, impact, mitigations, and residual risk |
| [`compliance-mapping/README.md`](compliance-mapping/README.md) | Cross-walk to BCBS 239, DORA, GDPR, PCI DSS, ISO 27001, ISO 22301, RBI, NIST SSDF/ZT, OWASP |

> **Transparency Principle**: Every control explicitly states whether it is **Locally Implemented & Tested** in this repository (e.g., Decimal math, PII redaction, maker-checker enforcement, hash-chained audit logs, prompt-injection filters) or **Simulated Locally / Enterprise Integration Blueprint** (e.g., Entra ID SSO, Azure Key Vault HSM, ServiceNow CAB, SIEM forwarding).
