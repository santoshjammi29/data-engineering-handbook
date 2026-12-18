# Lab 01: Git Trunk-Based Workflow, Branch Policies & Azure Pipelines YAML Basics

> **Level**: `L1 (Foundations)` | **Estimated Time**: 60 minutes  
> **Prerequisites**: Git CLI (`>= 2.40`), Python 3 (`>= 3.10`), basic terminal usage  
> **Curriculum Alignment**: [`curriculum/level_1_foundations.md`](../curriculum/level_1_foundations.md)

---

## Learning Objectives
1. Practice **Trunk-Based Development** with short-lived feature branches and clean conventional commits.
2. Author a syntactically valid starter **Azure Pipelines YAML** file (`trigger`, `pr`, `pool`, `variables`, `steps`).
3. Validate YAML syntax locally before pushing to a repository.

---

## Exercises

### Exercise 1.1 — Create a Trunk-Based Feature Branch & Clean Commit
Create an isolated branch from `main`, inspect `.gitignore` exclusions for build outputs (`bin/`, `obj/`, `*.dacpac`, `.terraform/`), and stage a test pipeline file.

```bash
git checkout -b feat/lab01-starter-pipeline
mkdir -p /tmp/lab01-azure-ci
cat <<'EOF' > /tmp/lab01-azure-ci/azure-pipelines-starter.yml
trigger:
  branches:
    include:
      - main

pr:
  branches:
    include:
      - main

pool:
  vmImage: 'ubuntu-latest'

variables:
  environmentName: 'dev'
  projectCode: 'ebdp'

steps:
  - checkout: self
    fetchDepth: 1

  - script: |
      echo "Validating $(projectCode) for environment $(environmentName)"
      python3 --version
    displayName: 'Run CI Environment Check'
EOF
```

### Exercise 1.2 — Simulate Azure Repos Branch Policy Checks Locally
In Azure Repos, branch policies enforce:
- Minimum reviewer count (`>= 2` for `main` in regulated banking repos)
- Linked Azure Boards work item
- Build validation pipeline passing
- Comment resolution + Squash merge

Inspect commit hygiene locally:
```bash
git status
git diff --stat
```

### Exercise 1.3 — Parse and Validate YAML Structure
Validate that the starter YAML has no indentation errors, duplicate keys, or tabs.

---

## Verification Commands

```bash
# 1. Validate YAML syntax with Python PyYAML (or check indentation & colons)
python3 -c "import yaml, pathlib; data = yaml.safe_load(pathlib.Path('/tmp/lab01-azure-ci/azure-pipelines-starter.yml').read_text()); print('Triggers:', data['trigger'], 'Steps:', len(data['steps']))"

# 2. Verify no tabs exist in YAML (tabs break YAML parsers)
grep -n $'\t' /tmp/lab01-azure-ci/azure-pipelines-starter.yml || echo "PASS: No tab characters found"

# 3. Verify branch naming convention
git rev-parse --abbrev-ref HEAD
```

---

## Deliverables
- [ ] Validated `/tmp/lab01-azure-ci/azure-pipelines-starter.yml` parsing cleanly with `yaml.safe_load`.
- [ ] Demonstrated clean feature branch creation (`feat/lab01-starter-pipeline`) without committing build artifacts or secrets.
- [ ] Documented the 4 mandatory Azure Repos branch policy controls for `main`.
