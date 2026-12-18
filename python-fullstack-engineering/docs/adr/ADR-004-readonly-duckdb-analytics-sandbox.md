# ADR-004: Read-Only DuckDB Analytics Sandbox Isolated from OLTP

- **Status:** Accepted
- **Date:** 2026-04-01
- **Deciders:** Principal Data Platform Architect, Database Reliability Lead, Security Architect
- **Related:** [ADR-002](ADR-002-modular-monolith-first.md), [ADR-003](ADR-003-decimal-financial-ledger.md)

## Context

Analysts, data engineers, and auditors need interactive SQL and Polars exploration over banking datasets (transactions, reconciliation breaks, fraud signals, GL snapshots). Running unbounded analytical `GROUP BY` and window queries directly against the transactional OLTP ledger database risks lock contention, buffer-pool eviction, connection-pool exhaustion, and payment latency spikes. Allowing arbitrary SQL execution also introduces SQL injection and data-exfiltration risks if not strictly sandboxed.

## Options Considered

1. **Direct Queries on Primary OLTP Postgres/SQLite:** Unacceptable blast radius; analytical scans contend with payment commits.
2. **Dedicated Cloud Data Warehouse Only (Databricks SQL / Snowflake):** Ideal for multi-terabyte enterprise workloads, but adds external cloud dependency and cold-start cost for local development and sub-10GB operational datasets.
3. **Read-Only Embedded DuckDB Sandbox over Curated Parquet/CSV Snapshots (Selected):** Sub-second vectorized columnar execution locally and in container pods, zero impact on OLTP, and strict read-only filesystem/SQL controls.

## Decision

Provide an isolated **Read-Only DuckDB Analytics Sandbox** (`flagship-platform` analytics module) with defense-in-depth controls:
1. **OLTP Isolation:** DuckDB queries only curated, PII-masked Parquet/Arrow/CSV snapshots exported from the Medallion Silver/Gold layer — never the live OLTP ledger tables.
2. **Read-Only Mode & Filesystem Confinement:** Connections open with `read_only=True` (or in-memory with pre-registered views), `enable_external_access=false` after view registration, and disabled `COPY TO` / `ATTACH` / `INSTALL` statements.
3. **SQL Allowlist & AST Validation:** User-submitted SQL is parsed/validated to permit only single-statement `SELECT` / `WITH ... SELECT` queries; DDL (`DROP`, `ALTER`, `CREATE`), DML (`INSERT`, `UPDATE`, `DELETE`), and `PRAGMA` statements are rejected before execution.
4. **Resource Quotas:** Enforce `SET memory_limit='512MB'`, `SET threads=2`, row-limit caps (`LIMIT 1000`), and execution timeouts so runaway cross-joins cannot OOM the API container.
5. **Audit Trail:** Every executed query, user identity, row count, and latency is logged to the immutable audit trail.

## Consequences

- **Positive:** Millisecond OLAP aggregations over millions of rows with zero OLTP lock contention; works identically offline (`make demo`) and in cloud containers.
- **Negative:** Analytical snapshots have bounded freshness (e.g., 1–5 minute micro-batch lag) rather than synchronous OLTP read-after-write consistency.
- **Mitigation:** Clearly display snapshot watermark timestamp (`as_of_utc`) in the UI and API responses so analysts know exact data freshness.
