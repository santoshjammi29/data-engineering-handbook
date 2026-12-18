# 08.02 — DevSecOps, Software Supply Chain & Regulated CI/CD

> **Navigation:** [Level 08](../README.md) · [← Zero Trust & AppSec](../01_zero_trust_owasp_stride_appsec/README.md) · [Next: Banking Controls →](../03_banking_controls_and_regulations/README.md)

## Objectives
- Gate CI/CD releases with **SAST**, **DAST**, **SCA** (CVSS severity thresholds), **container scanning (Trivy)**, and **secret scanning**.
- Generate **CycloneDX 1.5 SBOMs** and verify **Cosign** keyless OIDC image digest attestations.
- Implement banking **Maker-Checker (4-eyes)** release approvals and **ServiceNow / SM9** change-ticket traceability in GitHub Actions or Azure DevOps.

## Runnable Examples

```bash
uv run python curriculum/08_production_engineering/02_devsecops_supply_chain_cicd/devsecops_supply_chain_cicd.py
```

Functions in [`devsecops_supply_chain_cicd.py`](devsecops_supply_chain_cicd.py):
1. `example_sca_cvss_release_gate` — Evaluates Trivy/SCA findings and blocks deployment on `CRITICAL` or unwaived `HIGH` CVEs.
2. `example_secret_scanner_detector` — Scans code lines for synthetic high-risk token patterns (AWS/Azure/GitHub/private key headers).
3. `example_cyclonedx_sbom_generator` — Builds a valid CycloneDX 1.5 JSON Software Bill of Materials for Python dependencies.
4. `example_cosign_digest_attestation_verifier` — Verifies that production container tags are immutable `@sha256:` digests with signed OIDC provenance.
5. `example_maker_checker_change_control_gate` — Enforces 4-eyes separation of duties (`maker != checker`) and valid ServiceNow `CHG` ticket state.
