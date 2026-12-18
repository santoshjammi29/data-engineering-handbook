# 7 · Interview and troubleshooting workshop

[Path](README.md) · [Existing interview bank](../../interview/README.md)

For each prompt, state the customer impact, choose the least disruptive observation, explain the next decision and name the evidence that would close the issue.

## Round 1 · Predict the output

| Prompt | Expected reasoning |
|---|---|
| You edit after staging. What does git commit include? | The index. Compare git diff with git diff --cached. |
| HEAD is two commits ahead and three behind main. Can you fast-forward to main? | No. Inspect both sides and integrate intentionally. |
| A colleague changed main. Why is your local main unchanged after fetch? | Fetch updated the remote-tracking reference. |
| A config file was added to .gitignore but still appears in diffs. Why? | Already tracked files stay tracked. Review index changes and consider secrets separately. |
| The shell prints three errors but support sees two jobs. Why? | Retries. Group by job ID, then determine the last known outcome. |
| A script works under Bash but fails in sh. Where do you look? | Interpreter selection, arrays, double brackets and pipefail support. |
| Why did an empty inventory turn green? | A loop over observations never checked the expected fleet. |
| Can a successful pipeline prove a customer received a document? | It proves only what its steps tested. Follow a synthetic job through retrieval. |

## Round 2 · A failed Friday release

**17:05.** The worker queue is growing. Main contains a capacity change followed by release notes. Someone suggests undoing the latest commit.

<details>
<summary>What do you inspect before changing anything?</summary>

Pause expansion. Compare the live digest, deployment time, queue trend and source SHA. Inspect git log and git show for the relevant configuration. The latest commit may only update documentation. Verify a deterministic good and bad test before bisecting.

</details>

**17:15.** You identify the capacity change. A colleague also has an urgent library correction in progress.

<details>
<summary>How can both changes proceed safely?</summary>

Create a clean worktree from the current approved base. Prepare a targeted revert on a review branch. Coordinate the two owners, test the combined candidate and check that the revert preserves the corrected dependency. Keep the emergency approval and evidence tied to the final digest.

</details>

**17:40.** The corrected image is in Nexus. The first worker is healthy. The second reports the old digest.

<details>
<summary>Would you close the ticket?</summary>

No. Compare intended and observed replicas, deployment progress, image pull events and readiness. Confirm the second worker receives the intended digest. Verify scheduled jobs and rollback templates. Test document completion and reconcile delayed jobs before closure.

</details>

## Round 3 · Extend the lab

1. Add an ERROR for job-03 and then an OK for the same ID. Expect four errors and three affected jobs. Explain why this differs from unresolved jobs.
2. Add a duplicate worker name with a conflicting release. Expect invalid input, status 2. Explain why overwriting the first row is unsafe.
3. Move the regression into a different commit in a scratch copy of the Git drill. Confirm bisect still identifies the first bad revision.
4. Draw the boundary between Git revert, image rollback and database recovery. Give one case where each would be insufficient.

**Completion standard:** Demonstrate the conflict and recovery without touching a remote server, explain each exit code and produce a release decision supported by runtime evidence.
