# Level 08 — Production Engineering, AppSec, Banking Controls & SRE

> **Navigation:** [Curriculum Index](../README.md) · [← Level 07](../07_cloud_platform_engineering/README.md) · [Level 09 →](../09_staff_principal_architecture/README.md)

## Level Overview

Level 08 hardens Python platforms for regulated banking production: **Zero Trust / OWASP / STRIDE / Encryption**, **DevSecOps & Software Supply Chain (SBOM, Cosign, Maker-Checker)**, **Banking Regulations & Control Frameworks (BCBS 239, DORA, GDPR, PCI DSS, RBI, ISO, NIST)**, and **Observability / SRE / BC-DR / FinOps**.

```mermaid
flowchart TB
    A["01 AppSec & Zero Trust<br/>Entra / ABAC / OWASP /<br/>STRIDE"] --> B["02 DevSecOps & Supply<br/>Chain<br/>SAST / SBOM / Cosign /<br/>4-Eyes"]
    B --> C["03 Banking Controls BCBS<br/>239 / DORA / GDPR / PCI"]
    C --> D["04 Observability & SRE<br/>OTel / SLO / DR / Chaos<br/>/ FinOps"]
```

## Modules

| # | Module | Key Topics | Runnable Examples |
| :--- | :--- | :--- | :--- |
| 01 | [Zero Trust, OWASP, STRIDE & AppSec](01_zero_trust_owasp_stride_appsec/README.md) | Zero Trust, Entra ID/WIF, RBAC/ABAC, OWASP ASVS/API, STRIDE, envelope encryption & masking | [`examples.py`](01_zero_trust_owasp_stride_appsec/zero_trust_owasp_stride_appsec.py) |
| 02 | [DevSecOps, Supply Chain & CI/CD](02_devsecops_supply_chain_cicd/README.md) | SAST/DAST/SCA, secret scanning, CycloneDX SBOM, Cosign, GitHub Actions/ADO, Maker-Checker | [`examples.py`](02_devsecops_supply_chain_cicd/devsecops_supply_chain_cicd.py) |
| 03 | [Banking Controls & Regulations](03_banking_controls_and_regulations/README.md) | BCBS 239, Basel, DORA, GDPR, RBI, PCI DSS, ISO 27001/22301, NIST SSDF/ZT (legal vs supervisory vs voluntary) | [`examples.py`](03_banking_controls_and_regulations/banking_controls_and_regulations.py) |
| 04 | [Observability, SRE, BC/DR & FinOps](04_observability_sre_bcdr_finops/README.md) | OpenTelemetry, structlog, Prometheus/Grafana, SLI/SLO, RTO/RPO, chaos engineering, FinOps | [`examples.py`](04_observability_sre_bcdr_finops/observability_sre_bcdr_finops.py) |

## Verification

```bash
uv run pytest -q tests/test_curriculum_l4_l9.py -k "08_production_engineering"
```
