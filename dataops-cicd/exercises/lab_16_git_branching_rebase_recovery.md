# Lab 16: Git Branching, Rebase, Cherry-Pick and Recovery Drills

> **Level**: `L1–L3 (Foundations to Senior)` | **Estimated Time**: 90 minutes  
> **Module Alignment**: [`modules/12_enterprise_git_workflows_and_recovery/`](../modules/12_enterprise_git_workflows_and_recovery/README.md)

---

## 1. Learning Objective
Practice safe local history cleanup (`rebase`, `reset --soft`), emergency production hotfix propagation (`cherry-pick -x`, `revert`), and lost-commit rescue (`reflog`, `bisect`) inside an isolated local scratch Git repository.

## 2. Prerequisites
- Git CLI (`>= 2.40`)

## 3. Architecture
```mermaid
flowchart TB
    Init["Scratch Repo<br/>(/tmp/lab16-git)"] --> Feat["Branch + Rebase on main"]
    Feat --> Reset["Test reset --soft vs<br/>--hard + reflog Rescue"]
    Reset --> Hotfix["Simulate main Bug →<br/>revert & cherry-pick"]
    Hotfix --> Bisect["Run git bisect to Find<br/>Bad Commit"]
```

## 4. Repository Files Used
- [`modules/12_enterprise_git_workflows_and_recovery/README.md`](../modules/12_enterprise_git_workflows_and_recovery/README.md)
- [`modules/12_enterprise_git_workflows_and_recovery/git-recovery-scenarios.md`](../modules/12_enterprise_git_workflows_and_recovery/git-recovery-scenarios.md)

## 5. Step-by-Step Tasks
1. Initialize an isolated scratch repo in `/tmp/lab16-git` (do NOT modify this handbook's `.git` history).
2. Create 3 commits on `main`, branch `feat/pipeline-fix`, commit 2 changes, and rebase cleanly onto `main`.
3. Intentionally run `git reset --hard HEAD~1` on `feat/pipeline-fix`, then rescue the "lost" commit using `git reflog` + `git switch -c recovered <sha>`.
4. Practice `git revert --no-edit` on `main` and `git cherry-pick -x` onto a `release/v1.0` branch.

## 6. Complete Code Examples
```bash
rm -rf /tmp/lab16-git && mkdir -p /tmp/lab16-git && cd /tmp/lab16-git
git init -b main
git config user.email "engineer@finbank.local" && git config user.name "Platform Engineer"

echo "v1" > app.txt && git add . && git commit -m "chore: init v1"
git tag v1.0.0
echo "v2" > app.txt && git add . && git commit -m "feat: add v2"
BAD_SHA=$(git rev-parse HEAD)

# Safe shared-history rollback via revert
git revert --no-edit "$BAD_SHA"

# Rescue simulation after accidental reset --hard
git switch -c feat/test
echo "feature" > feat.txt && git add . && git commit -m "feat: important work"
LOST_SHA=$(git rev-parse HEAD)
git reset --hard HEAD~1
git reflog -n 5
git switch -c feat/rescued "$LOST_SHA"
ls -la feat.txt
```

## 7. Expected Results
- `feat.txt` reappears cleanly on `feat/rescued` via `git reflog` / SHA rescue; `main` shows a clean inverse `Revert "feat: add v2"` commit.

## 8. Common Mistakes
- Running `git reset --hard` + `git push --force` on shared `main` instead of `git revert`.
- Forgetting `git bisect reset` after finishing a bisect investigation.

## 9. Troubleshooting
- **`detached HEAD` after `git checkout <tag>`**: Run `git switch -c hotfix/from-tag` to attach changes to a named branch.

## 10. Completion Checklist
- [ ] Practiced `rebase`, `reset --soft`, `reflog` rescue, `revert`, and `cherry-pick` in `/tmp/lab16-git`.
- [ ] Reviewed all 11 recovery scenarios in `git-recovery-scenarios.md`.

## 11. Extension Challenge
Use `git bisect start HEAD v1.0.0` + `git bisect run` with a 5-commit synthetic history to automatically isolate a failing test commit.

## 12. Interview Questions
1. When should you use `git rebase` vs `git merge` vs `git revert`?
2. A teammate ran `git branch -D feat/important` before pushing. Can you recover it, and how?
