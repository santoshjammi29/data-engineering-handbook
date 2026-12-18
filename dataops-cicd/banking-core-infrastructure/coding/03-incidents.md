# 3 · Git incident playbook

[Path](README.md) · [Git basics](02-git.md) · Next [Bash](04-bash.md)

## Lab · Two engineers, one conflict

Run `bash git-drill.sh` from [lab](lab/). It creates a local bare origin plus two working copies. No network is used. Follow [the script](lab/git-drill.sh) alongside its output.

```mermaid
gitGraph
    commit id: "baseline"
    branch feature
    commit id: "four workers"
    checkout main
    commit id: "limit three"
    checkout feature
    merge main id: "keep three and batch"
    checkout main
    merge feature id: "release"
    commit id: "zero workers"
    commit id: "notes"
    commit id: "revert regression"
```

1. The feature branch raises capacity to four while a peer sets a tested limit of three. The ahead/behind output is **1 1**.
2. The merge stops at the same line. In this ordinary merge, index stages 1, 2 and 3 represent base, current side and incoming side. Inspect them during a conflict using `git show :1:worker.conf`, then :2: and :3:. During a rebase the current side is the base being replayed onto.
3. Resolve the business decision first. Keep the tested limit of three and add batching. Stage the result, inspect the staged diff and run tests before completing the merge.
4. A later commit sets zero workers. An unrelated documentation commit follows. Reverting HEAD would remove the notes and leave the service broken.
5. The script bisects between the good tag and bad tip. Its test accepts a positive worker count. It reverts the identified commit and checks both capacity and the notes.

## Repeat the investigation manually

Enter the printed temporary directory's **dev** subfolder with a clean working tree after the drill. The current tip is already repaired, so its parent is the known bad snapshot.

```bash
git status --short
git log --oneline v1.1..HEAD
git bisect start HEAD~1 v1.1
git bisect run grep -Eq '^workers=[1-9][0-9]*$' worker.conf
git bisect log
git bisect reset
git diff v1.1 HEAD -- worker.conf
```

The final diff should be empty. A bisect test returns 0 for good, 1–127 except 125 for bad, and 125 when a revision cannot be tested. Validate the test command at both endpoints first. A missing executable can misclassify revisions.

## Which command fits the incident?

Commands below are independent examples. Replace identifiers with reviewed values. Inspect status and preserve uncommitted work first.

| Situation | Action | Proof or caution |
|---|---|---|
| Staged an unrelated file | `git restore --staged -- worker.conf` | File edits remain in git diff |
| Need only part of a file | `git add -p -- worker.conf` | Read git diff --cached |
| Last private commit has a typo | `git commit --amend` | Commit ID changes. Check the index first |
| Split a private tip commit | `git reset --soft HEAD~1` then unstage and add hunks | Soft reset moves the branch and retains staged content |
| Need an urgent clean workspace | `git worktree add -b fix/pdf ../pdf-fix origin/main` | Original edits stay in place. Confirm using git worktree list |
| Pause tracked and untracked work | `git stash push -u -m "batch WIP"` | Ignored paths excluded. Never stash credentials |
| Restore saved work carefully | `git stash apply 'stash@{0}'` | Inspect and test before dropping the saved entry |
| Push rejected as non-fast-forward | Fetch and inspect `git log --left-right --oneline HEAD...@{upstream}` | Integrate the peer's work. Avoid overwriting it |
| Merge decision unclear | `git merge --abort` | Prefer starting with a clean tree |
| Private rebase conflict | Resolve, stage, then `git rebase --continue` | Use git rebase --abort to return. Skip drops the patch |
| Lost local commit | Find SHA via reflog, then `git branch rescue SHA` | Verify with git show. Local reflogs expire |
| Detached HEAD contains useful work | `git switch -c rescue-worker` | Confirm tip before leaving |
| Shared change broke main | On a fix branch run `git revert SHA` | Test inverse change and open a PR |
| Merge broke main | Inspect `git show --no-patch --pretty=%P SHA` | Only if first parent is the intended baseline, use git revert -m 1 SHA. Re-merging may require reverting the revert |
| Fix needed on release line | `git cherry-pick -x SHA` on a backport branch | Resolve dependencies, run compatibility tests and submit PR |
| Cherry-pick conflicts | Stage resolved files then `git cherry-pick --continue` | Abort if prerequisite changes are missing |
| Shallow CI checkout lacks tags | Inspect `git rev-parse --is-shallow-repository` | Fetch needed refs and history or configure full checkout |
| Suspected stale build | Compare git rev-parse HEAD to the build record | Also compare the running digest to Nexus metadata |
| Unexpected generated files | `git clean -nd` | Preview only. Review ignored and untracked files separately |
| Credential committed | Revoke or rotate immediately and escalate | Reverting does not erase copies from history or logs |

**Production boundary:** A Git revert creates a new source snapshot. It does not change deployed containers, undo database writes or prove service recovery. Promote a reviewed build and verify the customer transaction.

[More recovery examples](../../modules/12_enterprise_git_workflows_and_recovery/git-recovery-scenarios.md) · [Git bisect manual](https://git-scm.com/docs/git-bisect)
