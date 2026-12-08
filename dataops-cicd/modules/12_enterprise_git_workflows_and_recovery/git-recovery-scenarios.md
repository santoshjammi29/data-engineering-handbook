# Enterprise Git Production Recovery Scenarios & Command Decision Tree

> **Purpose**: Step-by-step guided recovery playbooks for 11 real-world Git incidents plus an instant **"Which Git command should I use?"** decision tree labeled `[SAFE]` vs. `[DANGEROUS]`.

---

## 1. "Which Git Command Should I Use?" Decision Tree

```mermaid
flowchart TD
    Start["Git Problem: What do you need to do?"] --> Q1{"Has the change<br/>been pushed?"}

    Q1 -->|"No: Unstaged local edit"| A1["SAFE: git restore -- file.yml<br/>(Discards uncommitted edit)"]
    Q1 -->|"No: Staged via git add"| A2["SAFE: git restore --staged file.yml<br/>(Unstages without deleting edits)"]
    Q1 -->|"No: Committed locally only"| Q2{"Keep edits or<br/>discard completely?"}
    Q2 -->|"Keep edits staged (squash/reword)"| A3["SAFE: git reset --soft HEAD~1"]
    Q2 -->|"Keep edits unstaged"| A4["SAFE: git reset --mixed HEAD~1"]
    Q2 -->|"Discard commit AND edits"| A5["DANGEROUS: git reset --hard HEAD~1"]

    Q1 -->|"Yes: Pushed to shared main/release"| Q3{"Need to undo or<br/>move a commit?"}
    Q3 -->|"Undo pushed commit safely"| A6["SAFE: git revert commit_sha"]
    Q3 -->|"Move one commit to release branch"| A7["SAFE: git cherry-pick -x commit_sha"]
    Q3 -->|"Find which commit broke tests"| A8["SAFE: git bisect start HEAD good_tag"]
    Q3 -->|"Recover deleted local branch/commit"| A9["SAFE: git reflog + git switch -c recover sha"]
    Q3 -->|"Sync feature branch with main"| A10["SAFE: git fetch origin && git rebase origin/main"]
```

---

## 2. Eleven Guided Production Git Recovery Scenarios

### Scenario 1: Accidentally Committed Directly to `main` (Not Pushed Yet)
- **Situation**: Branch protection blocked push, or you are working locally and committed 2 feature commits onto `main`.
- **Solution (Zero lost work)**:
  ```bash
  git branch feat/my-feature        # 1. Save current commits onto a new feature branch
  git reset --hard origin/main      # 2. Rewind local main back to match origin/main
  git switch feat/my-feature        # 3. Continue work cleanly on feature branch
  ```

### Scenario 2: Pushed the Wrong Commit to a Feature Branch or `main`
- **If `main` (shared)**: **Never force-push.** Run `git revert <bad_sha>` and open an emergency PR.
- **If your private feature branch (`feat/x`)**:
  ```bash
  git reset --hard HEAD~1
  git push --force-with-lease origin feat/x   # Safer than --force: aborts if remote changed
  ```

### Scenario 3: Reverting a Broken Production Release on `main`
- **Situation**: Squash PR `#148` (`8d2a190`) broke `Deploy_Prod` ADF parameter mapping.
- **Solution**:
  ```bash
  git switch -c hotfix/revert-pr148 origin/main
  git revert 8d2a190 --no-edit
  git push -u origin hotfix/revert-pr148
  # Open expedited PR to main -> triggers Build_Immutable_Artifacts -> promotes clean artifact
  ```

### Scenario 4: Fixing a Bad Merge Commit on `main`
- **Situation**: A 2-parent merge commit `M9` merged an incomplete branch into `main`.
- **Solution**: Specify `-m 1` (parent 1 = `main` mainline):
  ```bash
  git revert -m 1 <merge_commit_sha>
  ```
  *(Note: If you later want to re-merge that fixed branch, you must `git revert` the revert commit first!)*

### Scenario 5: Recovering a Deleted Branch
- **Situation**: Ran `git branch -D feat/sit-tfvars` before opening the PR.
- **Solution**:
  ```bash
  git reflog | head -n 15
  # Find last commit SHA on deleted branch, e.g. 4c19a88
  git switch -c feat/sit-tfvars 4c19a88
  ```

### Scenario 6: Resolving Merge Conflicts Deterministically (`.sqlproj` / JSON / YAML)
- **Situation**: Rebase or merge hits `CONFLICT (content): Merge conflict in EnterpriseBankingDwh.sqlproj`.
- **Solution**:
  ```bash
  git status                                  # List conflicted files
  # Inspect markers <<<<<<<, =======, >>>>>>> and keep BOTH valid <None Include=... /> lines
  python3 scripts/run_tests.py                # Validate XML/JSON/YAML syntax before continuing!
  git add projects/enterprise-azure-data-platform-devops/sql/EnterpriseBankingDwh/EnterpriseBankingDwh.sqlproj
  git rebase --continue                       # (or git commit if merging)
  ```

### Scenario 7: Recovering from a Failed or Mangled Rebase
- **Situation**: Mid-rebase you resolved 4 conflicts wrong and finished `git rebase --continue`, breaking tests.
- **Solution**:
  ```bash
  git reflog                                  # Locate pre-rebase entry: "rebase (start): checkout origin/main" -> look 1 line below!
  git reset --hard ORIG_HEAD                  # Or explicit SHA from reflog before rebase started
  ```

### Scenario 8: Cherry-Picking an Urgent Production Hotfix
- **Situation**: Fix `f71c02b` landed on `main`, and `release/2026.12` needs *only* that fix immediately.
- **Solution**:
  ```bash
  git switch release/2026.12
  git cherry-pick -x f71c02b
  git push origin release/2026.12
  ```

### Scenario 9: Comparing a Working Build (`v2.3.0`) to a Broken Build (`HEAD`)
- **Solution**:
  ```bash
  git diff --stat v2.3.0..HEAD
  git diff v2.3.0..HEAD -- projects/enterprise-azure-data-platform-devops/pipelines/
  git log --oneline v2.3.0..HEAD
  ```

### Scenario 10: Finding Which Commit Introduced a Pipeline Failure (`git bisect`)
- **Solution**:
  ```bash
  git bisect start
  git bisect bad HEAD
  git bisect good v2.3.0
  git bisect run python3 scripts/run_tests.py
  # Inspect the identified culprit commit, then exit bisect mode:
  git bisect reset
  ```

### Scenario 11: Restoring / Rebuilding from a Known-Good Release Tag
- **Situation**: `v2.3.0` was the last verified `PROD` release; current `main` has 5 unstable commits and you need an immutable hotfix branch from `v2.3.0`.
- **Solution**:
  ```bash
  git fetch --tags
  git switch -c hotfix/from-v2.3.0 v2.3.0
  # Verify tag signature/SHA: git show v2.3.0 --no-patch
  ```
