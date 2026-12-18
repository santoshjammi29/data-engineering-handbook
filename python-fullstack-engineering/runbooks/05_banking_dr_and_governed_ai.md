# Banking Security, Multi-Region DR, FinOps & Governed AI Runbooks (`RB-41` – `RB-50`)

> Executive-grade incident runbooks for unauthorized access, DORA multi-region DR failover, AI prompt injection, PII exposure, Maker-Checker break-glass, BCBS 239 cutoffs, CDC WAL exhaustion, Delta restore, FinOps spikes, and LLM fallback.

---

## RB-41: Unauthorized Data Access and Containment

- **Severity:** SEV-1 | **Domain:** Security / Incident Response
- **Symptoms:** SIEM or Unity Catalog audit logs detect bulk download of customer PII, impossible-travel login, or unauthorized cross-region query.
- **Detection Signals:** Anomaly alert on `audit_events` / `system.access.audit`; unexpected `SELECT` volume on restricted PII tables.
- **Impact:** Potential GDPR/PCI-DSS reportable data breach and regulatory enforcement.
- **Likely Causes:** Compromised user/service credentials, overly permissive RBAC role, or bypassed RLS policy.
- **Safe Diagnostic Commands:**
  ```bash
  # Read-only forensic query of recent access events for suspected principal
# SELECT event_time, actor_id, action, resource_id FROM audit_events WHERE actor_id = '<id>' ORDER BY event_time DESC LIMIT 50
  ```
- **Mitigation:** **Immediate containment:** Revoke active Entra ID sessions/tokens, disable compromised Service Principal, and isolate affected workload network segment.
- **Recovery:** Preserve immutable forensic audit logs, patch RBAC/RLS gap, rotate potentially exposed credentials, and execute regulatory breach notification workflow if confirmed.
- **Validation:** Confirm compromised identity receives `401`/`403` across all planes and RLS/masking tests pass.
- **Escalation Criteria:** Immediate P1 escalation to CISO, SOC, Legal, and Data Protection Officer (DPO). **Privileged/Destructive:** Never alter or delete audit logs during containment.
- **Prevention:** Enforce MFA/Conditional Access, keyless OIDC, Unity Catalog RLS/column masking, and automated bulk-export anomaly detection.

---

## RB-42: Multi-Region Disaster Recovery Failover

- **Severity:** SEV-1 | **Domain:** BCDR / DORA
- **Symptoms:** Primary cloud region (e.g., UK South) suffers prolonged compute, storage, or networking outage exceeding RTO trigger.
- **Detection Signals:** Azure Service Health regional outage; global health probes fail across multiple Availability Zones for >5 minutes.
- **Impact:** Total unavailability of primary region services until traffic shifts to DR region (UK West).
- **Likely Causes:** Regional cloud provider outage, fiber cut, or catastrophic control-plane failure.
- **Safe Diagnostic Commands:**
  ```bash
  az network front-door show -g <rg> -n <fd-name>
az postgres flexible-server replica list -g <rg> -n <primary-db>
  ```
- **Mitigation:** Declare SEV-1 DR event; verify DR replica replication lag (RPO) and fence primary region writes to prevent split-brain.
- **Recovery:** Promote DR PostgreSQL geo-replica to primary, point Databricks/ADLS workloads to DR Delta Deep Clone/GRS target, scale warm standby pods, and shift Front Door traffic 100% to DR region.
- **Validation:** Verify synthetic payment/readiness probes pass in DR region, trial-balance invariant holds, and measure actual RPO/RTO for DORA report.
- **Escalation Criteria:** Requires Incident Commander + CTO / Head of Resilience sign-off. **Privileged/Destructive:** Promoting a geo-replica is irreversible without a planned failback resync.
- **Prevention:** Run quarterly automated DR GameDay failover drills and keep DR IaC state synchronized via Terraform.

---

## RB-43: AI Prompt Injection and Tool-Abuse Containment

- **Severity:** SEV-1 | **Domain:** Governed AI Security
- **Symptoms:** AI copilot emits unexpected off-policy instructions, attempts to invoke disallowed tools, or reflects adversarial text embedded in a transaction memo.
- **Detection Signals:** Prompt-injection classifier alert; Pydantic output schema validation failure; unexpected tool-call refusal spike in AI audit log.
- **Impact:** Attempted policy bypass, misleading analyst guidance, or data-exfiltration probe.
- **Likely Causes:** Untrusted user or transaction-memo text concatenated directly into system prompt without strict delimiter/role separation.
- **Safe Diagnostic Commands:**
  ```bash
  # Inspect recent AI guardrail rejections (read-only)
uv run python -m banking_platform.cli ai audit-tail --flagged-only --limit 20
  ```
- **Mitigation:** Disable AI copilot feature flag (`AI_COPILOT_ENABLED=false`) immediately if guardrails are bypassed; fallback to deterministic rule-based triage.
- **Recovery:** Harden system/data prompt boundary, verify zero write tools are bound to LLM, add adversarial payload to golden red-team CI suite, and re-enable behind canary.
- **Validation:** Run full prompt-injection regression test suite asserting `100%` refusal/containment rate.
- **Escalation Criteria:** Escalate to AI Security / Model Risk Management (MRM) and CISO.
- **Prevention:** Keep LLM strictly read-only with deterministic HITL approval (`ADR-005`) and continuous automated red-teaming.

---

## RB-44: Sensitive Data and PII Exposure Response

- **Severity:** SEV-1 | **Domain:** Privacy / PCI-DSS
- **Symptoms:** Unmasked PAN, IBAN, SSN, email, or customer name spotted in application logs, metrics, error responses, or LLM prompt telemetry.
- **Detection Signals:** Log DLP scanner alert; customer/auditor report; PII regex match in observability sink.
- **Impact:** PCI-DSS / GDPR compliance violation requiring urgent purge and potential regulator disclosure.
- **Likely Causes:** Developer logged raw request payload (`logger.info(payload)`); exception traceback included sensitive local variables; redaction middleware bypassed.
- **Safe Diagnostic Commands:**
  ```bash
  # Verify PII redaction filter unit tests locally
uv run pytest -q tests/ -k 'pii or redact'
  ```
- **Mitigation:** Deploy hotfix stripping offending log statement or enabling strict redaction filter; temporarily restrict read access to affected log index.
- **Recovery:** Execute audited log-sink purge/redaction for the exact affected time window with Observability + Legal approval.
- **Validation:** Re-scan log index and telemetry sinks over the affected window confirming `0` remaining unmasked PII patterns.
- **Escalation Criteria:** Immediate P1 escalation to DPO, CISO, and Legal Counsel. **Privileged/Destructive:** Purging log indexes requires written DPO/Legal authorization.
- **Prevention:** Mandate centralized `structlog` PII scrubbing processor, ban raw payload logging, and run automated PII-leak assertions in CI.

---

## RB-45: Maker-Checker Approval Bottleneck and Break-Glass Escalation

- **Severity:** SEV-2 | **Domain:** Banking Governance
- **Symptoms:** Urgent P1 ledger adjustment or payment release is stuck in `PENDING_APPROVAL` because no designated Checker is available before cutoff.
- **Detection Signals:** Approval queue SLA timer `> 75%` elapsed; ops escalation ticket.
- **Impact:** Missed customer settlement or regulatory filing window.
- **Likely Causes:** Single-person checker dependency, holiday coverage gap, or Maker attempting self-approval (correctly blocked by `approver_id != creator_id`).
- **Safe Diagnostic Commands:**
  ```bash
  uv run python -m banking_platform.cli governance pending-approvals
  ```
- **Mitigation:** Page secondary rotating Checker pool; NEVER disable the `approver_id != creator_id` control.
- **Recovery:** If entire primary checker pool is unreachable, activate **Audited Break-Glass Checker Group** via Entra ID PIM (time-boxed 1-hour elevation with mandatory justification).
- **Validation:** Confirm approval completed by a distinct human identity (`approver_id != creator_id`) and logged in immutable audit trail.
- **Escalation Criteria:** Escalate to Operations Director and Compliance Officer for break-glass activation.
- **Prevention:** Maintain minimum 3-member rotating checker pools per shift with automated SLA reminder alerts.

---

## RB-46: BCBS 239 Regulatory Reporting Cutoff Threat

- **Severity:** SEV-1 | **Domain:** Regulatory Compliance
- **Symptoms:** End-of-day risk/liquidity/GL regulatory pipeline is projected to miss the statutory submission window (e.g., 08:00 UTC).
- **Detection Signals:** Critical-path DAG ETA exceeds cutoff minus 60 minutes; unresolved DQ or recon gate failure (`RB-17`).
- **Impact:** Regulatory breach, supervisory scrutiny, and mandatory late-filing notification.
- **Likely Causes:** Upstream core-banking delay, Spark skew (`RB-25`), or unresolved reconciliation break.
- **Safe Diagnostic Commands:**
  ```bash
  # Check critical-path DAG task status and ETA
uv run python -m banking_platform.cli dq sla-status
  ```
- **Mitigation:** Prioritize regulatory compute pool (pause non-critical ad-hoc workloads), assign dedicated Incident Commander, and notify Regulatory Reporting Lead early.
- **Recovery:** Resolve blocking DQ/recon break or scale compute to finish critical path; transmit verified report with full lineage snapshot.
- **Validation:** Confirm regulatory control totals match General Ledger to `0.00` and archive immutable submission evidence.
- **Escalation Criteria:** Mandatory early escalation to Chief Risk Officer / Regulatory Reporting Lead if cutoff breach is within 45 minutes.
- **Prevention:** Maintain dedicated high-priority compute queues for Tier-0 regulatory DAGs and alert at T-2 hours.

---

## RB-47: Debezium CDC Replication Slot WAL Disk Exhaustion

- **Severity:** SEV-1 | **Domain:** CDC / Databases
- **Symptoms:** Primary PostgreSQL disk utilization climbing rapidly toward 100%; `pg_replication_slots` shows inactive slot with multi-GB retained WAL.
- **Detection Signals:** `pg_wal` disk usage `> 70%`; Debezium connector status `FAILED` or `PAUSED`.
- **Impact:** If primary disk hits 100%, PostgreSQL halts all OLTP payment writes completely.
- **Likely Causes:** Debezium/Kafka Connect crashed or paused while logical replication slot continued pinning WAL segments.
- **Safe Diagnostic Commands:**
  ```bash
  psql -c "SELECT slot_name, active, pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)) AS wal_lag FROM pg_replication_slots;"
  ```
- **Mitigation:** Restart healthy Debezium connector immediately so it consumes WAL. If connector cannot recover before disk hits 85%, drop the stalled slot to protect OLTP primary.
- **Recovery:** After dropping a stalled slot, re-initialize Debezium with an incremental snapshot into Bronze/Silver so zero historical rows are missed.
- **Validation:** Confirm `pg_wal` disk usage returns `< 20%` and CDC lag drops `< 30s`.
- **Escalation Criteria:** Immediate P1 to DBA Lead. **Privileged/Destructive:** Dropping a replication slot requires a full CDC snapshot resync plan.
- **Prevention:** Configure PostgreSQL `max_slot_wal_keep_size`, page at 60% WAL threshold, and monitor connector heartbeats.

---

## RB-48: Delta Lake Table Corruption and Time-Travel Restore

- **Severity:** SEV-1 | **Domain:** Lakehouse / Delta
- **Symptoms:** Bad ETL deploy overwrote or corrupted a Gold/Silver Delta table with duplicate, null, or miscalculated rows.
- **Detection Signals:** Post-write DQ audit failure; sudden row-count anomaly; downstream reconciliation break.
- **Impact:** Corrupted analytical/regulatory data until rolled back to last good Delta commit version.
- **Likely Causes:** Buggy `MERGE` predicate, accidental `overwrite` without `replaceWhere`, or unvalidated schema change.
- **Safe Diagnostic Commands:**
  ```bash
  # Inspect Delta commit history (read-only)
# DESCRIBE HISTORY prod_catalog.gold.ledger_daily LIMIT 10
  ```
- **Mitigation:** Pause downstream jobs reading the corrupted table immediately.
- **Recovery:** Execute `RESTORE TABLE prod_catalog.gold.ledger_daily TO VERSION AS OF <last_good_version>` (verify `VACUUM` has not purged files), then fix ETL bug and re-run.
- **Validation:** Confirm row counts, checksums, and GL totals match pre-incident baseline.
- **Escalation Criteria:** Escalate to Data Platform Lead before executing `RESTORE TABLE` on production Gold tables. **Privileged/Destructive:** Never run `VACUUM RETAIN 0 HOURS` in production.
- **Prevention:** Use Write-Audit-Publish (WAP) staging branches and keep Delta `deletedFileRetentionDuration >= 7 days`.

---

## RB-49: Cloud FinOps Runaway Compute and DBU Spend Spike

- **Severity:** SEV-3 | **Domain:** FinOps / Platform
- **Symptoms:** Daily Databricks DBU or Azure compute spend jumps `> 50%` above rolling 7-day baseline.
- **Detection Signals:** FinOps anomaly alert from `system.billing.usage` or Azure Cost Management budget trigger.
- **Impact:** Unplanned cloud budget overrun (potentially thousands of dollars/day if unchecked).
- **Likely Causes:** Infinite retry loop on a large job cluster; un-terminated all-purpose interactive cluster; accidental Cartesian join on Serverless SQL Warehouse.
- **Safe Diagnostic Commands:**
  ```bash
  # Query top spending jobs/clusters in last 24h via system.billing.usage
databricks clusters list --output json | grep -E 'cluster_id|state'
  ```
- **Mitigation:** Terminate runaway ad-hoc cluster or cancel stuck infinite-retry job; notify owning domain lead.
- **Recovery:** Enforce cluster policy auto-termination (`15 min`), job `max_retries` + `timeout_seconds`, and Serverless query timeout limits.
- **Validation:** Confirm hourly DBU burn rate returns to expected domain baseline.
- **Escalation Criteria:** Escalate to Platform FinOps Lead if daily variance exceeds \$2,500.
- **Prevention:** Enforce mandatory `domain`/`cost_center` tags, cluster policies, and automated daily spend anomaly alerts.

---

## RB-50: LLM Hallucination, Citation Failure and Model Fallback

- **Severity:** SEV-2 | **Domain:** Governed AI Operations
- **Symptoms:** AI copilot produces ungrounded claims, broken document citations, or invalid JSON schemas after a model endpoint update.
- **Detection Signals:** Citation verifier rejection rate `> 5%`; Pydantic output parse errors; rising analyst thumbs-down/override rate.
- **Impact:** Unreliable analyst triage recommendations; risk of model-governance (SR 11-7) non-compliance.
- **Likely Causes:** Upstream model provider silently updated weights; stale vector index missing updated runbooks; temperature set too high.
- **Safe Diagnostic Commands:**
  ```bash
  uv run pytest -q tests/ -k 'ai_eval or citation'
  ```
- **Mitigation:** Switch AI gateway routing to pinned fallback model version or deterministic rule-based template mode.
- **Recovery:** Re-index vector/BM25 retrieval corpus, pin exact immutable model snapshot ID (`temperature=0.0`), and verify against golden eval dataset.
- **Validation:** Golden evaluation suite achieves `>= 98%` citation accuracy and `0%` PII leakage before re-enabling traffic.
- **Escalation Criteria:** Escalate to Model Risk Management (MRM) if ungrounded outputs influenced any business decision.
- **Prevention:** Pin immutable model versions, run deterministic golden evals in CI, and keep HITL mandatory (`ADR-005`).

---
