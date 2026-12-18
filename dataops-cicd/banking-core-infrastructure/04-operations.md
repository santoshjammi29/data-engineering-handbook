# 04 · Operate, recover and retire

[Guide](README.md) · Previous [Delivery](03-release.md) · Next [Zero-day response](05-zero-day.md)

## The API is healthy. Where are the statements?

A release finishes at 09:00. By 09:10 the API still returns 202 quickly, but the oldest waiting job is 12 minutes old. **202 means accepted. It does not mean delivered.** Some delay may predate the release. Compare the queue trend and dependency health before assigning cause.

```mermaid
flowchart TD
    A[Delivery delay] --> B{Jobs entering queue?}
    B -->|No| C[Check API submission]
    B -->|Yes| D{Worker completing jobs?}
    D -->|No| E[Check consumers and retries]
    D -->|Yes| F{PDF readable?}
    F -->|No| G[Check storage and ownership]
    F -->|Yes| H[Compare demand and capacity]
```

Pause an ongoing rollout if service degrades. Record impact, timestamp and correlation ID. Compare old and new replicas. If recovery requires replaying failed jobs, reconcile document IDs first to avoid duplicates.

## Measure the whole transaction

| Signal | Decision |
|---|---|
| Oldest pending job and completion rate | Compare arrival and completion rates before adding workers |
| Dead-letter queue growth | Inspect the failure category before replay |
| SQL latency and throttling | Limit concurrency if additional workers overload SQL |
| Successful downloads by job ID | Confirm customer recovery using a synthetic account |
| Certificate lifetime and rotation result | Renew, validate bindings and test dependent clients |

Example KQL for a workspace collecting Application Insights request telemetry. Adapt the operation name. This measures submission only.

```kusto
AppRequests
| where TimeGenerated > ago(1h)
| where Name == "POST /statements"
| summarize Requests=count(), Failed=countif(Success == false),
    P95ms=percentile(DurationMs, 95) by bin(TimeGenerated, 5m)
| order by TimeGenerated asc
```

## Recovery rehearsal

The **recovery time objective** (RTO) limits the target time to restore service. The **recovery point objective** (RPO) limits target data loss measured in time.

Suppose disruption starts at 10:00, the latest consistent recovery point is 09:52 and validated service returns at 10:48. Recovery took **48 minutes** with an **8-minute data exposure window**. Both fit illustrative targets of 60 and 15 minutes. Check actual missing jobs against the source ledger before declaring success.

1. Restore into an isolated environment and verify identities, DNS and keys.
2. Compare queue, SQL job records and document hashes. Identify gaps and duplicates.
3. Test authorized download and denial for a different synthetic customer.
4. Record measured times, unresolved discrepancies and owners. Repeat after corrective work.

## Maintenance and governance

- **Routine patching:** Inventory versions, review vendor support, confirm recovery, patch a small batch, validate workload health and verify the running version after any restart. Track exceptions to expiry.
- **Certificates:** Assign an owner, alert before expiry, rotate through the approved vault, verify the certificate actually served and retire the old binding.
- **Change evidence:** Link the ITSM record, independent approval, source commit, artifact digest, deployment logs and business test. Restrict sensitive logs and avoid storing statements in tickets.
- **EU banking context:** Escalate suspected major ICT incidents to the bank's incident and compliance functions for classification under DORA. A scanner score alone cannot determine reporting duties.

## Retire without losing records

Identify downstream readers and replacement owners. Stop new submissions, drain pending jobs and reconcile migrated documents. Confirm retention and legal holds with data owners. Verify the replacement before revoking access and retiring routes, pipelines and infrastructure. Preserve required evidence, update the CMDB and check residual costs.

[Operations runbooks](../reference/runbooks/README.md) · [Azure safe deployments](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) · [EU incident classification criteria](https://eur-lex.europa.eu/eli/reg_del/2024/1772/oj/eng)
