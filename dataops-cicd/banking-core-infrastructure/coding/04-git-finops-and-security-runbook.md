# Git CI FinOps, Performance & Security Runbook

## 1. CI Runtime & FinOps Hygiene
- Cache dependencies (`actions/cache` / `npm ci`) and run **Slim CI** (`git diff --name-only`) on monorepos.
- Use shallow clones (`fetch-depth: 1`) for build jobs; reserve full history for `gitleaks` / `git bisect`.

## 2. Git Security Gates
- Enable `gitleaks` in `.githooks/pre-push` AND server-side GitHub Secret Scanning + Push Protection.
- Enforce signed commits, branch protection on `main`, and zero direct force-pushes.

## 3. Fast Recovery Matrix
| Incident | First Command | Safe Action |
| :--- | :--- | :--- |
| Accidental `reset --hard` | `git reflog -n 10` | `git branch recovery <SHA>` |
| Bad merge on `main` | `git log --merges -n 5` | `git revert -m 1 <SHA>` |
| Secret committed | Rotate credential FIRST | `gitleaks detect` + `git filter-repo` |
| Regression in 1,000 commits | `git bisect start HEAD <good>` | `git bisect run pytest -q` |
