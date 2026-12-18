# Banking Data Classification Policy

All datasets, API payloads, logs, and storage containers in the platform are classified into four mandatory tiers (`CTRL-03`):

| Tier | Examples | Storage & Transit | Masking / Logging | Retention |
| :--- | :--- | :--- | :--- | :--- |
| **PUBLIC** | Documentation, synthetic benchmark data | TLS 1.2+ | Standard | Unrestricted |
| **INTERNAL** | Job metrics, aggregate latency SLOs, non-PII schemas | TLS 1.2+, RBAC | Standard | 1–3 years |
| **CONFIDENTIAL** | Corporate counterparty balances, risk models, internal audit logs | Private Link, CMK encryption, Unity Catalog RBAC | No raw payloads in stdout | 5–7 years |
| **RESTRICTED (PII / PCI)** | Customer names, IBAN, PAN, National ID, auth tokens | Private Link, envelope encryption, column masking + RLS | Strictly redacted (`CTRL-07`); never sent to external LLMs | Regulated + GDPR erasure |
