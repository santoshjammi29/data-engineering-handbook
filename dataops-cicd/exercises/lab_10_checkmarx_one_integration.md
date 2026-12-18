# Lab 10: Checkmarx One Pipeline Integration (SAST, SCA & IaC)

> **Level**: `L2/L3 (Practitioner / Senior)` | **Estimated Time**: 75 minutes  
> **Module Alignment**: [`modules/11_enterprise_devsecops_and_security_gates/`](../modules/11_enterprise_devsecops_and_security_gates/README.md)  
> **External Dependency Disclosure**: Live `CheckmarxAST@2` execution requires a Checkmarx One tenant, license, and Service Connection. Safe local/mock verification is included.

---

## 1. Learning Objective
Integrate Checkmarx One (`CheckmarxAST@2` wrapping `cx scan create`) into Azure Pipelines for unified SAST, SCA, and IaC security scanning with severity thresholds and suppression governance.

## 2. Prerequisites
- [Lab 09](lab_09_sonarqube_quality_gates.md)
- Understanding of SAST vs SCA vs IaC scanning

## 3. Architecture
```mermaid
flowchart TB
    Src["Repo Source + Terraform<br/>+ SQL"] --> CX["CheckmarxAST@2<br/>(API Key / OAuth Service<br/>Connection)"]
    CX --> Scan["cx scan create<br/>--scan-types<br/>sast,sca,iac-security"]
    Scan --> Gate{"High SAST &gt; 0 or<br/>Critical SCA &gt; 0?"}
    Gate -->|"Yes"| Fail["Fail Pipeline + Log<br/>ScanID"]
    Gate -->|"No"| Pass["Emit<br/>CHECKMARXAST_CXONESCANID<br/>+ Continue"]
```

## 4. Repository Files Used
- [`projects/enterprise-azure-data-platform-devops/pipelines/templates/steps/step-checkmarx-scan.yml`](../projects/enterprise-azure-data-platform-devops/pipelines/templates/steps/step-checkmarx-scan.yml)
- [`modules/11_enterprise_devsecops_and_security_gates/security-exception-policy.md`](../modules/11_enterprise_devsecops_and_security_gates/security-exception-policy.md)

## 5. Step-by-Step Tasks
1. Review `step-checkmarx-scan.yml` and note how `CheckmarxOneServiceConnection`, `projectName`, `branchName`, `tenantName`, and `additionalParams` map to `cx scan create`.
2. Inspect `--threshold sast-high=0;sca-critical=0` and `--sast-incremental` for fast PR scans.
3. Draft a mock AppSec exception record using `security-exception-policy.md` with a <= 90-day expiry date.
4. Run the local YAML & policy validation script below.

## 6. Complete Code Examples
```yaml
- task: CheckmarxAST@2
  inputs:
    CheckmarxOneServiceConnection: 'sc-checkmarx-one-ebdp'
    projectName: 'ebdp-enterprise-data-platform'
    branchName: '$(Build.SourceBranchName)'
    tenantName: 'finbank-security-tenant'
    additionalParams: '--scan-types sast,sca,iac-security --threshold sast-high=0;sca-critical=0 --sast-incremental'
```

```bash
# Local Validation (Mock Mode — No Checkmarx License Required)
python3 - <<'PY'
import pathlib, yaml
p = pathlib.Path("projects/enterprise-azure-data-platform-devops/pipelines/templates/steps/step-checkmarx-scan.yml")
data = yaml.safe_load(p.read_text())
assert "CheckmarxAST@2" in p.read_text()
assert "CHECKMARXAST_CXONESCANID" in p.read_text()
print("PASS: Checkmarx One template validated cleanly.")
PY
```

## 7. Expected Results
- Template parses cleanly and logs `PASS: Checkmarx One template validated cleanly.`

## 8. Common Mistakes
- Passing `--nowait` in a release gate (causes pipeline to pass immediately without checking scan vulnerabilities!).
- Allowing developers to mark findings `Not Exploitable` without AppSec approval or expiry dates.

## 9. Troubleshooting
- **`401 Unauthorized` on `CheckmarxAST@2`**: Check regional Server Base URL (`ast.checkmarx.net` vs `eu.ast.checkmarx.net`) and verify `plugin-scanner` role on the API key.

## 10. Completion Checklist
- [ ] Validated `step-checkmarx-scan.yml` inputs and `CHECKMARXAST_CXONESCANID` audit output.
- [ ] Authored a time-boxed exception record.

## 11. Extension Challenge
Add `--filter` exclusions for test fixtures while keeping production `infra/` and `sql/` paths 100% scanned.

## 12. Interview Questions
1. How do you keep Checkmarx One PR scans fast without sacrificing full-repo security on `main`?
2. How do you govern false positives in SAST tools for regulated financial-services audits?
