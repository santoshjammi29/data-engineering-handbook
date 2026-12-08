# Lab 02: Multi-Stage Azure Pipelines, YAML Templates & Environment Approvals

> **Level**: `L2 (Practitioner)` | **Estimated Time**: 90 minutes  
> **Prerequisites**: [Lab 01](lab_01_git_yaml_basics.md), Azure DevOps organization (free tier or sandbox)  
> **Flagship Reference**: [`projects/enterprise-azure-data-platform-devops/pipelines/`](../projects/enterprise-azure-data-platform-devops/pipelines/)

---

## Learning Objectives
1. Refactor monolithic CI/CD YAML into **parameterized `templates/`** with strict typed parameters (`string`, `boolean`, `object`).
2. Implement the **Build Once, Deploy Many** pattern using `PublishPipelineArtifact@1` and `DownloadPipelineArtifact@2`.
3. Configure **Azure DevOps Environments** (`ebdp-dev`, `ebdp-test`, `ebdp-uat`, `ebdp-prod`) with approval gates and branch control checks.

---

## Exercises

### Exercise 2.1 — Inspect Parameterized Template Composition
Examine the flagship master pipeline and `pr-validation.yml` template:
- [`azure-pipelines-master.yml`](../projects/enterprise-azure-data-platform-devops/pipelines/azure-pipelines-master.yml)
- [`templates/pr-validation.yml`](../projects/enterprise-azure-data-platform-devops/pipelines/templates/pr-validation.yml)

Notice how compile-time expressions (`${{ parameters.deployProd }}`) control stage expansion while runtime conditions (`eq(variables['Build.SourceBranch'], 'refs/heads/main')`) block PRs from deploying.

### Exercise 2.2 — Author a Reusable Stage-Validation Template
Create a reusable template in `/tmp/lab02-templates/smoke-check-template.yml` that accepts `environmentName` (restricted via `values`) and `serviceConnection`:

```yaml
parameters:
  - name: environmentName
    type: string
    values:
      - dev
      - test
      - uat
      - prod
  - name: serviceConnection
    type: string

jobs:
  - deployment: SmokeCheck_${{ parameters.environmentName }}
    displayName: 'Smoke Check (${{ parameters.environmentName }})'
    environment: 'ebdp-${{ parameters.environmentName }}'
    strategy:
      runOnce:
        deploy:
          steps:
            - download: current
              artifact: 'ebdp-platform-bundle'
            - script: |
                echo "Verified immutable bundle for ${{ parameters.environmentName }} using ${{ parameters.serviceConnection }}"
              displayName: 'Verify Artifact Presence'
```

### Exercise 2.3 — Configure Environment Approval & Branch Control Gates
In Azure DevOps (`Pipelines -> Environments`):
1. Create `ebdp-uat` and `ebdp-prod`.
2. Add **Approvals** check requiring a Platform Lead sign-off (never allow self-approval in `prod`).
3. Add **Branch Control** check restricting deployment to `refs/heads/main`.

---

## Verification Commands

```bash
# 1. Validate all YAML files in the flagship pipeline suite
python3 -c "
import yaml, pathlib
for p in sorted(pathlib.Path('projects/enterprise-azure-data-platform-devops/pipelines').rglob('*.yml')):
    yaml.safe_load(p.read_text(encoding='utf-8'))
    print('PASS YAML:', p)
"

# 2. Verify every stage in azure-pipelines-master.yml has explicit dependsOn
grep -n "dependsOn:" projects/enterprise-azure-data-platform-devops/pipelines/azure-pipelines-master.yml
```

---

## Deliverables
- [ ] All 8 flagship pipeline YAML files validated with zero syntax errors.
- [ ] Custom `smoke-check-template.yml` created with `values:` constraint on `environmentName`.
- [ ] Documented Azure DevOps Environment checks (`Approvals`, `Branch Control`, `Business Hours`) for `ebdp-prod`.
