# Lab 12: Gitleaks Secret Scanning and Credential Incident Recovery

> **Level**: `L1/L2 (Foundations / Practitioner)` | **Estimated Time**: 60 minutes  
> **Module Alignment**: [`modules/11_enterprise_devsecops_and_security_gates/`](../modules/11_enterprise_devsecops_and_security_gates/README.md), [`runbooks/05_ci_runner_credential_compromise_and_token_rotation.md`](../reference/runbooks/05_ci_runner_credential_compromise_and_token_rotation.md)

---

## 1. Learning Objective
Run Gitleaks locally and in CI across diffs and full Git history using `.gitleaks.toml`, and practice the exact incident response required when a secret is committed (revocation + history rewrite—never just a follow-up delete commit).

## 2. Prerequisites
- Git CLI, Gitleaks (`>= 8.18`) or Python `test_secret_hygiene`

## 3. Architecture
```mermaid
flowchart TB
    Local["Developer Commit<br/>(.pre-commit-config.yaml)"] --> PR["PR Diff Scan<br/>(step-gitleaks-scan.yml)"]
    PR -->|"Zero Leaks"| Main["Merge to main"]
    Main --> Sched["Weekly Full-History Scan<br/>(security.yml<br/>fetch-depth: 0)"]
    PR -.->|"Leak Detected!"| Resp["1. Revoke & Rotate at<br/>Provider<br/>2. Purge History (git<br/>filter-repo)<br/>3. Audit Access Logs"]
```

## 4. Repository Files Used
- [`.gitleaks.toml`](../.gitleaks.toml)
- [`.pre-commit-config.yaml`](../.pre-commit-config.yaml)
- [`.github/workflows/security.yml`](../../.github/workflows/security.yml)
- [`projects/enterprise-azure-data-platform-devops/pipelines/templates/steps/step-gitleaks-scan.yml`](../projects/enterprise-azure-data-platform-devops/pipelines/templates/steps/step-gitleaks-scan.yml)

## 5. Step-by-Step Tasks
1. Inspect `.gitleaks.toml` custom rules (`azure-storage-connection-string`, `sql-password-connection-string`) and reviewed allowlists.
2. Create an **isolated scratch Git repo in `/tmp/lab12-secret-drill`** (NEVER commit test secrets into this repository!).
3. Commit a dummy synthetic `AKIA...` / storage key string in `/tmp/lab12-secret-drill`, delete it in commit 2, and prove that `gitleaks git` STILL detects it in commit 1!
4. Run `gitleaks dir --config .gitleaks.toml` (if installed) and `python3 -c "from tests.test_repo_quality_gates import test_secret_hygiene; test_secret_hygiene()"` on this handbook repo.

## 6. Complete Code Examples
```bash
# 1. Run repository secret hygiene test locally
python3 -c "from tests.test_repo_quality_gates import test_secret_hygiene; test_secret_hygiene(); print('PASS: Repo clean')"

# 2. If gitleaks CLI is installed locally, scan working tree with repo config
if command -v gitleaks >/dev/null 2>&1; then
  gitleaks dir . --config .gitleaks.toml --redact --verbose
fi
```

## 7. Expected Results
- Handbook repo passes `test_secret_hygiene` and `gitleaks` with 0 leaks.
- Scratch repo drill demonstrates why deleting a secret in commit 2 still leaves it exposed in `git log -p`.

## 8. Common Mistakes
- Running `git rm secrets.txt && git commit` and assuming the credential is safe.
- Adding a blanket `paths = [".*"]` allowlist in `.gitleaks.toml` instead of revoking the secret.

## 9. Troubleshooting
- **False positive on mock UUID**: Add a narrow, documented regex allowlist with justification and review date in `.gitleaks.toml`.

## 10. Completion Checklist
- [ ] Inspected `.gitleaks.toml` rules and allowlists.
- [ ] Verified repository passes `test_secret_hygiene`.
- [ ] Practiced leak detection across Git history in `/tmp`.

## 11. Extension Challenge
Configure `pre-commit install` locally and test that `pre-commit run gitleaks --all-files` passes.

## 12. Interview Questions
1. Why is `git revert` insufficient when an Azure Storage Account Key or PAT is accidentally pushed to a repository?
2. What are the first 3 actions you execute within 15 minutes of a confirmed secret leak?
