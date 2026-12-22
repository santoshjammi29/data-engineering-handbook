# Git Internals, Disaster Recovery & DevOps Scripting Deep Dive

A production-focused runbook covering Git's object graph, safe history recovery, worktree workflows, secret remediation, and DevOps scripting guardrails.

## 1. The Git Object Graph (DAG)
- **Blob**: raw file bytes (no filename, content-addressed SHA-1/SHA-256).
- **Tree**: directory listing mapping names and modes to blobs or subtrees.
- **Commit**: pointer to root tree, parent commit(s), author/committer metadata, message.
- **Tag**: lightweight ref or signed annotated object pointing to a commit.

## 2. Binary Search Regression Hunting (`git bisect`)
```bash
git bisect start HEAD v2.4.0
git bisect run pytest tests/test_ledger_reconciliation.py
git bisect reset
```
- Worst-case steps for $N$ commits is $\lceil \log_2 N \rceil$ (1,000 commits → at most 10 test runs).
- Exit code `125` marks an untestable/broken commit as `skip` without aborting the search.

## 3. Parallel Hotfix Isolation (`git worktree`)
```bash
git worktree add ../hotfix-sev1 -b hotfix/sev1-cdc-dedupe origin/main
# Work in ../hotfix-sev1 without stashing or switching branches in main checkout
git worktree remove ../hotfix-sev1
```

## 4. Safe Disaster Recovery Decision Matrix
| Disaster | Safe Command | Never Do |
| :--- | :--- | :--- |
| Bad commit already pushed to `main` | `git revert <sha>` | `git reset --hard && git push --force` |
| Wrong branch deleted locally | `git reflog` → `git branch rescue <sha>` | `git gc --prune=now` |
| Secret committed to history | Rotate secret **first**, then `git filter-repo` + force push coordinated | Assume deleting the line in a new commit removes it |
| Interactive rebase went sideways | `git reset --hard ORIG_HEAD` or recover from `git reflog` | Delete `.git/` and re-clone |
| Need one commit from feature branch | `git cherry-pick -x <sha>` | Blindly merge an unfinished WIP branch |

## 5. DevOps Scripting Safety Rules (`bash` / Python)
- Always start Bash scripts with `set -euo pipefail`.
- Quote every variable expansion (`"$TARGET_DIR"`), validate required env vars (`: "${BUCKET:?must be set}"`).
- Prefer Python stdlib (`pathlib`, `subprocess.run(..., check=True, shell=False)`) over brittle `sed`/`awk` pipelines.
- Lint every script with `shellcheck --severity=error`.

## 6. Rapid-Fire Senior Interview Q&As
1. **Why does `git revert` beat `git reset --hard` on shared branches?** It preserves DAG lineage with a compensating commit so teammates never suffer diverged history.
2. **How long does `git reflog` keep dangling commits?** Defaults: 90 days for reachable refs, 30 days for unreachable commits (`gc.reflogExpireUnreachable`).
3. **Merge vs rebase trade-off?** Merge preserves exact integration topology; rebase yields linear history for bisectability — never rebase commits already pushed to shared branches.
4. **Difference between `git fetch` and `git pull`?** `fetch` updates remote-tracking refs safely with zero working-tree mutation; `pull` runs `fetch` + `merge` (or `rebase`).
5. **What does `git push --force-with-lease` prevent?** It rejects the force push if someone else pushed commits you have not fetched locally.
6. **How do you undo `git add` without losing edits?** `git restore --staged <path>`.
7. **How do you discard unstaged edits safely?** `git restore <path>` (check `git diff` first).
8. **Why rotate a leaked secret even after `git filter-repo`?** Mirrors, forks, CI logs, and developer clones may already hold the exposed credential.
9. **When use `git submodule` vs monorepo vs package registry?** Prefer package registries for versioned libraries and monorepos for tightly coupled tracks; submodules add detach-HEAD friction.
10. **What are Git LFS pointer files?** Small text pointers stored in Git pointing to large binaries in separate LFS object storage.
