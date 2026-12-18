# Interview practice · Defend the design

[Guide](README.md) · [Offline exercise](05-lab.md)

Start with the question. Explain what you would check, which decision follows and what evidence confirms recovery. Use personal production examples only for work you actually performed.

## Whiteboard in five minutes

| Minute | Draw | Explain |
|---|---|---|
| 1 | Gateway, API and identity | Who can request or download a statement? |
| 2 | Queue, worker, SQL and Blob | What if a job runs twice? |
| 3 | Git, pipeline, Nexus and cluster | How do you prove the tested build reached production? |
| 4 | Monitoring and recovery | Which signal detects delay before complaints arrive? |
| 5 | Vendor advisory and release decision | What remains safe when no fix exists? |

## Scenario cards

<details>
<summary>1 · The API returns 202 but customers see no statements. Roll back?</summary>

Check queue age, worker completion, dead letters and storage writes. Compare the onset with deployment time. Pause rollout while investigating. Verify recovery with a completed download, not just an HTTP response.

</details>

<details>
<summary>2 · Terraform wants to replace the shared subnet. Approve?</summary>

Hold the change. Check state ownership, provider changes, address changes and dependent private endpoints. Compare with authorized network changes. Require a reviewed migration or corrected plan.

</details>

<details>
<summary>3 · The build can download from Nexus but cannot upload. Why?</summary>

The read endpoint may be a group. Check the hosted target, publication role, format and whether that release already exists. Publish a new approved version instead of overwriting a release.

</details>

<details>
<summary>4 · The pipeline has Contributor access. Why does the worker receive 403?</summary>

Identify the worker's own identity. Verify data-plane permissions, token audience and service network restrictions. Avoid broadening the deployment identity to fix runtime access.

</details>

<details>
<summary>5 · A zero-day has no correction. What can you do today?</summary>

Match component inventories to live assets. Escalate suspected compromise. Review vendor mitigations and consider suspending generation while preserving independently safe downloads. Record risk ownership, backlog limits and the next review.

</details>

<details>
<summary>6 · The emergency release fails. Can you return to the previous image?</summary>

Check exposure in that version and compatibility with current data. If rollback would restore the flaw, consider a forward fix or restricted service. The incident owner should record the trade-off.

</details>

<details>
<summary>7 · The database changed. Why can the previous API still run?</summary>

An additive migration keeps the old schema usable. Show compatibility tests and reconciliation results before removing old columns. A destructive migration may require a different recovery path.

</details>

<details>
<summary>8 · Two workers have the new tag. Can you close the vulnerability?</summary>

Check approved digests and SBOMs, all live and scheduled workloads, fresh scan results and end-to-end service health. A tag is insufficient evidence.

</details>

<details>
<summary>9 · The bank retires the app. Can you delete the storage account?</summary>

Confirm retention duties, legal holds, replacement access and migration completeness with the data owner. Preserve required records and evidence before approved cleanup.

</details>

## Connect database delivery to platform engineering

Use a DACPAC release you know well. Explain how you identified the build, reviewed schema changes, separated environment settings and confirmed deployment. Then map those same decisions to a container digest, Terraform plan and worker health test. Label any lab-only experience clearly.

[Return to the learning path](README.md) · [More interview material](../interview/README.md)
