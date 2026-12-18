# Lab 09: SonarQube Integration and Quality Gate Enforcement

> **Level**: `L2 (Practitioner)` | **Estimated Time**: 75 minutes  
> **Module Alignment**: [`modules/11_enterprise_devsecops_and_security_gates/`](../modules/11_enterprise_devsecops_and_security_gates/README.md)  
> **External Dependency Disclosure**: Live SonarQube Server/Cloud analysis requires a SonarQube instance or SonarCloud account and token. A local mock/dry-run validation path is provided below.

---

## 1. Learning Objective
Configure SonarQube Server (`@8`) and SonarQube Cloud (`@3`) inside Azure Pipelines using `sonar.qualitygate.wait=true` so failing New-Code quality gates block Pull Request merges.

## 2. Prerequisites
- Completed [Lab 02](lab_02_azure_pipelines_multistage_templates.md)
- Python 3.11+, Git, and optional SonarQube Server/Cloud trial workspace

## 3. Architecture
```mermaid
flowchart TB
    Code["PR Code Change"] --> Prep["SonarQubePrepare@8<br/>(Service Connection +<br/>ProjectKey)"]
    Prep --> Build["Build & Unit Tests<br/>(Coverage XML)"]
    Build --> Analyze["SonarQubeAnalyze@8<br/>(Java 17+ Scanner)"]
    Analyze --> Pub["SonarQubePublish@8<br/>(Poll Quality Gate)"]
    Pub -->|"Gate = ERROR"| Block["Block PR Merge via<br/>Branch Policy"]
    Pub -->|"Gate = OK"| Allow["Allow Build & Promotion"]
```

## 4. Repository Files Used
- [`projects/enterprise-azure-data-platform-devops/pipelines/templates/steps/step-sonarqube-scan.yml`](../projects/enterprise-azure-data-platform-devops/pipelines/templates/steps/step-sonarqube-scan.yml)
- [`projects/enterprise-azure-data-platform-devops/pipelines/templates/jobs/job-code-quality.yml`](../projects/enterprise-azure-data-platform-devops/pipelines/templates/jobs/job-code-quality.yml)
- [`modules/11_enterprise_devsecops_and_security_gates/azure-pipelines-devsecops.yml`](../modules/11_enterprise_devsecops_and_security_gates/azure-pipelines-devsecops.yml)

## 5. Step-by-Step Tasks
1. Inspect `step-sonarqube-scan.yml` and compare `SonarQubePrepare@8` (Server) vs `SonarCloudPrepare@3` (Cloud).
2. Create a mock `sonar-project.properties` locally in `/tmp/lab09-sonar/` defining `sonar.projectKey`, `sonar.sources`, `sonar.exclusions`, and `sonar.qualitygate.wait=true`.
3. Configure Azure Repos Branch Policy → **Build Validation** (Required) targeting `PR_Validation` so a failed `SonarQubePublish@8` poll blocks merge.
4. *(Mock / Local Alternative)* Run a local Python simulation verifying `qualitygate.wait=true` and `pollingTimeoutSec` are present in the step template.

## 6. Complete Code Examples
```yaml
# Excerpt from step-sonarqube-scan.yml (SonarQube Server @8)
- task: SonarQubePrepare@8
  inputs:
    SonarQube: 'sc-sonarqube-ebdp'
    scannerMode: 'cli'
    configMode: 'manual'
    cliProjectKey: 'finbank-ebdp-data-platform'
    extraProperties: |
      sonar.qualitygate.wait=true
      sonar.exclusions=**/bin/**,**/obj/**,**/.terraform/**
- task: SonarQubeAnalyze@8
  inputs:
    jdkversion: 'JAVA_HOME_17_X64'
- task: SonarQubePublish@8
  inputs:
    pollingTimeoutSec: '300'
```

```bash
# Local Dry-Run Verification (No SonarQube License Required)
python3 - <<'PY'
import pathlib, yaml
doc = yaml.safe_load(pathlib.Path("projects/enterprise-azure-data-platform-devops/pipelines/templates/steps/step-sonarqube-scan.yml").read_text())
text = pathlib.Path("projects/enterprise-azure-data-platform-devops/pipelines/templates/steps/step-sonarqube-scan.yml").read_text()
assert "SonarQubePrepare@8" in text and "SonarQubePublish@8" in text
assert "sonar.qualitygate.wait=true" in text
print("PASS: SonarQube v8 Quality Gate blocking configuration verified.")
PY
```

## 7. Expected Results
- Script outputs `PASS: SonarQube v8 Quality Gate blocking configuration verified.`
- With `enableSonarQube: false`, the pipeline runs cleanly in dry-run mode; with `enableSonarQube: true` and a live service connection, failing Quality Gates abort the job.

## 8. Common Mistakes
- Using deprecated `@7` tasks without Java 17+ or omitting `sonar.qualitygate.wait=true` (scanner uploads report and passes even when Quality Gate is RED).
- Making the PR Build Validation policy *Optional* instead of *Required* in Azure Repos.

## 9. Troubleshooting
- **`Polling timeout` in `SonarQubePublish@8`**: Increase `pollingTimeoutSec` to `300`+ or check SonarQube Compute Engine background task queue.
- **`JAVA_HOME_17_X64 not found`**: Ensure self-hosted agents have JDK 17 or 21 installed.

## 10. Completion Checklist
- [ ] Inspected `step-sonarqube-scan.yml` (`@8` Server and `@3` Cloud).
- [ ] Executed local YAML & quality-gate assertion check.
- [ ] Documented Azure Repos PR Build Validation enforcement.

## 11. Extension Challenge
Add `sonar.cs.opencover.reportsPaths` and `sonar.python.coverage.reportPaths` to enforce >= 80% New Code coverage on SQL/Python unit tests.

## 12. Interview Questions
1. Why is `SonarQubeAnalyze@8` alone insufficient to block a bad PR in Azure DevOps?
2. What is the difference between **Clean as You Code (New Code Quality Gate)** and legacy overall thresholds?
