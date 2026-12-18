# Module 12 (Module L): Enterprise Git Workflows, Visualization & Recovery

> **Mastery Level**: `L1`–`L3` Foundations to Senior Engineer | **Domain**: Git Internals, Branching Strategies, Commit Graphs, Advanced History Operations & Production Recovery  
> **Companion Guide**: [`git-recovery-scenarios.md`](./git-recovery-scenarios.md) (11 Production Incident Drills + Command Decision Tree)

---

## 1. The Four-Zone Git Lifecycle

```mermaid
flowchart TB
    WD["Working Directory<br/>(Untracked / Modified<br/>files)"] -->|"git add file"| SA["Staging Area / Index<br/>(Snapshot prepared)"]
    SA -->|"git commit -m msg"| LR["Local Repository<br/>(.git/objects +<br/>refs/heads)"]
    LR -->|"git push origin<br/>feat/x"| RR["Remote Repository<br/>(Azure Repos / GitHub)"]
    RR -->|"git fetch origin"| LR
    RR -->|"git pull (fetch +<br/>merge/rebase)"| WD
    LR -.->|"git restore --staged<br/>file"| WD
```

### Core Daily Commands (With Real Mechanics)

| Command | What Changes | Example & Output |
|---|---|---|
| `git init` | Initializes `.git/` object database & `HEAD -> refs/heads/main` | `Initialized empty Git repository in .../ebdp/.git/` |
| `git clone <url>` | Downloads remote objects, sets `origin`, checks out `main` | `Cloning into 'dataops-cicd-handbook'...` |
| `git status` | Compares `HEAD` vs Index vs Working Directory | `On branch feat/dacpac-fix / Changes not staged for commit:` |
| `git add <path>` | Hashes blob into `.git/objects/` & updates Index | `git add pipelines/azure-pipelines-master.yml` |
| `git commit -m "..."` | Creates immutable commit object (`tree` + `parent` + `author`) | `[feat/dacpac-fix 8a4f2c1] fix: add BlockOnPossibleDataLoss guard` |
| `git push -u origin <br>` | Uploads reachable commit objects & updates remote ref | `To https://dev.azure.com/... * [new branch] feat/dacpac-fix -> feat/dacpac-fix` |
| `git fetch --prune` | Updates `origin/*` remote-tracking refs **without** touching working files | `From https://... - [deleted] (none) -> origin/merged-feat` |
| `git pull --ff-only` | Runs `git fetch` + fast-forward merge (never creates accidental merge bubbles) | `Updating 3b1a0c2..9d4e7f1 / Fast-forward` |
| `git log --oneline --graph -n 10` | Visualizes commit DAG topology | `* 9d4e7f1 (HEAD -> main) feat: add sit.tfvars` |
| `git show <sha>` | Displays commit metadata + diff patch | `commit 9d4e7f1... Author: ... diff --git ...` |
| `git diff` / `--staged` | Shows unstaged (`WD vs Index`) or staged (`Index vs HEAD`) changes | `diff --git a/... b/...` |
| `git remote -v` | Lists configured fetch/push remote URLs | `origin https://github.com/santoshjammi29/data-engineering-handbook/tree/main/dataops-cicd.git (fetch)` |
| `git branch -a` | Lists local and remote-tracking branches | `* feat/dacpac-fix / main / remotes/origin/main` |
| `git switch -c <br>` | Modern safe branch creation/switch (`git checkout -b` equivalent) | `Switched to a new branch 'feat/dacpac-fix'` |
| `git checkout <ref>` | Switches branch or detaches `HEAD` at a commit/tag | `Note: switching to 'v2.1.0'. You are in 'detached HEAD' state.` |

---

## 2. Enterprise Branching & Merge Strategies

### 2.1 Trunk-Based Development (Recommended for Azure DevOps CI/CD) vs. GitFlow
```mermaid
flowchart TB
    M1["M1: main"] --> M2["M2 (Squash PR #41)"]
    M2 --> M3["M3 (Squash PR #42)"]
    M3 --> M4["M4: Tag v1.4.0"]
    M1 -.->|"feat/sql-idx (&lt;<br/>48h)"| F1["F1"] --> F2["F2"] -.->|"PR Squash Merge"| M2
    M3 -.->|"hotfix/adf-trigger"| H1["H1"] -.->|"PR + Cherry-Pick if<br/>needed"| M4
```
- **Trunk-Based Development**: Short-lived `feat/*` branches (< 48 hours) merge to `main` via PR **Squash Merge** (or Rebase + Fast-Forward). Every commit on `main` triggers CI once and promotes `DEV → TEST → SIT → UAT → PROD`.
- **Main / Develop / Release / Hotfix (GitFlow)**: Used only when maintaining multiple concurrent released customer versions (e.g., `release/2.1` + `release/2.2` simultaneously). In single-SaaS/data platforms, long-lived `develop` branches cause `.sqlproj` and ADF JSON merge hell.

### 2.2 Merge Commit vs. Fast-Forward vs. Squash vs. Rebase
- **Merge Commit (`git merge --no-ff`)**: Preserves full feature branch commits plus a 2-parent merge commit `M`.
- **Fast-Forward (`git merge --ff-only`)**: Moves `main` pointer forward with zero merge commit (possible only when `main` has not diverged).
- **Squash Merge (`git merge --squash` / Azure Repos PR Squash)**: Collapses 12 noisy WIP commits into **1 clean atomic commit** on `main`—makes `git revert <sha>` trivial in `PROD`!
- **Rebase Workflow (`git rebase origin/main`)**: Replays feature commits onto latest `main` for a linear history before opening a PR.
- **Release Tags (`git tag -a v1.4.0 -m "Prod release CHG0042108"`)**: Immutable pointer to the exact commit promoted to `PROD`.

---

## 3. Local-History vs. Shared-Remote-History Rewriting

> [!CAUTION]
> **The Golden Rule of Shared Git History**:  
> - **Local-only unpushed commits**: Rewriting (`git rebase`, `git commit --amend`, `git reset`) is safe and encouraged to keep PRs clean.  
> - **Shared/pushed commits on `main` or shared branches**: **NEVER rewrite shared history** (`reset --hard` + `push --force`). Always append a **new inverse commit** (`git revert`) so teammates' local histories and audit logs stay intact!

---

## 4. Deep Dive: 15 Advanced Git Operations

### 4.1 `git merge`
1. **What it does**: Joins two divergent commit histories together by creating a merge commit (or fast-forwarding).
2. **When appropriate**: Integrating a completed branch while preserving branch topology (`--no-ff`) or updating a shared branch without rewriting commits.
3. **Syntax**: `git merge --no-ff feat/dacpac-fix`
4. **Before-and-After Commit Graph**:
   ```mermaid
   flowchart LR
       B1["Before: M1 --> M2 (main)"] --- B2["M1 --> F1 (feat)"]
       A1["After: M1 --> M2 --> M3 (main)"] --- A2["M1 --> F1 --> M3"]
   ```
5. **Example Output**: `Merge made by the 'ort' strategy. 2 files changed, 18 insertions(+)`
6. **Risks**: Merge conflicts on `.sqlproj` / JSON files; complex multi-parent history makes `git bisect` harder unless using `--first-parent`.
7. **Recovery**: Before committing conflict resolution: `git merge --abort`. After committing locally: `git reset --hard HEAD~1`. After pushing to `main`: `git revert -m 1 <merge_sha>`.

### 4.2 `git rebase`
1. **What it does**: Temporarily lifts your branch commits, fast-forwards the base to target (`origin/main`), and replays each commit one by one with **new SHA hashes**.
2. **When appropriate**: Syncing your personal unpushed/PR feature branch with `origin/main` for clean linear history.
3. **Syntax**: `git fetch origin && git rebase origin/main`
4. **Before-and-After Commit Graph**:
   ```mermaid
   flowchart LR
       B["Before: M1 --> M2 (main) / M1 --> F1 --> F2 (feat)"] --> A["After: M1 --> M2 (main) --> F1' --> F2' (feat)"]
   ```
5. **Example Output**: `Successfully rebased and updated refs/heads/feat/dacpac-fix.`
6. **Risks**: Rewrites commit SHAs (`F1 -> F1'`); if run on a shared branch, collaborators hit divergent history conflicts.
7. **Recovery**: During conflict: `git rebase --abort`. After finished bad rebase: `git reflog` -> `git reset --hard HEAD@{n}`.

### 4.3 `git cherry-pick`
1. **What it does**: Copies the diff of a specific commit from another branch and applies it as a **brand-new commit** onto current `HEAD`.
2. **When appropriate**: Promoting an urgent `PROD` hotfix commit from `main` to a `release/*` branch (or vice versa) without merging unrelated features.
3. **Syntax**: `git cherry-pick -x <commit_sha>` (`-x` records origin SHA in commit message).
4. **Before-and-After Commit Graph**:
   ```mermaid
   flowchart LR
       B["Before: M1 --> M2 (main) --> M3 (hotfix)"] --> A["After: R1 (release) --> M3' (cherry-picked)"]
   ```
5. **Example Output**: `[release/v1.4 7c91e02] fix: stop orphan ADF trigger (cherry picked from commit M3)`
6. **Risks**: Duplicate commits with different SHAs can cause future merge conflicts; missing prerequisite commits can create broken builds.
7. **Recovery**: During conflict: `git cherry-pick --abort`. After commit: `git reset --hard HEAD~1` (local) or `git revert HEAD` (pushed).

### 4.4 `git revert` (`[SAFE]` for shared branches)
1. **What it does**: Creates a **new commit** whose diff is the exact mathematical inverse of `<sha>`, leaving all prior commits in history untouched.
2. **When appropriate**: Rolling back a bad commit or merge that was **already pushed to `main`** or deployed to `TEST`/`PROD`.
3. **Syntax**: `git revert <sha>` (or `git revert -m 1 <merge_sha>` for a merge commit).
4. **Before-and-After Commit Graph**:
   ```mermaid
   flowchart LR
       A["M1 --> M2 (bad) --> M3 --> R1 (revert M2, HEAD -> main)"]
   ```
5. **Example Output**: `[main e4a11b2] Revert "feat: alter ledger column"`
6. **Risks**: Re-reverting later requires reverting the revert commit (`git revert <R1>`), otherwise Git considers the feature already merged. For SQL DACPACs, reverting DDL does **not** restore dropped data!
7. **Recovery**: `git revert <revert_sha>` to re-apply the change safely.

### 4.5 `git reset --soft`
1. **What it does**: Moves the current branch pointer (`HEAD`) backward to `<commit>` while keeping **both Staging Area (Index) and Working Directory** intact.
2. **When appropriate**: Combining ("squashing") your last 2–3 local commits into one clean commit before pushing.
3. **Syntax**: `git reset --soft HEAD~2`
4. **Before-and-After Commit Graph**:
   ```mermaid
   flowchart LR
       B["Before: C1 --> C2 --> C3 (HEAD)"] --> A["After: C1 (HEAD) + C2/C3<br/>changes staged in Index"]
   ```
5. **Example Output**: *(Silent exit 0; `git status` shows changes staged to be committed.)*
6. **Risks**: Rewrites local branch history (never run on commits already pushed to `main` unless fixing a private branch).
7. **Recovery**: `git reset --soft ORIG_HEAD` or `git reset --hard <old_HEAD_sha>` from `git reflog`.

### 4.6 `git reset --mixed` (Default `git reset`)
1. **What it does**: Moves `HEAD` backward to `<commit>` and **resets the Staging Area (Index)**, while preserving edits in the Working Directory.
2. **When appropriate**: Unstaging files or re-splitting a messy local commit into two smaller commits.
3. **Syntax**: `git reset --mixed HEAD~1`
4. **Before-and-After Commit Graph**:
   ```mermaid
   flowchart LR
       B["Before: C1 --> C2 (HEAD)"] --> A["After: C1 (HEAD), C2 edits<br/>unstaged in Working Directory"]
   ```
5. **Example Output**: `Unstaged changes after reset: M pipelines/azure-pipelines-master.yml`
6. **Risks**: Loses the commit boundary and staged state; safe for working files.
7. **Recovery**: `git reset --hard <C2_sha>` found via `git reflog` restores the exact prior commit.

### 4.7 `git reset --hard` (`[DANGEROUS]`)
1. **What it does**: Moves `HEAD` to `<commit>` AND **overwrites both Staging Area and Working Directory**, permanently discarding uncommitted modifications!
2. **When appropriate**: Abandoning broken local experiments completely or resetting a local branch to match `origin/main`.
3. **Syntax**: `git reset --hard origin/main`
4. **Before-and-After Commit Graph**:
   ```mermaid
   flowchart LR
       B["Before: M1 --> L1 (broken) + dirty WD"] --> A["After: M1 (HEAD == Index == WD)"]
   ```
5. **Example Output**: `HEAD is now at 9d4e7f1 feat: add sit.tfvars`
6. **Risks**: **Uncommitted** Working Directory changes are **permanently lost** (never stored in Git objects unless previously `git add`ed or stashed).
7. **Recovery**: Committed changes -> `git reflog` + `git reset --hard HEAD@{1}`. Uncommitted changes -> `git fsck --lost-found` only if they had been `git add`ed; otherwise unrecoverable!

### 4.8 `git stash`
1. **What it does**: Temporarily saves dirty Working Directory + Index changes onto a LIFO stack (`refs/stash`) and cleans your workspace.
2. **When appropriate**: Switching quickly to an urgent hotfix branch while halfway through an unfinished feature.
3. **Syntax**: `git stash push -u -m "wip: sit tfvars"` / `git stash pop`
4. **Before-and-After Commit Graph**:
   ```mermaid
   flowchart LR
       C["C1 (HEAD) + Dirty WD"] -->|"git stash push -u"| S["C1 (Clean WD) + Stash@{0}"]
       S -->|"git stash pop"| C
   ```
5. **Example Output**: `Saved working directory and index state On feat/x: wip: sit tfvars`
6. **Risks**: Long-forgotten stashes rot and conflict when popped weeks later; `git stash drop` discards entries.
7. **Recovery**: If dropped accidentally, inspect dangling commits via `git fsck --unreachable | grep commit` and `git stash apply <sha>`.

### 4.9 `git reflog` (Your Ultimate Local Safety Net)
1. **What it does**: Displays the chronological log of every movement of `HEAD` and branch refs on your local machine (typically retained for 90 days).
2. **When appropriate**: Recovering from a bad `rebase`, accidental `reset --hard`, or deleted branch.
3. **Syntax**: `git reflog show --date=iso`
4. **Before-and-After Commit Graph**:
   ```mermaid
   flowchart LR
       R["HEAD@{2}: commit F2<br/>(lost from branch)"] -.->|"git switch -c recover HEAD@{2}"| Rec["New branch pointing to F2!"]
   ```
5. **Example Output**: `8a4f2c1 HEAD@{0}: reset: moving to HEAD~2` / `3f91b04 HEAD@{1}: commit: feat: add Key Vault RBAC`
6. **Risks**: `reflog` is **local only** (never pushed to Azure Repos) and expires after `gc.reflogExpire` (default 90 days).
7. **Recovery**: `git switch -c recovery-branch <sha_from_reflog>`.

### 4.10 `git bisect`
1. **What it does**: Performs an $O(\log N)$ binary search across commit history to isolate the exact commit that broke a build or test.
2. **When appropriate**: A pipeline test passed last Monday (`v1.2.0`) and fails today (`HEAD`), with 60 commits in between.
3. **Syntax**: `git bisect start HEAD v1.2.0` -> `git bisect run python3 scripts/run_tests.py`
4. **Before-and-After Commit Graph**:
   ```mermaid
   flowchart TB
       G["C1 (good)"] --> C2 --> C3["C3 (mid: tested)"] --> C4["C4 (bad culprit)"] --> B["C5 (bad HEAD)"]
   ```
5. **Example Output**: `c4a9120 is the first bad commit`
6. **Risks**: Leaves repo in detached `HEAD` bisect mode if you forget `git bisect reset`.
7. **Recovery**: Always run `git bisect reset` when done to return to your original branch.

### 4.11 `git tag`
1. **What it does**: Attaches a human-readable version label (`v2.4.1`) to a specific immutable commit SHA.
2. **When appropriate**: Marking `PROD` releases and pinning central Azure DevOps `resources.repositories` template versions.
3. **Syntax**: `git tag -a v2.4.1 -m "Prod release CHG0042108" && git push origin v2.4.1`
4. **Before-and-After Commit Graph**:
   ```mermaid
   flowchart LR
       M1 --> M2["M2 (main) <-- tag: v2.4.1"]
   ```
5. **Example Output**: `To https://... * [new tag] v2.4.1 -> v2.4.1`
6. **Risks**: Moving/re-pushing an existing tag breaks `extends:` template immutability across consuming pipelines.
7. **Recovery**: Delete mistaken local/remote tag before release (`git tag -d v2.4.1 && git push origin :refs/tags/v2.4.1`), or publish a patch tag `v2.4.2`.

### 4.12 `git worktree`
1. **What it does**: Checks out a **second branch into a separate OS directory** linked to the same `.git` repository without re-cloning or stashing.
2. **When appropriate**: Reviewing an urgent PR or running a `PROD` hotfix while keeping your active IDE feature branch untouched.
3. **Syntax**: `git worktree add ../ebdp-hotfix -b hotfix/sql-timeout origin/main`
4. **Before-and-After Commit Graph**:
   ```mermaid
   flowchart LR
       Repo[".git Shared Objects"] --> W1["Dir 1: feat/new-iac"]
       Repo --> W2["Dir 2: hotfix/sql-timeout"]
   ```
5. **Example Output**: `Preparing worktree (new branch 'hotfix/sql-timeout')`
6. **Risks**: Two worktrees cannot check out the same branch simultaneously.
7. **Recovery**: `git worktree remove ../ebdp-hotfix && git worktree prune`.

### 4.13 `git clean` (`[DANGEROUS]`)
1. **What it does**: Deletes untracked files and/or ignored build outputs (`.terraform/`, `bin/`, `obj/`) from the Working Directory.
2. **When appropriate**: Clearing leftover build artifacts on a persistent build agent or local repo (`-n` dry-run first!).
3. **Syntax**: `git clean -fdn` (preview!) -> `git clean -fd` (`-x` also removes `.gitignore`d files).
4. **Before-and-After Commit Graph**:
   ```mermaid
   flowchart LR
       B["Clean tracked files<br/>+ untracked temp.sql"] -->|"git clean -fd"| A["Tracked files only (temp.sql<br/>deleted permanently)"]
   ```
5. **Example Output**: `Would remove temp_debug.sql`
6. **Risks**: **Permanent OS deletion** of untracked files (Git has zero record of them!).
7. **Recovery**: **None** via Git—must always run `git clean -fdn` dry-run first.

### 4.14 `git restore` (`[SAFE]` for targeted discard, caution on WD)
1. **What it does**: Modern replacement for overloaded `git checkout -- <file>`, cleanly separating unstaging (`--staged`) from discarding working edits.
2. **When appropriate**: Unstaging an accidentally `git add`ed file (`git restore --staged .env`) or discarding edits to one file.
3. **Syntax**: `git restore --staged file.yml` (safe) / `git restore file.yml` (discards local edits).
4. **Before-and-After Commit Graph**:
   ```mermaid
   flowchart LR
       S["Staged .env in Index"] -->|"git restore --staged .env"| U["Unstaged .env in WD (file preserved)"]
   ```
5. **Example Output**: *(Silent exit 0; `git status` shows file moved to Untracked/Modified.)*
6. **Risks**: Running `git restore <file>` (without `--staged`) permanently overwrites uncommitted local modifications to that file.
7. **Recovery**: Uncommitted edits discarded by `git restore <file>` cannot be recovered via Git.

### 4.15 `git remote set-url`
1. **What it does**: Updates the remote repository URL (e.g., migrating from HTTPS + PAT to SSH or Azure Repos org rename).
2. **When appropriate**: Switching authentication transport or rotating repository host URL without re-cloning.
3. **Syntax**: `git remote set-url origin https://dev.azure.com/finbank-dataops-org/EnterpriseBankingDataPlatform/_git/ebdp`
4. **Before-and-After Commit Graph**:
   ```mermaid
   flowchart LR
       Old["origin -> old-url"] -->|"git remote set-url origin new-url"| New["origin -> new-url<br/>(commit graph unchanged)"]
   ```
5. **Example Output**: *(Silent exit 0; verify with `git remote -v`.)*
6. **Risks**: Pointing `origin` at the wrong repository can push internal commits to an unintended remote!
7. **Recovery**: `git remote set-url origin <previous_url>` (verify `git remote -v` before every `git push`).

---

## 5. Official Documentation References

- [Git Official Documentation](https://git-scm.com/docs)
- [Microsoft Learn: Azure Repos Git Branch Policies & Merging](https://learn.microsoft.com/azure/devops/repos/git/branch-policies?view=azure-devops)
