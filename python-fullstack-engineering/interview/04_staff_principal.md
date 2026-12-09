# Staff & Principal Architect Interview Bank (`Q191` – `Q260`)

> 70 Staff/Principal questions covering Clean Architecture, Outbox/Saga/CQRS, Data Mesh, Zero Trust, DevSecOps, FinOps, BCBS 239/DORA, and governed AI.

---

### Q191: When should you choose a Modular Monolith over Microservices, and what are your exact extraction triggers?
- **Answer:** Start with a strictly bounded Modular Monolith (`ADR-002`) to keep ACID transactions, local testing, and domain iteration fast. Extract a microservice only for independent scaling (e.g., 50x fraud scoring), PCI/regulatory blast-radius isolation, or >3-squad merge contention.
- **Trade-Off / Production Note:** Enforce module import boundaries in CI so extraction stays mechanical.

### Q192: Design a Clean / Hexagonal Architecture for a Python banking platform.
- **Answer:** Keep pure domain logic (`Decimal` ledger rules, recon engine) at the center with zero framework imports; define `Protocol` ports for repositories/gateways; place FastAPI, SQLAlchemy, HTTPX, and DuckDB in outer adapters.
- **Trade-Off / Production Note:** Enables microsecond pure-Python unit tests and painless framework swaps.

### Q193: Explain CQRS (Command Query Responsibility Segregation) in a banking data platform.
- **Answer:** Separate the strongly consistent OLTP write model (PostgreSQL double-entry ledger) from optimized read models (materialized balance projections, read-only DuckDB sandbox, Databricks Gold lakehouse) updated via Outbox/CDC.
- **Trade-Off / Production Note:** Protects payment write latency from heavy analytical queries.

### Q194: Compare Choreographed vs Orchestrated Sagas for cross-border payment settlement.
- **Answer:** Orchestrated Sagas use a central persisted state machine (clear visibility, easier timeout/compensation handling, audit-friendly for regulators); Choreographed Sagas emit peer events (looser coupling, harder to trace cyclic failures).
- **Trade-Off / Production Note:** Prefer Orchestrated Sagas for regulated multi-step financial workflows.

### Q195: Apply CAP and PACELC theorems to a multi-region banking ledger.
- **Answer:** During a network partition (P), a ledger must choose Consistency (CP) over Availability (AP) for debits to prevent double-spend/overdrafts; even without partitions (E), synchronous cross-region consensus trades Latency (L) for Consistency (C).
- **Trade-Off / Production Note:** Use regional primary + warm Active-Passive DR rather than naive multi-master active-active.

### Q196: How do you architect a Federated Data Mesh using Databricks Unity Catalog without creating data swamps?
- **Answer:** Decentralize domain data-product ownership (Retail, Cards, Treasury, Risk) while centralizing governance metadata, lineage, ABAC/RLS, and golden DABs/contract templates via a central Platform Team.
- **Trade-Off / Production Note:** Every Gold data product must declare owner, SLA, schema contract, and DQ score.

### Q197: Design a Zero-Trust security architecture for an Azure + Databricks + FastAPI banking platform.
- **Answer:** Eliminate perimeter trust and static secrets: Entra ID OIDC/WIF, Managed Identities, Private Link everywhere (no public IPs), mTLS, CMK envelope encryption, Unity Catalog RLS/masking, and WORM audit logs.
- **Trade-Off / Production Note:** Assume breach at every layer and minimize blast radius.

### Q198: How do you design BCBS 239 compliance directly into a data engineering platform?
- **Answer:** Embed the 4 pillars by construction: Accuracy/Integrity (`Decimal`, WAP/Quarantine, GL recon), Completeness (row conservation, manifests), Timeliness (SLO alerts, Tier-0 queues), and Adaptability/Lineage (Unity Catalog column lineage + bitemporal SCD2).
- **Trade-Off / Production Note:** Replaces fragile manual EOD spreadsheets with auditable code.

### Q199: How does EU DORA (Digital Operational Resilience Act) reshape data platform architecture?
- **Answer:** DORA mandates ICT risk governance, tested RPO/RTO resilience (quarterly GameDays), third-party concentration risk management, credible cloud exit strategies (open formats: Delta/Iceberg, OTel, containers), and rapid incident reporting.
- **Trade-Off / Production Note:** Paper DR plans no longer pass supervisory inspection.

### Q200: Design a complete DevSecOps software supply-chain pipeline for Python services.
- **Answer:** Locked `uv.lock`, `ruff`/`mypy`/`pytest`, SAST (`bandit`/`semgrep`), SCA (`pip-audit`), secret scanning (`gitleaks` + push protection), container scan (`trivy`), CycloneDX SBOM, Cosign keyless signing, and K8s admission verification.
- **Trade-Off / Production Note:** Automates compliance evidence on every PR.

### Q201: How do you build an Enterprise FinOps chargeback & optimization program for Azure + Databricks?
- **Answer:** Mandate Terraform/DABs tags (`domain`, `env`, `cost_center`, `owner`), ingest `system.billing.usage` + Azure Cost Exports daily in Polars, apportion shared SQL warehouse costs via `query.history`, enforce 15-min idle auto-termination, and alert on >20% spend anomalies.
- **Trade-Off / Production Note:** Typically recovers 25%–40% of wasted cloud spend.

### Q202: Design a Governed AI / RAG Copilot for banking reconciliation triage (`ADR-005`).
- **Answer:** Deterministic pre-inference PII redaction gateway -> prompt-injection guard -> ACL-filtered retrieval over runbooks/contracts -> private LLM with strict Pydantic citation schema -> zero write tools -> mandatory HITL draft ticket routed through Maker-Checker -> MRM audit trail.
- **Trade-Off / Production Note:** Satisfies SR 11-7, GDPR, PCI-DSS, and EU AI Act controls.

### Q203: How do you defend an enterprise LLM system against indirect prompt injection?
- **Answer:** Separate system instructions from untrusted data payloads, run injection classifiers, enforce strict output schemas, grant **zero** state-mutating tools to the model, and require human Maker-Checker approval for any proposed action.
- **Trade-Off / Production Note:** Treat all external text (wire memos, PDFs, emails) as adversarial.

### Q204: How do you design deterministic evaluation (Evals) for a banking AI copilot in CI?
- **Answer:** Curate SME-labeled golden datasets measuring citation faithfulness (`>= 98%`), PII leak rate (`0%`), prompt-injection refusal (`100%`), and JSON schema compliance (`100%`), blocking model/prompt promotions on regression.
- **Trade-Off / Production Note:** Pin immutable model versions with `temperature=0.0`.

### Q205: How do you architect PCI-DSS scope minimization in a modern data platform?
- **Answer:** Tokenize PANs at the payment ingress edge inside an isolated Cardholder Data Environment (CDE) vault; propagate only surrogate tokens into FastAPI services, Kafka, and the analytical lakehouse.
- **Trade-Off / Production Note:** Shrinks PCI audit boundary from dozens of services to one hardened vault.

### Q206: Design a GDPR 'Right to Erasure' (RTBF) architecture for an immutable lakehouse and audit log.
- **Answer:** Crypto-shredding (encrypt customer PII with a per-customer key in KMS and delete the key on erasure) or store PII in a segregated lookup table linked by surrogate `customer_id`, preserving immutable anonymized financial/regulatory ledgers.
- **Trade-Off / Production Note:** Balances GDPR erasure with statutory 7-year financial retention laws.

### Q207: How do you architect a Strangler Fig migration off a legacy COBOL core-banking mainframe?
- **Answer:** Place a FastAPI facade in front of channels, migrate read/analytics then low-risk write domains incrementally, stream mainframe CDC into a Shadow Parity Harness comparing 100% of outputs penny-for-penny for 30 days before shifting live writes.
- **Trade-Off / Production Note:** Eliminates catastrophic big-bang cutover risk.

### Q208: When do you choose Active-Passive vs Active-Active multi-region DR in banking?
- **Answer:** Use **Warm Active-Passive** for OLTP ledgers and lakehouses (avoids cross-region write conflicts and 2x+ cost while hitting RPO < 1m / RTO < 15m); use **Active-Active** for stateless edge gateways/APIs and read replicas.
- **Trade-Off / Production Note:** Always fence the failed primary before promoting DR to prevent split-brain.

### Q209: How do you design high-throughput omnibus/fee account processing without lock contention?
- **Answer:** Shard hot omnibus accounts into `N` sub-accounts (`FEE_OMNIBUS_00..31`) hashed by `transaction_id`, preserving real-time double-entry balance invariants and sweeping shards periodically into the master GL.
- **Trade-Off / Production Note:** Turns a single-row lock bottleneck into linear horizontal write throughput.

### Q210: How do you choose between Delta Lake, Apache Iceberg, and Delta UniForm?
- **Answer:** Standardize on Delta Lake 3.2+ for Databricks-primary lakehouses (Liquid Clustering, Photon, DVs); enable **Delta UniForm** (or native Iceberg) when Trino/Snowflake/BigQuery/DuckDB engines need interoperable reads without data duplication.
- **Trade-Off / Production Note:** Preserves multi-engine flexibility and DORA cloud-exit readiness.

### Q211: How do you establish an explicit migration threshold from Streamlit to React/TypeScript?
- **Answer:** Keep internal ops/analytics tools (<300 concurrent users) in Streamlit (`ADR-001`) for 4x faster Python-only velocity; migrate to React/TypeScript for public customer portals, >300 concurrent users/replica, or strict bespoke WCAG/offline UX.
- **Trade-Off / Production Note:** API-first separation ensures UI migration requires zero backend rewrite.

### Q212: Design a multi-tier data freshness architecture (Hot / Warm / Cold) for a bank.
- **Answer:** Hot (`< 100ms`): Kafka + stateful fraud/payments; Warm (`1–5 min`): Debezium CDC + Delta Silver + DuckDB sandbox; Cold (`EOD batch`): Polars/Databricks Gold GL reconciliation and BCBS 239 filings.
- **Trade-Off / Production Note:** Prevents over-engineering every dashboard as expensive sub-second streaming.

### Q213: How do you govern data contracts across 10 independent engineering squads?
- **Answer:** Store versioned Pydantic/JSON/Avro contracts in Git, enforce compatibility checks (`BACKWARD`) in producer CI, run WAP/Quarantine validation at consumer Silver ingestion, and expose contract health in Unity Catalog.
- **Trade-Off / Production Note:** Turns informal Slack schema notifications into automated CI gates.

### Q214: How do you design an immutable, tamper-evident audit logging system?
- **Answer:** Append-only audit table/stream written to WORM object storage (Azure Immutable Blob Storage) with cryptographic hash chaining (`prev_hash`, `entry_hash`), denying `UPDATE`/`DELETE` even for DBA roles.
- **Trade-Off / Production Note:** Provides non-repudiation for regulators and forensic incident response.

### Q215: Explain how you design bulkheads and load shedding for a Tier-0 banking API.
- **Answer:** Separate connection pools, threadpools, and K8s deployments for Tier-0 payments vs Tier-2 reporting; apply per-tenant token buckets and priority load shedding so reporting spikes never degrade payments.
- **Trade-Off / Production Note:** Graceful degradation beats total cascading collapse.

### Q216: How do you evaluate Polars/DuckDB vs PySpark from a Staff FinOps & TCO lens?
- **Answer:** Compute TCO = cloud compute + storage + engineering maintenance + governance cost. For `< 100 GB` pipelines, Polars/DuckDB cuts cloud cost 85% and eliminates JVM/cluster toil; above 100 GB–1 TB or multi-team UC federation, PySpark/Photon wins.
- **Trade-Off / Production Note:** Avoids both premature Spark sprawl and single-node OOM cliffs.

### Q217: Design an end-to-end automated reconciliation framework for multi-rail payments (FPS, SEPA, SWIFT, Cards).
- **Answer:** Ingest rail settlement files + internal ledger into normalized `Decimal` models, match on deterministic + fuzzy timing windows (T+0/T+1/T+2), classify breaks automatically, age open breaks against SLA, and require Maker-Checker for write-offs/adjustments.
- **Trade-Off / Production Note:** Provides continuous proof of financial integrity.

### Q218: How do you handle clock skew and distributed ordering across microservices and Kafka?
- **Answer:** Synchronize hosts via NTP/Chrony, use monotonic sequence numbers / Postgres LSNs / ULIDs for causal ordering, separate `event_time` from `ingested_at_utc`, and never rely on wall-clock timestamps alone for financial ordering.
- **Trade-Off / Production Note:** Wall clocks can jump backward during NTP adjustments.

### Q219: How do you design paved roads (Internal Developer Platform) for a 50-engineer data org?
- **Answer:** Provide golden Copier/Cookiecutter templates pre-wired with `uv`, `ruff`, `mypy`, `pytest`, OIDC, OTel, `structlog` PII scrubbing, DABs, and Terraform modules so the compliant path is the fastest path.
- **Trade-Off / Production Note:** Scales Staff engineering standards without creating a bottleneck committee.

### Q220: How do you architect real-time feature serving for fraud ML without training-serving skew?
- **Answer:** Compute streaming velocity features from a single versioned definition (Feature Store / Delta + Redis online store) shared by both offline point-in-time training joins and online <10ms inference lookups.
- **Trade-Off / Production Note:** Point-in-time joins prevent future data leakage during model training.

### Q221: Explain Model Risk Management (SR 11-7) requirements for Python ML and LLM systems.
- **Answer:** Requires conceptual soundness documentation, independent validation, versioned datasets/code/weights, ongoing drift/performance monitoring, challenger/champion testing, and documented fallback/kill-switches.
- **Trade-Off / Production Note:** Applies equally to traditional credit/fraud ML and GenAI copilots.

### Q222: How do you design zero-downtime blue-green or canary releases for stateful streaming jobs?
- **Answer:** Run the new streaming version with a fresh checkpoint reading from a coordinated offset into a staging/shadow table, verify output parity against the live stream, then switch downstream views atomically and drain the old job.
- **Trade-Off / Production Note:** Prevents checkpoint-incompatibility outages during stateful upgrades.

### Q223: How do you prevent secret sprawl across 30+ repositories and multi-cloud pipelines?
- **Answer:** Eliminate static secrets via OIDC WIF + Managed Identities, enforce GitHub Push Protection + Gitleaks pre-commit globally, centralize unavoidable third-party secrets in Key Vault with automated rotation, and run continuous secret scanning.
- **Trade-Off / Production Note:** Defense in depth beats developer willpower.

### Q224: Design a multi-tenant data isolation strategy for a B2B corporate banking platform.
- **Answer:** Choose isolation tier by risk/regulation: shared schema + mandatory `tenant_id` + PostgreSQL RLS for standard tenants; dedicated schema/DB or dedicated UC catalog + CMK encryption for Tier-1 regulated enterprise clients.
- **Trade-Off / Production Note:** Always enforce `tenant_id` from verified JWT claims, never client request bodies.

### Q225: How do you handle idempotent webhook delivery to external banking partners?
- **Answer:** Persist outbound webhook events via Transactional Outbox, sign payloads with HMAC-SHA256 + timestamp (`X-Signature`, replay window 5 min), include unique `event_id`, retry with exponential backoff, and dead-letter after 24h.
- **Trade-Off / Production Note:** Protects both delivery reliability and authenticity.

### Q226: Explain how you govern third-party Python packages (supply-chain risk) in a bank.
- **Answer:** Route `uv` through a private vetted artifact proxy (JFrog/Azure Artifacts) with quarantine periods for newly published packages, enforce hash-pinned `uv.lock`, `pip-audit`, and license compliance checks in CI.
- **Trade-Off / Production Note:** Blocks typosquatting and malicious PyPI releases.

### Q227: How do you design an observability strategy that unites App SRE and Data Reliability Engineering?
- **Answer:** Combine Golden Signals (latency, traffic, errors, saturation) with Data SLIs (freshness watermark, row-count bounds, schema-drift count, quarantine rate, GL recon breaks) in a single OTel/dashboard plane.
- **Trade-Off / Production Note:** An API returning HTTP 200 over stale/corrupt data is still an outage.

### Q228: How do you manage technical debt systematically across a growing modular monolith?
- **Answer:** Track architectural invariants via automated fitness functions (import-linter, test coverage, query count limits, cyclomatic complexity, ADRs) and allocate 15–20% continuous capacity to high-interest debt impacting velocity or risk.
- **Trade-Off / Production Note:** Automated fitness functions prevent debt from silently re-entering.

### Q229: Design a safe, audited emergency break-glass access workflow for production databases.
- **Answer:** Zero standing prod write access; engineers request time-boxed (1-hour) elevation via Entra ID PIM referencing an active SEV-1 incident ticket, approved by a peer/lead, with full SQL session recording and post-incident review.
- **Trade-Off / Production Note:** Balances 3 AM incident speed with strict SOX/PCI auditability.

### Q230: How do you architect cross-border data residency (UK/EU/US) in a global lakehouse?
- **Answer:** Deploy regional storage/compute planes (UK South, West Europe, East US) keeping raw PII strictly within sovereign boundaries; replicate only anonymized/aggregated Gold metrics globally with Unity Catalog region tags.
- **Trade-Off / Production Note:** Prevents inadvertent GDPR/data-sovereignty violations.

### Q231: Explain how you design an internal API gateway vs letting services call each other directly.
- **Answer:** Use an edge gateway for external AuthN, WAF, TLS termination, and rate limiting; inside a modular monolith use in-process calls; across extracted microservices use mTLS service mesh + OpenAPI/Protobuf contracts.
- **Trade-Off / Production Note:** Avoid creating a 'smart' ESB gateway packed with domain business logic.

### Q232: How do you ensure deterministic reproducibility of regulatory reports 5 years later?
- **Answer:** Version code (Git SHA), locked dependencies (`uv.lock`), immutable Bronze snapshots / Delta Time Travel or archival snapshots, bitemporal dimensions, and store the exact execution manifest alongside each filed report.
- **Trade-Off / Production Note:** Enables 1-command reproduction during central-bank audits.

### Q233: How do you design an event-driven architecture that avoids 'distributed monolith' anti-patterns?
- **Answer:** Emit lean domain fact events (`PaymentPosted`) owned by the producer, avoid synchronous RPC chains across 5 services, version schemas compatibly, and keep consumers decoupled with local read projections.
- **Trade-Off / Production Note:** If 4 services must deploy together every release, you built a distributed monolith.

### Q234: Explain how you use Architecture Decision Records (ADRs) to drive alignment across teams.
- **Answer:** Write concise 1-page ADRs capturing Context, Options, Decision, Reversal/Migration Thresholds, and Consequences; review asynchronously via PRs and never delete superseded ADRs.
- **Trade-Off / Production Note:** Eliminates re-litigating settled decisions every quarter.

### Q235: How do you design load testing and chaos engineering for a banking data platform?
- **Answer:** Run automated k6/Locust load tests in staging simulating 3x peak payment/recon traffic plus GameDay chaos drills (kill Redis, inject 2s DB latency, drop primary region) verifying circuit breakers and runbooks.
- **Trade-Off / Production Note:** Confidence comes from rehearsed failure, not optimism.

### Q236: How do you choose between Kafka, Azure Event Hubs, and Redis Streams?
- **Answer:** Use **Kafka / Event Hubs (Kafka protocol)** for durable, multi-consumer, replayable enterprise event backbones; use **Redis Streams** only for lightweight low-latency intra-app queues where broker simplicity outweighs long-term log retention.
- **Trade-Off / Production Note:** Align broker choice with retention, Schema Registry, and ops maturity.

### Q237: Design a self-healing data pipeline pattern for transient cloud/network failures.
- **Answer:** Combine idempotent task execution, bounded jittered retries, Databricks Job Repair Run, WAP staging isolation, and automated quarantine alerting — paging humans only when automated recovery exhausts budget.
- **Trade-Off / Production Note:** Cuts on-call alert fatigue by >70%.

### Q238: How do you structure a Staff-level RFC / Design Doc for an Architecture Review Board?
- **Answer:** Lead with Problem Statement, Non-Goals, Invariants & SLAs, Proposed Architecture + Alternatives Rejected, Failure Modes & Blast Radius, Security/Compliance (STRIDE/BCBS 239), FinOps Cost Estimate, and Rollout/Rollback Plan.
- **Trade-Off / Production Note:** Reviewers care most about what fails and how you recover.

### Q239: How do you migrate a legacy Pandas ETL codebase to Polars/DuckDB safely?
- **Answer:** Wrap existing outputs in a golden parity test harness (`Decimal`/row-count/checksum match), migrate highest-cost/OOM-prone pipelines first using Polars lazy scans, run parallel shadow outputs, and cut over once 100% parity is proven.
- **Trade-Off / Production Note:** Never rewrite a working financial pipeline without automated parity verification.

### Q240: How do you enforce privacy-by-design in synthetic test data generation?
- **Answer:** Never copy production PII into dev/staging. Build deterministic seeded synthetic generators (like `generate_synthetic_banking.py`) that model realistic distributions, edge cases, reversals, and reconciliation breaks without real customer data.
- **Trade-Off / Production Note:** Eliminates staging-environment data-breach risk entirely.

### Q241: Explain the trade-offs of Serverless vs Provisioned Compute in Databricks and Azure.
- **Answer:** Serverless gives instant startup (<5s), zero idle waste, and automatic scaling for bursty BI/ETL; provisioned clusters/reserved instances cost less per hour for steady 24/7 high-utilization streaming or heavy batch.
- **Trade-Off / Production Note:** Mix both based on workload duty cycle.

### Q242: How do you architect an effective data catalog and discovery experience?
- **Answer:** Auto-harvest technical metadata and column lineage from Unity Catalog/dbt/Pydantic contracts, enrich with business owners/SLAs/DQ scores, and enforce CI gates rejecting undocumented Gold tables.
- **Trade-Off / Production Note:** Manual wikis rot in weeks; automated metadata stays accurate.

### Q243: Design a safe multi-step rollout for a new fraud-scoring rule or ML model.
- **Answer:** Deploy in **Shadow Mode** (log scores without blocking) -> compare precision/recall against historical fraud labels -> **Canary Mode** (5% traffic with kill-switch) -> gradual ramp with real-time false-positive monitoring.
- **Trade-Off / Production Note:** False positives blocking legitimate customer cards destroy trust immediately.

### Q244: How do you reconcile eventual consistency in an event-driven platform with strict banking UX?
- **Answer:** Return synchronous acknowledgment of the authoritative OLTP ledger write (`201 Created` with updated balance) while projecting analytical/reporting views asynchronously with an explicit `as_of_utc` watermark.
- **Trade-Off / Production Note:** Users see immediate read-after-write consistency on their own account.

### Q245: Explain how you prevent cascading retries (retry storms) across a multi-hop API stack.
- **Answer:** Enforce per-hop deadline propagation, cap retries strictly at the outermost client (or 1 retry per hop with retry budgets `< 10%` of traffic), add full jitter, and trip circuit breakers early.
- **Trade-Off / Production Note:** 3 retries across 4 hops multiplies load by `4^4 = 256x` during an outage!

### Q246: How do you architect a unified CLI + API + UI platform without duplicating business logic?
- **Answer:** Put 100% of domain rules in the shared `src/banking_platform/` service layer; FastAPI, Typer CLI, and Streamlit UI act purely as thin adapters (with Streamlit calling FastAPI over HTTP).
- **Trade-Off / Production Note:** Single source of truth for validations, permissions, and audit logs.

### Q247: How do you design an effective incident command and postmortem culture?
- **Answer:** Separate Incident Commander (coordination), Comms Lead (stakeholders/regulators), and Ops Leads (remediation); conduct blameless postmortems within 48h converting every root cause into tracked engineering guardrails.
- **Trade-Off / Production Note:** Systemic resilience grows from honest postmortems.

### Q248: Explain how you balance developer velocity with strict banking compliance controls.
- **Answer:** Automate controls into CI/CD and platform templates (OIDC, SAST/SCA, DABs, WAP, PII scrubbing) so engineers get fast self-serve merges while auditors get continuous cryptographic evidence.
- **Trade-Off / Production Note:** Manual ticket-based gatekeeping slows delivery AND misses bugs.

### Q249: How do you design rate-limited, resumable bulk data exports for regulators or corporate clients?
- **Answer:** Accept async export job (`202 Accepted`), stream paginated/Parquet output into encrypted short-lived object storage, emit signed time-limited download URL (15 min TTL), and log export hash + actor to audit trail.
- **Trade-Off / Production Note:** Avoids API timeouts and container OOMs on multi-GB extracts.

### Q250: How do you handle schema/contract versioning in a long-lived Python monorepo?
- **Answer:** Namespace contracts explicitly (`v1`, `v2`), run automated backward-compatibility tests in CI, support `N` and `N-1` concurrently during migration windows, and track consumer telemetry before retiring deprecated versions.
- **Trade-Off / Production Note:** Data-driven deprecation prevents breaking silent consumers.

### Q251: Explain the role of property-based testing (`hypothesis`) and mutation testing in critical financial code.
- **Answer:** Property-based testing verifies algebraic invariants (conservation of money, idempotency, symmetry) across thousands of generated inputs; mutation testing verifies that tests actually catch subtle operator/rounding bugs.
- **Trade-Off / Production Note:** Ideal for ledger, FX, and fee-calculation cores.

### Q252: How do you architect cost-efficient archival storage for 7-year banking retention?
- **Answer:** Partition/cluster historical Delta/Parquet tables by `business_date`, compact cold partitions, and transition data older than 12 months to Azure Cool/Archive WORM storage tiers while retaining lightweight metadata catalogs.
- **Trade-Off / Production Note:** Cuts long-term compliance storage spend by 70%+.

### Q253: How do you design an automated data-quality scoring system (DQ Index) for executives?
- **Answer:** Aggregate weighted dimensions — Completeness, Accuracy (recon parity), Timeliness (freshness SLA), Validity (contract pass rate), and Uniqueness — per Gold data product and surface trends in the Control Centre.
- **Trade-Off / Production Note:** Turns abstract 'data quality' into actionable domain SLOs.

### Q254: Explain how you evaluate build vs buy for banking data platform components.
- **Answer:** Buy/adopt managed open standards for undifferentiated heavy lifting (Postgres Flexible, Databricks/UC, Entra ID, Kafka/Event Hubs); build proprietary Python domain engines where banking rules, reconciliation, and compliance differentiation live.
- **Trade-Off / Production Note:** Always verify DORA exit portability before signing multi-year vendor lock-in.

### Q255: How do you prevent 'config drift' and 'environment parity' bugs across dev, staging, and prod?
- **Answer:** Deploy identical immutable signed container digests across all environments, inject only environment-specific non-secret config + Key Vault references, and run the same Terraform/DABs modules with parameterized scales.
- **Trade-Off / Production Note:** Never rebuild a separate container image just for production.

### Q256: How do you design an asynchronous approval workflow that survives pod restarts and SLA expiries?
- **Answer:** Persist every approval state transition in PostgreSQL with `expires_at_utc`, run an idempotent scheduled sweeper (`FOR UPDATE SKIP LOCKED`) to expire stale requests, and emit audit events via Transactional Outbox.
- **Trade-Off / Production Note:** Zero state lives solely in process memory.

### Q257: Explain how you defend a platform against insider threats in a regulated bank.
- **Answer:** Enforce least-privilege RBAC/ABAC, Maker-Checker dual control, zero standing prod access (PIM break-glass), WORM audit logs inaccessible to DBAs/admins, and automated SIEM anomaly detection on bulk reads.
- **Trade-Off / Production Note:** Security controls must protect against compromised privileged accounts too.

### Q258: How do you scale a Python data team from 5 to 30 engineers without quality collapsing?
- **Answer:** Establish clear domain module ownership, paved-road repo templates, automated CI gates (`ruff`, `mypy`, `pytest`, security scans, OpenAPI diff), ADRs, and Staff-led design reviews on high-blast-radius changes.
- **Trade-Off / Production Note:** Automation enforces consistency; Staff engineers coach judgment.

### Q259: How do you design a kill-switch and feature-flag architecture for high-risk banking features?
- **Answer:** Gate risky launches (new fraud rules, AI copilot, new payment rail) behind centrally audited feature flags with instant `< 10s` rollback to deterministic fallback behavior, logging flag state on every transaction.
- **Trade-Off / Production Note:** Decouples code deployment from business release risk.

### Q260: What makes a Staff/Principal engineer's architecture defense compelling to both CISO and CFO?
- **Answer:** Quantifying both risk reduction (blast radius, zero-trust controls, regulatory alignment) and business economics (FinOps TCO, engineering velocity, reversible phased rollout) using real measured evidence.
- **Trade-Off / Production Note:** Great architecture connects engineering invariants directly to business resilience.
