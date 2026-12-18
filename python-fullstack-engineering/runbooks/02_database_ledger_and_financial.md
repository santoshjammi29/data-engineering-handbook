# Database, Caching, Ledger & Financial Integrity Runbooks (`RB-11` – `RB-20`)

> High-severity runbooks for PostgreSQL pools, deadlocks, Alembic migrations, Redis outages, duplicate postings, financial math drift, and GL reconciliation breaks.

---

## RB-11: Database Connection Pool Exhaustion

- **Severity:** SEV-1 | **Domain:** Database / SQLAlchemy
- **Symptoms:** `sqlalchemy.exc.TimeoutError: QueuePool limit of size X overflow Y reached`; API returns HTTP 500/503 across all DB-backed routes.
- **Detection Signals:** SQLAlchemy checked-out connections at 100%; PostgreSQL `pg_stat_activity` shows high `idle in transaction` count.
- **Impact:** Complete inability to post payments, read balances, or write audit events.
- **Likely Causes:** Application holding DB transactions open across slow external HTTP calls; leaked unclosed sessions; total `(pods * pool_size)` exceeding Postgres `max_connections`.
- **Safe Diagnostic Commands:**
  ```bash
  psql -c "SELECT state, count(*), max(now() - state_change) FROM pg_stat_activity GROUP BY state;"
psql -c "SELECT pid, usename, state, query_start, left(query, 80) FROM pg_stat_activity WHERE state = 'idle in transaction' ORDER BY query_start LIMIT 10;"
  ```
- **Mitigation:** Terminate stale `idle in transaction` backends exceeding 60s (with DBA approval); enable PgBouncer transaction pooling.
- **Recovery:** Remove external HTTP calls from inside DB transaction blocks, enforce `idle_in_transaction_session_timeout = '30s'`, and size pools via PgBouncer.
- **Validation:** Verify pool checkout wait time `< 5ms` and zero `idle in transaction` sessions older than 10s.
- **Escalation Criteria:** Escalate to DBA immediately before running `pg_terminate_backend`. **Privileged/Destructive:** Terminating active ledger transactions can abort in-flight commits.
- **Prevention:** Always use context-managed sessions (`with Session() as s:`), configure `pool_pre_ping=True`, and alert at 75% pool saturation.

---

## RB-12: Database Deadlocks on Ledger Transfers

- **Severity:** SEV-2 | **Domain:** Database / ACID
- **Symptoms:** PostgreSQL `DeadlockDetected` (`SQLSTATE 40P01`) errors on concurrent bidirectional account transfers.
- **Detection Signals:** Spike in `40P01` exceptions in API logs; `pg_stat_database.deadlocks` counter climbing.
- **Impact:** Aborted customer transfers requiring retries; degraded payment throughput.
- **Likely Causes:** Transaction 1 locks Account A then Account B while Transaction 2 simultaneously locks Account B then Account A.
- **Safe Diagnostic Commands:**
  ```bash
  psql -c "SELECT datname, deadlocks FROM pg_stat_database WHERE datname = current_database();"
kubectl logs -l app=banking-api --tail=200 | grep -i 'deadlock\|40P01'
  ```
- **Mitigation:** Enable bounded jittered retry (max 3 attempts) on `40P01` serialization/deadlock errors.
- **Recovery:** Enforce deterministic primary-key lock ordering (`sorted([src_id, dst_id])`) before `SELECT ... FOR UPDATE` across every transfer and reversal path.
- **Validation:** Run concurrent bidirectional transfer stress test (`pytest -k concurrent_transfer`) and verify `0` deadlocks across 1,000 parallel swaps.
- **Escalation Criteria:** Escalate to Principal Data Architect if deadlocks stem from unindexed foreign-key locks or ORM flush ordering.
- **Prevention:** Centralize all multi-account row locking inside a single `lock_accounts_ordered()` repository helper.

---

## RB-13: Failed Alembic Schema Migration and Lock Timeout

- **Severity:** SEV-1 | **Domain:** Database / Migrations
- **Symptoms:** Release pipeline hangs on `alembic upgrade head`; production traffic stalls waiting behind an `ACCESS EXCLUSIVE` lock queue.
- **Detection Signals:** `pg_locks` shows `ALTER TABLE` waiting on a long-running `SELECT`, blocking all subsequent `INSERT`/`UPDATE` queries.
- **Impact:** Site-wide write outage during deployment window.
- **Likely Causes:** Destructive or table-rewriting DDL (`ALTER COLUMN TYPE`, `ADD COLUMN ... NOT NULL DEFAULT` on older engines, non-concurrent index) run without `lock_timeout`.
- **Safe Diagnostic Commands:**
  ```bash
  psql -c "SELECT pid, wait_event_type, wait_event, left(query, 80) FROM pg_stat_activity WHERE wait_event_type = 'Lock';"
uv run alembic current && uv run alembic heads
  ```
- **Mitigation:** Cancel the blocked migration PID immediately (`pg_cancel_backend`) to unblock production traffic; halt deployment rollout.
- **Recovery:** Rewrite migration using Expand-and-Contract pattern with `SET lock_timeout = '2s'`, `CREATE INDEX CONCURRENTLY`, and batched backfills.
- **Validation:** Dry-run migration against production-sized anonymized snapshot confirming lock hold `< 100ms`.
- **Escalation Criteria:** Escalate to DBA and Release Manager if `alembic_version` is out of sync with actual schema state. **Privileged/Destructive:** Never manually edit `alembic_version` without DBA verification.
- **Prevention:** Add automated CI migration linter forbidding non-concurrent indexes and missing `lock_timeout`.

---

## RB-14: Redis Cache Outage and Stampede Mitigation

- **Severity:** SEV-2 | **Domain:** Caching / Redis
- **Symptoms:** `redis.exceptions.ConnectionError` or `TimeoutError`; sudden 10x read-query spike on PostgreSQL.
- **Detection Signals:** Redis cache hit ratio drops to `0%`; Postgres CPU spikes; Redis `evicted_keys` or failover alerts.
- **Impact:** Elevated API latency; risk of secondary PostgreSQL overload if stampede is unthrottled.
- **Likely Causes:** Redis primary failover; memory exhaustion (`maxmemory` reached); simultaneous TTL expiry of hot FX/reference keys.
- **Safe Diagnostic Commands:**
  ```bash
  redis-cli -h <host> --tls INFO memory
redis-cli -h <host> --tls INFO replication
  ```
- **Mitigation:** Activate circuit-breaker fallback to short-lived in-process TTL cache for non-sensitive reference data; apply DB read-replica routing.
- **Recovery:** Restore Redis primary/replica health, tune `maxmemory-policy allkeys-lru`, and add single-flight mutex + jittered TTLs on hot keys.
- **Validation:** Verify cache hit rate returns `> 90%` and PostgreSQL read QPS drops to normal baseline.
- **Escalation Criteria:** Escalate to Cloud Infrastructure if Azure Cache for Redis experiences regional hardware failure.
- **Prevention:** Never cache authoritative ledger balances; test Redis-down degraded mode in automated chaos drills.

---

## RB-15: Duplicate Transaction Posting Remediation

- **Severity:** SEV-1 | **Domain:** Financial Ledger
- **Symptoms:** Customer or reconciliation alerts report two identical debits/credits for a single payment instruction.
- **Detection Signals:** Reconciliation break queue flags duplicate `(external_ref, amount, account_id)` within narrow window; missing or bypassed `Idempotency-Key`.
- **Impact:** Direct financial inaccuracy, potential customer overdraft, and regulatory/reputational exposure.
- **Likely Causes:** Client retried after timeout with a newly generated `Idempotency-Key`; Kafka consumer processed an at-least-once event without deduplicating `event_id`.
- **Safe Diagnostic Commands:**
  ```bash
  psql -c "SELECT id, idempotency_key, amount_minor, created_at FROM ledger_journals WHERE external_ref = '<ref>' ORDER BY created_at;"
  ```
- **Mitigation:** Pause offending producer/consumer or client retry job immediately to stop further duplicates; freeze affected payout if not yet settled externally.
- **Recovery:** NEVER `DELETE` or `UPDATE` the duplicate ledger row. Submit a **compensating reversal journal** (`reverses_entry_id`) through Maker-Checker dual control.
- **Validation:** Confirm account balance matches expected state, trial balance nets to `0.00`, and audit trail links original + reversal entries.
- **Escalation Criteria:** Immediate P1 escalation to Financial Control, Banking Operations, and Incident Commander. **Privileged/Destructive:** Posting compensating reversals requires Maker-Checker approval.
- **Prevention:** Mandate deterministic client-generated `Idempotency-Key` + DB unique constraint and consumer `processed_events` deduplication table.

---

## RB-16: Incorrect Financial Math and Rounding Discrepancy

- **Severity:** SEV-1 | **Domain:** Financial Precision
- **Symptoms:** Penny/sub-cent variance detected between subledger calculations, FX conversions, or interest accruals and General Ledger.
- **Detection Signals:** GL reconciliation variance `!= 0.00`; automated invariant test fails; audit detects IEEE 754 `float` artifact (e.g. `10.000000000000002`).
- **Impact:** Regulatory breach (BCBS 239 accuracy), broken trial balance, incorrect customer statements.
- **Likely Causes:** Accidental conversion of `Decimal` to `float` in JSON/Pandas/Polars step; inconsistent rounding mode (`ROUND_HALF_UP` vs `ROUND_HALF_EVEN`); wrong ISO 4217 minor-unit scale (e.g., JPY 0 vs GBP 2).
- **Safe Diagnostic Commands:**
  ```bash
  git grep -n 'float(' flagship-platform/src/
uv run pytest -q tests/ -k 'decimal or ledger or recon'
  ```
- **Mitigation:** Halt downstream regulatory report submission and payout settlement for affected batch.
- **Recovery:** Patch calculation to use `Decimal` + explicit `ROUND_HALF_EVEN` + currency scale table; post Maker-Checker adjustment journals for any settled penny variances.
- **Validation:** Re-run full historical shadow calculation and assert `0.00` variance across 100% of test and production rows.
- **Escalation Criteria:** Escalate to Financial Control and Chief Risk Technology Officer if regulatory filings were already transmitted.
- **Prevention:** Ban `float` on monetary fields via Pydantic strict `Decimal`, `mypy` `NewType`, and Hypothesis property-based tests.

---

## RB-17: Failed GL-to-Subledger Reconciliation

- **Severity:** SEV-1 | **Domain:** Banking Operations
- **Symptoms:** Daily automated reconciliation job reports `UNMATCHED` or `VARIANCE` breaks exceeding tolerance (`0.00` principal).
- **Detection Signals:** Reconciliation control gate fails; Streamlit Control Centre displays `BREAK` banner; PagerDuty Finance Ops alert.
- **Impact:** EOD books cannot close; downstream BCBS 239 and treasury liquidity reports blocked.
- **Likely Causes:** Late-arriving upstream settlement file (T+1 timing); dropped CDC event; duplicate posting (`RB-15`); FX rate cutoff mismatch.
- **Safe Diagnostic Commands:**
  ```bash
  uv run python -m banking_platform.cli recon summary --business-date <YYYY-MM-DD>
# Inspect break classifications: TIMING vs MISSING_LEG vs AMOUNT_MISMATCH
  ```
- **Mitigation:** Hold EOD sign-off; check upstream file manifest completeness watermarks before declaring a true data loss.
- **Recovery:** If late file: ingest and re-run idempotent recon. If missing/duplicate leg: replay outbox/CDC or post Maker-Checker adjustment journal.
- **Validation:** Re-run reconciliation engine and confirm `0` unexplained principal breaks and signed-off audit record.
- **Escalation Criteria:** Escalate to Finance Controller if break exceeds materiality threshold or threatens regulatory reporting deadline (`RB-46`).
- **Prevention:** Add upstream manifest completeness checks before recon trigger and alert on CDC lag > 60s.

---

## RB-18: Unbalanced Double-Entry Journal Detection

- **Severity:** SEV-1 | **Domain:** Financial Ledger
- **Symptoms:** Accounting invariant monitor detects a journal batch where `SUM(debits) != SUM(credits)`.
- **Detection Signals:** Continuous ledger invariant check returns non-zero delta; P1 alert fires immediately.
- **Impact:** Fundamental accounting corruption; immediate halt of affected ledger posting service.
- **Likely Causes:** Buggy partial commit without transaction wrapper; manual SQL script bypassing service layer; multi-currency leg missing FX suspense leg.
- **Safe Diagnostic Commands:**
  ```bash
  psql -c "SELECT journal_id, currency, SUM(debit_minor) - SUM(credit_minor) AS delta FROM ledger_entries GROUP BY journal_id, currency HAVING SUM(debit_minor) <> SUM(credit_minor);"
  ```
- **Mitigation:** Put ledger posting API into read-only maintenance mode immediately to contain blast radius.
- **Recovery:** Identify exact offending commit/journal, preserve forensic snapshot, deploy code fix, and post audited Maker-Checker balancing journal.
- **Validation:** Assert global trial balance delta == `0` across all currencies and historical dates.
- **Escalation Criteria:** Immediate P1 to CISO (rule out tampering), Financial Control, and Principal Architect. **Privileged/Destructive:** Direct SQL edits to ledger tables are strictly forbidden.
- **Prevention:** Enforce atomic single-transaction journal posting with pre-commit balance assertions and DB-level deferred constraint triggers.

---

## RB-19: Hot-Account Omnibus Lock Contention

- **Severity:** SEV-2 | **Domain:** Database / Scalability
- **Symptoms:** Payment throughput plateaus and p99 latency spikes during peak retail hours; `pg_locks` shows hundreds of waiters on a single row (`FEE_OMNIBUS_GBP`).
- **Detection Signals:** High `Lock:transactionid` wait events in Postgres Performance Insights; rising transfer timeouts.
- **Impact:** System-wide payment slowdown despite low overall DB CPU.
- **Likely Causes:** Every transaction acquires `SELECT ... FOR UPDATE` on the same bank-owned fee or settlement omnibus account row.
- **Safe Diagnostic Commands:**
  ```bash
  psql -c "SELECT locktype, relation::regclass, mode, count(*) FROM pg_locks WHERE NOT granted GROUP BY 1,2,3;"
  ```
- **Mitigation:** Temporarily shed non-urgent batch fee sweeps until peak traffic subsides.
- **Recovery:** Implement sub-account sharding (`FEE_OMNIBUS_00..31`) hashed by `transaction_id` with periodic rollup sweeps into master GL.
- **Validation:** Verify lock wait time drops `< 2ms` and throughput scales linearly under peak load test.
- **Escalation Criteria:** Escalate to Principal Data Architect and Financial Control to approve omnibus sub-account chart-of-accounts mapping.
- **Prevention:** Identify shared omnibus/suspense accounts during design review and shard them proactively.

---

## RB-20: Database Corruption and Point-in-Time Recovery (PITR)

- **Severity:** SEV-1 | **Domain:** Database / BCDR
- **Symptoms:** PostgreSQL page checksum errors, accidental bulk table drop/truncation, or ransomware/bad-script corruption.
- **Detection Signals:** Postgres logs `invalid page in block`; sudden catastrophic drop in row counts; checksum failure alerts.
- **Impact:** Total or partial loss of authoritative OLTP state until restored.
- **Likely Causes:** Underlying storage corruption, misconfigured destructive migration, or unauthorized privileged script.
- **Safe Diagnostic Commands:**
  ```bash
  # Read-only verification of latest WAL archive and backup timestamp
az postgres flexible-server backup list -g <rg> -n <server>
  ```
- **Mitigation:** Immediately fence primary database (revoke app write creds) to stop further corruption and preserve forensic WAL logs.
- **Recovery:** Provision a new PostgreSQL instance via PITR to the exact timestamp immediately preceding the corruption event; replay verified post-incident idempotent transactions from Kafka/Outbox logs.
- **Validation:** Run full ledger trial-balance invariant check, row-count audit, and GL reconciliation before re-opening write traffic.
- **Escalation Criteria:** Executive SEV-1 Incident Commander, DBA Lead, CISO, and Regulatory Liaison. **Privileged/Destructive:** PITR cutover requires dual executive authorization.
- **Prevention:** Enable data checksums, immutable WORM WAL backups, least-privilege DB roles (no `DROP`/`TRUNCATE` for app users), and weekly automated restore drills.

---
