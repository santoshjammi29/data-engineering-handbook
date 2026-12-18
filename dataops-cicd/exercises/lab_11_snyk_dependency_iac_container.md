# Lab 11: Snyk Dependency, IaC and Container Scanning

> **Level**: `L2/L3 (Practitioner / Senior)` | **Estimated Time**: 75 minutes  
> **Module Alignment**: [`modules/11_enterprise_devsecops_and_security_gates/`](../modules/11_enterprise_devsecops_and_security_gates/README.md)  
> **External Dependency Disclosure**: Live `SnykSecurityScan@1` calls require a Snyk API Token and plan-appropriate entitlements (Open Source, Code, Container, IaC). Local `pip-audit` / dry-run alternatives are provided.

---

## 1. Learning Objective
Configure Snyk Open Source, Code, Container, and IaC scanning in Azure Pipelines with severity thresholds, `snyk monitor` snapshotting, and license-tier awareness.

## 2. Prerequisites
- Node.js + npm (required by `SnykSecurityScan@1`), Python 3.11+

## 3. Architecture
```mermaid
flowchart TB
    Manifest["requirements.txt /<br/>Dockerfile / Terraform"] --> Snyk["SnykSecurityScan@1<br/>(Requires Node + Snyk<br/>Token)"]
    Snyk -->|"testType:<br/>app/code/container"| Sev{"Severity &gt;= High?"}
    Sev -->|"Yes &<br/>failOnIssues=true"| Block["Block Pipeline"]
    Sev -->|"No"| Mon["snyk monitor<br/>(Snapshot for New CVE<br/>Alerts)"]
```

## 4. Repository Files Used
- [`projects/enterprise-azure-data-platform-devops/pipelines/templates/steps/step-snyk-scan.yml`](../projects/enterprise-azure-data-platform-devops/pipelines/templates/steps/step-snyk-scan.yml)
- [`modules/08_containers_and_platform_engineering/aks-worker.dockerfile`](../modules/08_containers_and_platform_engineering/aks-worker.dockerfile)
- [`requirements.txt`](../requirements.txt)

## 5. Step-by-Step Tasks
1. Inspect `step-snyk-scan.yml` and review `testType` options (`app`, `code`, `container`, `command`).
2. Compare `severityThreshold: 'high'` + `failOnIssues: true` vs `monitorWhen: 'always'`.
3. Run the local Python dependency check alternative (`pip check`) to simulate open-source dependency verification offline.

## 6. Complete Code Examples
```yaml
- task: NodeTool@0
  inputs:
    versionSpec: '20.x'
- task: SnykSecurityScan@1
  inputs:
    serviceConnectionEndpoint: 'sc-snyk-ebdp'
    testType: 'app'
    organization: 'finbank-dataops-org'
    severityThreshold: 'high'
    failOnIssues: true
    monitorWhen: 'always'
```

```bash
# Local Offline Alternative (Dependency Integrity Check)
python3 -m pip check
python3 -c "import yaml, pathlib; yaml.safe_load(pathlib.Path('projects/enterprise-azure-data-platform-devops/pipelines/templates/steps/step-snyk-scan.yml').read_text()); print('PASS: Snyk template valid')"
```

## 7. Expected Results
- `python3 -m pip check` exits `0`; YAML validation prints `PASS: Snyk template valid`.

## 8. Common Mistakes
- Running `SnykSecurityScan@1` on a self-hosted agent without `NodeTool@0` (fails because the task requires Node/npm).
- Assuming Snyk Code or License Compliance works on free tiers without verifying organization entitlement.

## 9. Troubleshooting
- **`Missing Node.js binary`**: Prepend `NodeTool@0` (`20.x`) before `SnykSecurityScan@1`.

## 10. Completion Checklist
- [ ] Reviewed `app`, `code`, `container`, and IaC scan modes.
- [ ] Validated `step-snyk-scan.yml` and local `pip check`.

## 11. Extension Challenge
Add a second `SnykSecurityScan@1` step targeting `modules/08_containers_and_platform_engineering/aks-worker.dockerfile` with `testType: 'container'`.

## 12. Interview Questions
1. What is the operational difference between `snyk test` (PR gate) and `snyk monitor` (continuous post-release alerting)?
2. How do you handle a `High` CVE in a transitive dependency when no upstream patch exists yet?
