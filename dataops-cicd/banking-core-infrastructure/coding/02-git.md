# 2 · Think in snapshots

[Path](README.md) · [Terminal](01-terminal.md) · Next [Incident playbook](03-incidents.md)

Git stores snapshots. A commit records a tree, parent commit IDs and metadata. A branch is a movable reference to a commit. HEAD usually refers to your current branch. The index is the proposed next snapshot.

```mermaid
flowchart TD
    W[Working files] -->|git add| I[Index]
    I -->|git commit| L[Local branch]
    L -->|git push| R[Remote branch]
    R -->|git fetch| T[Remote tracking ref]
    T -->|merge or rebase| L
    I -->|restore unstaged file| W
```

## First repository, one deliberate mistake

Run this in an interactive Bash session. It creates a new temporary repository and sets identity only inside it. No GitHub credentials are needed.

```bash
demo=$(mktemp -d)
cd "$demo" && git init -b main
git config --local user.name "Lab Engineer"
git config --local user.email "lab@example.invalid"
printf 'workers=2\n' > worker.conf
git add worker.conf
git commit -m "Set baseline worker count"
git switch -c feature/capacity
printf 'workers=3\n' > worker.conf
git add worker.conf
printf 'batch=10\n' >> worker.conf
git status --short
git diff
git diff --cached
git diff HEAD
```

Expect **MM worker.conf**. The first column describes the index relative to HEAD. The second describes the file relative to the index. A commit now includes workers=3 but excludes batch=10. Decide whether both changes belong together.

```bash
git add -p worker.conf
# Answer y to include the batch change.
git diff --cached --check
git commit -m "Raise worker count and set batch size"
git show --stat HEAD
git log --oneline --decorate --graph --all
git switch main
git merge --ff-only feature/capacity
git tag -a v1.0 -m "Practice release"
git show v1.0:worker.conf
```

Fast-forward moves main to an existing descendant. It fails safely if the histories have diverged. This local exercise simulates integration. In a protected repository, open a reviewed pull request instead.

## Read history precisely

| Command | Question it answers |
|---|---|
| `git rev-parse --show-toplevel` | Am I in the intended repository? |
| `git branch -vv` | Which upstream does this branch track? |
| `git show HEAD^:worker.conf` | What was in the first parent? |
| `git log -p -- worker.conf` | Which commits changed the file and how? |
| `git log -S'workers=0' -- worker.conf` | Which commit changed the number of occurrences of this text? |
| `git log -G'workers=[0-9]+' -- worker.conf` | Which patches add or remove matching lines? |
| `git blame -L 1,2 -- worker.conf` | Where did these lines last change? Read the commit for context. |
| `git check-ignore -v -- build/output.zip` | Which ignore rule matched this generated file? |
| `git ls-files -- worker.conf` | Is the path tracked in the index? |
| `git reflog --date=local` | Where did local HEAD point before an operation? |

## Work with a team

Use these commands in a clone with an origin remote, such as the dev directory printed by [the two-engineer drill](lab/git-drill.sh). The first exercise has no remote.

```bash
git remote -v
git fetch origin
git branch -avv
git rev-list --left-right --count HEAD...origin/main
git log --oneline origin/main..HEAD
git diff --stat origin/main...HEAD
git merge-base HEAD origin/main
```

Fetch refreshes remote-tracking references without incorporating those changes into your branch. Pull fetches and integrates according to selected options. For a clean local main, `git pull --ff-only` refuses divergent history. On a new topic branch, `git push -u origin feature/capacity` publishes that named branch and records its upstream. Confirm the remote first.

**Two dots versus three dots.** For log, A..B lists commits reachable from B but absent from A. A...B lists commits unique to either side. For diff, A..B compares endpoint trees, while A...B compares the merge base to B. Use the latter to review a branch's contribution since divergence.

## Choose an integration strategy

| Strategy | Result | Appropriate use |
|---|---|---|
| Merge with --no-ff | Two-parent commit preserves the branch boundary | Trace a coordinated release |
| Squash merge | One new commit on the target | Combine a noisy short-lived feature |
| Rebase | Replay commits with new IDs on a newer base | Update private work before review |
| Cherry-pick -x | Copy a chosen change with a source reference | Backport a reviewed fix to a supported line |

Trunk-based development favors small changes merged frequently into protected main. Keep incomplete features behind controlled flags. A long-lived release branch adds a second maintenance obligation. Test fixes on every supported line.

[Git revision notation](https://git-scm.com/docs/gitrevisions) · [Existing Git module](../../modules/12_enterprise_git_workflows_and_recovery/README.md)
