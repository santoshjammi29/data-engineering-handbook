# Step 01 (`L1` Foundations): Git Workflows, Pre-Commit & Hardened Docker

> **Mastery Level**: `L1` Beginner → Junior DataOps Engineer | **Estimated Time**: 60–90 mins  
> **Prerequisites**: Basic terminal navigation (`bash`/`zsh`), Git CLI installed  
> **Navigation**: [Guide Index](README.md) · [Next: Step 02 IaC & Terraform →](02-iac-terraform-and-cloud-networking.md)

---

## 1. Mental Model: Why Local Discipline Prevents Production Outages

Think of your laptop as the **first quality gate in a factory assembly line**. Every bug, hardcoded secret, or "works on my machine" dependency mismatch caught before `git push` takes **seconds** to fix; the exact same defect caught in `PROD` takes **hours**, triggers a `SEV-1` incident, and requires a formal rollback.

In Step 01, you establish three non-negotiable foundations:
1. **Trunk-Based Git** so `main` is always deployable and history stays clean.
2. **Shift-Left Pre-Commit Hooks** so secrets and syntax errors never leave your laptop.
3. **Hardened Multi-Stage Docker Containers** so your Python/dbt/PySpark jobs run identically everywhere.

---

## 2. Trunk-Based Git Workflow for Data Teams

```mermaid
flowchart LR
    Main1["main (protected)"] -->|"git checkout -b feat/orders-scd2"| Feat["Short-Lived Feature Branch<br/>(1 to 2 days max)"]
    Feat -->|"Pre-commit: Gitleaks + Ruff"| PR["Pull Request + Required CI"]
    PR -->|"Squash Merge + 1 Reviewer"| Main2["main (deployable tag v1.4.0)"]
    Main2 -->|"Auto-Deploy"| Dev["DEV Environment"]
```

### Core Branch Rules (GitHub & Azure Repos)
- **Protect `main`**: Block direct pushes, require at least 1 reviewer, require green CI checks, and enforce **Squash Merge** (one clean atomic commit per PR).
- **Short-Lived Branches**: Keep feature branches (`feat/`, `fix/`, `hotfix/`) alive for `<= 2` days to avoid painful merge conflicts in YAML, SQL, and Terraform files.
- **Conventional Commits**: Prefix commits with `feat:`, `fix:`, `chore:`, `sec:`, or `docs:` so release changelogs and rollback targets are instantly readable.

### Bad vs. Good Practice (Git Branching)

| Dimension | ❌ Bad Practice | ✅ Good Practice | Consequence if Ignored |
| :--- | :--- | :--- | :--- |
| **Branch Lifetime** | Long-lived `dev`, `qa`, `release` branches diverging for weeks | Trunk-based `main` with short-lived feature branches & immutable tags | Merge hell, undocumented hotfixes overwritten in next release |
| **Hotfixes** | Editing a Databricks notebook or SQL proc directly in `PROD` UI | `hotfix/` branch → PR → emergency fast-track CI → merge back to `main` | Next CI/CD deploy silently wipes out the manual `PROD` fix |
| **Secrets in Commits** | Committing `.env`, then deleting it in a second commit | Blocking commits locally with `gitleaks` + server Push Protection | Secret remains permanently readable in `.git/objects` history |

> **Repo Deep Dive**: See [Module 12: Enterprise Git Workflows & Recovery](../../modules/12_enterprise_git_workflows_and_recovery/README.md) and [Lab 01: Git & YAML Basics](../../exercises/lab_01_git_yaml_basics.md).

---

## 3. Shift-Left Pre-Commit Hooks

Install `pre-commit` so every `git commit` automatically runs secret scanning, Python linting (`ruff`), SQL linting (`sqlfluff`), and YAML validation before code ever hits the remote repository:

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/gitleaks/gitleaks
    rev: v8.21.2
    hooks:
      - id: gitleaks
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.8.0
    hooks:
      - id: ruff
        args: [--fix]
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v5.0.0
    hooks:
      - id: check-yaml
      - id: check-json
      - id: end-of-file-fixer
      - id: detect-private-key
```

### Verification Commands (`[READ-ONLY]` Local Check)
```bash
# 1. Install hooks into your local .git/hooks/
pre-commit install

# 2. Run all checks across the entire repository
pre-commit run --all-files
```

---

## 4. Docker in Plain English — Hardened Multi-Stage Containers

A container bundles your **OS userland libraries + Python runtime + pinned dependencies + job code** into an immutable image identified by a cryptographic SHA256 digest.

### Why Beginners Get Burned in Production
- Using `FROM python:3.11` (1 GB+ full image with `gcc`, `curl`, and `bash`) increases attack surface and pull latency.
- Running as default `root` (`UID 0`) lets a compromised container escape or write to mounted host volumes.
- Deploying mutable `:latest` tags makes rollbacks impossible because `:latest` changes silently.

### Production-Grade Multi-Stage Non-Root Containerfile
*(Reference pattern aligned with [Module 08: Containers & AKS](../../modules/08_containers_and_platform_engineering/README.md) and [Security Module 05](../../security/modules/05_devsecops_cicd_and_supply_chain/README.md).)*

```dockerfile
# Stage 1: Builder (has compilers & pip/uv, discarded after build)
FROM python:3.12-slim AS builder

WORKDIR /build
RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN python -m venv /opt/venv \
    && /opt/venv/bin/pip install --no-cache-dir --upgrade pip \
    && /opt/venv/bin/pip install --no-cache-dir -r requirements.txt

# Stage 2: Minimal Hardened Runtime (no compilers, non-root UID 10001)
FROM python:3.12-slim AS runtime

RUN groupadd --gid 10001 appgroup \
    && useradd --uid 10001 --gid 10001 --shell /usr/sbin/nologin --create-home appuser

WORKDIR /app
COPY --from=builder /opt/venv /opt/venv
COPY --chown=appuser:appgroup src/ /app/src/

ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

USER 10001:10001

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD python -c "import sys; sys.exit(0)"

ENTRYPOINT ["python", "-m", "src.main"]
```

### Key Container Hardening Rules
1. **Pin Base Images by Digest**: In `PROD`, pin `FROM python:3.12-slim@sha256:<digest>` so upstream image changes never silently break a build.
2. **Non-Root + Read-Only Filesystem**: Run with `USER 10001` and mount `readOnlyRootFilesystem: true` in Kubernetes (`securityContext`).
3. **Never Bake Secrets Into Images**: Never pass API keys via `ENV` or `ARG` (they remain visible in `docker history`). Inject secrets at runtime via Workload Identity / Key Vault CSI driver.
4. **Always Add `.dockerignore`**: Exclude `.git/`, `.venv/`, `.env`, `*.parquet`, and `__pycache__/` so secrets and bloated local files never enter the Docker build context.

---

## 5. Step-by-Step Verification Checklist

Run these commands locally before opening your first Pull Request:

```bash
# 1. Verify Git branch hygiene (never commit directly to main)
git status && git branch --show-current

# 2. Run unit tests locally
pytest -q

# 3. Build immutable tagged container image (never :latest in prod)
docker build -t dataops-worker:0.1.0 -f Containerfile .

# 4. Verify non-root execution (must print uid=10001, NOT uid=0)
docker run --rm --entrypoint id dataops-worker:0.1.0

# 5. Scan container image for HIGH/CRITICAL CVEs before pushing to registry
trivy image --severity HIGH,CRITICAL --exit-code 1 dataops-worker:0.1.0
```

**Expected Verification Result**:
- `id` outputs `uid=10001(appuser) gid=10001(appgroup)`
- `trivy image` exits with code `0` (zero unpatched `HIGH`/`CRITICAL` CVEs)

---

## 6. Continue Your Path

- **Next Chapter**: [Step 02: Infrastructure as Code — Terraform, Remote State & Cloud Networking →](02-iac-terraform-and-cloud-networking.md)
- **Hands-On Docker Bridge Lab**: [Docker for Data Engineers Lab (Multi-Stage + Compose + Pure-Stdlib Verifier)](../../../data-system-design/labs/docker_for_data_engineers/README.md)
- **Related Hands-On Labs**: [Lab 01: Git & YAML Basics](../../exercises/lab_01_git_yaml_basics.md) · [Lab 16: Git Branching & Recovery](../../exercises/lab_16_git_branching_rebase_recovery.md) · [Lab 07: AKS GitOps, Databricks & Fabric](../../exercises/lab_07_aks_gitops_databricks_fabric.md)
