# Enterprise Security Gate Policy & Exception Governance

> **Scope**: Applies to all repositories delivering into `DEV`, `TEST`, `SIT`, `UAT`, and `PROD` under the Enterprise Banking Data Platform (`ebdp`).

---

## 1. Severity Enforcement Matrix

| Finding Category | Severity | Blocks PR Merge (`main`)? | Blocks `UAT`/`PROD` Release? | Required Action |
|---|---|---|---|---|
| **Leaked Secret (Gitleaks / TruffleHog / GHAS Push Protection)** | Any (`Critical`) | **Yes (Immediate)** | **Yes (Immediate)** | Revoke/rotate credential immediately (< 15 min) + purge Git history (`git filter-repo`) |
| **SAST Vulnerability (Fortify SCA/FoD / Checkmarx One / SonarQube / Semgrep)** | `Critical` / `High` | **Yes** (Sonar/Semgrep on PR; Fortify/Checkmarx on PR or release) | **Yes** | Remediate in code or obtain time-boxed AppSec exception |
| **SAST / Code Smell / Security Hotspot** | `Medium` / `Low` | Warning (or Sonar New Code Gate) | No (tracked in Azure Boards) | Resolve within current/next sprint |
| **SCA / Container CVE (Snyk / Trivy / Checkmarx / JFrog Xray)** | `Critical` | **Yes** | **Yes** | Upgrade package/base image or apply compensating network control + exception |
| **SCA / Container CVE** | `High` | **Yes** (if fix available) | **Yes** (unless exception approved) | Upgrade within 14 days SLA |
| **IaC & Policy-as-Code Violation (Checkov / Trivy IaC / OPA Conftest)** | `Critical` / `High` | **Yes** | **Yes** | Fix Terraform/Bicep/K8s manifest before merge |
| **OSS License Violation (GPL/AGPL in proprietary runtime)** | `High` | **Yes** | **Yes** | Replace dependency or obtain Legal sign-off |

---

## 2. Mandatory Exception Record Schema

No exception may be permanent. Every suppression in `.gitleaks.toml`, `.secrets.baseline`, SonarQube (`Won't Fix`), OpenText Fortify SSC/FoD (`Not an Issue`), Checkmarx One (`Not Exploitable`), `.snyk`, `.trivyignore`, or `.checkov.yaml` MUST map to a tracked Azure Boards Work Item containing:

```yaml
exceptionId: "SEC-EXC-2026-014"
tool: "OpenText Fortify SCA / Snyk Open Source"
findingId: "FORTIFY-PY-SQLI-8821 / SNYK-PYTHON-URLLIB3-999999"
severity: "High"
affectedArtifact: "projects/enterprise-azure-data-platform-devops/requirements.txt"
owner: "Platform Tech Lead (role-based alias)"
justification: "Vulnerable HTTP redirect path is unreachable; runner executes strictly inside isolated VNet with outbound proxy allowlist."
compensatingControl: "Private VNet egress firewall + non-root container runtime"
approvedBy: "Enterprise AppSec Lead"
createdUtc: "2026-12-08"
expiryUtc: "2027-03-08"   # Maximum 90 calendar days; pipeline fails automatically after expiry!
auditTrailUrl: "https://dev.azure.com/finbank-dataops-org/EnterpriseBankingDataPlatform/_workitems/edit/4821"
```
