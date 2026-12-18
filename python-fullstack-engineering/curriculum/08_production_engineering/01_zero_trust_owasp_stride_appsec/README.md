# 08.01 — Zero Trust, OWASP ASVS/API, STRIDE & Envelope Encryption

> **Navigation:** [Level 08](../README.md) · [Next: DevSecOps & Supply Chain →](../02_devsecops_supply_chain_cicd/README.md)

## Objectives
- Evaluate **Zero Trust** access decisions explicitly on every request (verified Entra ID/WIF identity + compliant device + least-privilege scope).
- Combine **RBAC** with **ABAC** (jurisdiction, data classification, business hours) for sensitive banking datasets.
- Automate **OWASP API Security Top 10** and **STRIDE** threat modeling checks.
- Implement **envelope encryption** (AES-256-GCM DEK wrapped by KEK via `cryptography`) alongside deterministic **PAN/IBAN masking & tokenization**.

## Runnable Examples

```bash
uv run python curriculum/08_production_engineering/01_zero_trust_owasp_stride_appsec/zero_trust_owasp_stride_appsec.py
```

Functions in [`zero_trust_owasp_stride_appsec.py`](zero_trust_owasp_stride_appsec.py):
1. `example_zero_trust_policy_engine` — Evaluates identity, MFA, managed device, and private-network posture on every API call.
2. `example_abac_jurisdiction_guard` — Enforces Attribute-Based Access Control restricting UK/EU customer PII by analyst jurisdiction.
3. `example_owasp_api_security_checks` — Audits an API route catalog for authentication, rate limits, and mass-assignment field allowlists.
4. `example_stride_threat_model_builder` — Generates a structured STRIDE threat-and-mitigation matrix for a payment ingestion endpoint.
5. `example_envelope_encryption_and_masking` — Performs real AES-256-GCM envelope encryption via `cryptography` and masks synthetic PANs.
