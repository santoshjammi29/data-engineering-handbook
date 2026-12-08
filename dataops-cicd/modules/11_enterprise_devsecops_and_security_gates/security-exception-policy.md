# Enterprise Security Gate Policy & Exception Governance

> **Scope**: Applies to all repositories delivering into `DEV`, `TEST`, `SIT`, `UAT`, and `PROD` under the Enterprise Banking Data Platform (`ebdp`).

---

## 1. Severity Enforcement Matrix

| Finding Category | Severity | Blocks PR Merge (`main`)? | Blocks `UAT`/`PROD` Release? | Required Action |
|---|---|---|---|---|
| **Leaked Secret (Gitleaks)** | Any (`Critical`) | **Yes (Immediate)** | **Yes (Immediate)** | Revoke/rotate credential immediately + purge Git history (`git filter-repo`) |
| **SAST Vulnerability (SonarQube / Checkmarx)** | `Critical` / `High` | **Yes** | **Yes** | Remediate in code or obtain time-boxed AppSec exception |
| **SAST / Code Smell** | `Medium` / `Low` | Warning (or Sonar New Code Gate) | No (tracked in Azure Boards) | Resolve within current/next sprint |
| **SCA Dependency CVE (Checkmarx / Snyk)** | `Critical` | **Yes** | **Yes** | Upgrade package or apply compensating WAF/network control + exception |
| **SCA Dependency CVE** | `High` | **Yes** (if fix available) | **Yes** (unless exception approved) | Upgrade within 14 days SLA |
| **IaC Misconfiguration (Public Storage / Open NSG / Non-RBAC KV)** | `Critical` / `High` | **Yes** | **Yes** | Fix HCL/Bicep before merge |
| **OSS License Violation (GPL/AGPL in proprietary runtime)** | `High` | **Yes** | **Yes** | Replace dependency or obtain Legal sign-off |

---

## 2. Mandatory Exception Record Schema

No exception may be permanent. Every suppression in `.gitleaks.toml`, SonarQube (`Won't Fix`), Checkmarx One (`Not Exploitable`), or `.snyk` MUST map to a tracked Azure Boards Work Item containing:

```yaml
exceptionId: "SEC-EXC-2026-014"
tool: "Snyk Open Source"
findingId: "SNYK-PYTHON-URLLIB3-999999"
severity: "High"
affectedArtifact: "projects/enterprise-azure-data-platform-devops/requirements.txt"
owner: "Platform Tech Lead (role-based alias)"
justification: "Vulnerable HTTP redirect path is unreachable; runner executes strictly inside isolated VNet with outbound proxy allowlist."
compensatingControl: "Private VNet egress firewall + non-root container runtime"
approvedBy: "Enterprise AppSec Lead"
createdUtc: "2026-12-01"
expiryUtc: "2027-02-28"   # Maximum 90 calendar days; pipeline fails automatically after expiry!
auditTrailUrl: "https://dev.azure.com/finbank-dataops-org/EnterpriseBankingDataPlatform/_workitems/edit/4821"
```
