# Distinguished Architect Interview Bank (`Q261` – `Q320`)

> 60 Distinguished/Fellow-level architecture defense questions covering enterprise trade-offs, multi-region resilience, DORA cloud exit, Model Risk Management (MRM), regulatory defense, and organizational scaling. Every question includes **Expected Answer**, **Reasoning**, **Alternatives / Trade-Offs**, **Common Mistakes**, and **Follow-Up**.

---

### Q261: Should a Tier-1 bank run its core double-entry ledger Active-Active across two cloud regions?
- **Expected Answer:** No for synchronous multi-master writes on arbitrary accounts; prefer regional primary + warm Active-Passive with semi-sync replication (or geo-sharded home-region ownership per customer).
- **Reasoning:** Cross-region synchronous consensus adds 20–80ms per commit and multi-master conflict resolution breaks strict balance invariants (double-spend risk under partition).
- **Alternatives / Trade-Offs:** Geo-sharded home-region Active-Active (EU accounts write in EU, UK accounts write in UK) vs Warm Active-Passive; geo-sharding adds cross-region transfer Sagas.
- **Common Mistakes:** Assuming Active-Active automatically increases availability without accounting for split-brain fencing and cross-region tail latency.
- **Follow-Up:** How do you guarantee zero split-brain writes when failing over from UK South to UK West under DORA?

### Q262: How do you design a credible DORA ICT third-party cloud exit strategy without doubling annual spend?
- **Expected Answer:** Anchor portability on open standards (Delta/Iceberg via UniForm, containerized Python/FastAPI, Terraform/OpenTofu, OpenTelemetry, standard PostgreSQL) and maintain a cold/tested IaC landing-zone blueprint for a secondary cloud.
- **Reasoning:** Running live multi-cloud active-active doubles egress and ops cost; regulators require a **credible, tested** exit plan within contractual transition periods (6–18 months), not permanent dual-cloud waste.
- **Alternatives / Trade-Offs:** Permanent multi-cloud active-active (2x+ cost, lowest-common-denominator services) vs single-primary-cloud with open-format portability (optimal TCO).
- **Common Mistakes:** Coupling core business logic to proprietary stored procedures or non-portable vendor workflow engines.
- **Follow-Up:** Which 3 architectural lock-in traps are hardest to unwind during a forced cloud exit?

### Q263: Defend keeping a Modular Monolith for a 40-engineer banking data platform in front of a CTO pushing for microservices.
- **Expected Answer:** Demonstrate that strict module boundaries, Transactional Outbox, and separate worker scaling deliver independent team flow without distributed transaction latency, version skew, or 20x DevOps tax.
- **Reasoning:** Microservices solve **organizational and scaling** bottlenecks, not code modularity; a messy monolith split over HTTP becomes a slower distributed monolith.
- **Alternatives / Trade-Offs:** Full microservices (higher infra/cognitive overhead) vs Modular Monolith with selective extraction (e.g., extract only real-time Fraud ML and PCI Vault).
- **Common Mistakes:** Letting engineers import internal ORM models across modules, which destroys future extraction options.
- **Follow-Up:** What quantitative metrics tell you a specific module has outgrown the monolith?

### Q264: How do you defend a Python-first data & full-stack platform (FastAPI + Streamlit + Polars + PySpark) against a Java/JVM-only banking architecture board?
- **Expected Answer:** Show that Python unifies API, data engineering, ML/AI, and internal ops UIs while delegating heavy compute to Rust/C++ (Polars, DuckDB, Pydantic v2, Photon) — delivering 2x–3x faster delivery with comparable native throughput.
- **Reasoning:** Modern Python is a high-productivity control plane over native Rust/C++ engines; JVM shines for ultra-low-latency trading (<1ms), not general data platforms and operational banking APIs.
- **Alternatives / Trade-Offs:** Java/Spring + Spark + React (higher polyglot hiring & context-switch cost) vs Python-first + selective React for customer-facing portals.
- **Common Mistakes:** Writing pure-Python row loops instead of vectorized Rust/Arrow engines, giving critics ammunition on CPU performance.
- **Follow-Up:** Where in a bank would you explicitly choose Rust, Go, or Java over Python?

### Q265: How do you structure Model Risk Management (SR 11-7 / EU AI Act) for an enterprise GenAI banking copilot?
- **Expected Answer:** Classify risk tier, freeze pinned model versions, enforce deterministic PII redaction + ACL-grounded retrieval + strict citation verification, keep all actions HITL Maker-Checker, and run automated golden evals in CI.
- **Reasoning:** Probabilistic models cannot hold fiduciary accountability; deterministic guardrails and human sign-off bound model risk to an auditable advisory layer.
- **Alternatives / Trade-Offs:** Autonomous agentic execution (unacceptable regulatory/injection risk) vs deterministic rules for STP + HITL LLM copilot for complex triage.
- **Common Mistakes:** Treating prompt edits as harmless config tweaks instead of versioned, validated model changes.
- **Follow-Up:** How do you detect silent model drift when a hosted LLM provider updates weights behind an alias?

### Q266: How do you reconcile BCBS 239 regulatory reporting rigor with agile daily deployments?
- **Expected Answer:** Automate compliance controls into CI/CD and runtime: versioned data contracts, WAP/Quarantine gates, automated GL-to-subledger reconciliation, Unity Catalog lineage, and bitemporal SCD2.
- **Reasoning:** Manual monthly change-advisory boards slow releases while still allowing human errors; continuous automated evidence satisfies regulators better than quarterly PDF sign-offs.
- **Alternatives / Trade-Offs:** Heavy manual CAB freezes (slow, brittle) vs automated compliance-as-code with canary rollbacks and immutable audit trails.
- **Common Mistakes:** Allowing ad-hoc production notebook edits outside DABs/Git CI.
- **Follow-Up:** How would you prove to a central-bank auditor the exact lineage of a single balance-sheet number from 18 months ago?

### Q267: Design an enterprise-wide FinOps governance model across 12 banking domains spending \$15M/year on cloud & Databricks.
- **Expected Answer:** Implement 100% tag enforcement via policy-as-code, automated daily showback/chargeback from `system.billing.usage` + Azure Cost Exports, unit-economics KPIs (cost per million transactions), and executive monthly FinOps reviews.
- **Reasoning:** Engineers cannot optimize costs they cannot see; tying cloud spend to domain unit economics turns FinOps from a central nag into product-owner accountability.
- **Alternatives / Trade-Offs:** Centralized blanket budget cuts (hurts critical Tier-0 resilience) vs domain-owned unit-cost optimization with automated idle-compute policies.
- **Common Mistakes:** Auto-terminating production streaming clusters or under-provisioning DR capacity to chase vanity cost reductions.
- **Follow-Up:** How do you apportion shared Unity Catalog, networking, and Serverless SQL warehouse costs fairly?

### Q268: When should a bank build an Internal Developer Platform (Paved Roads) vs letting each squad pick its own stack?
- **Expected Answer:** Standardize the 80% undifferentiated compliance/infra layer (OIDC, Terraform, DABs, OTel, `uv`, CI security gates, PII scrubbing) via Paved Roads while allowing domain squads autonomy on business logic and approved engine tiers.
- **Reasoning:** Unconstrained tool sprawl multiplies security audit surface, hiring friction, and on-call burden; overly rigid ivory-tower mandates stall innovation.
- **Alternatives / Trade-Offs:** Total squad anarchy (security/maintenance nightmare) vs oppressive central gatekeeping (shadow IT) vs self-serve Paved Roads.
- **Common Mistakes:** Mandating Paved Roads before making them genuinely faster and easier than rolling your own.
- **Follow-Up:** How do you measure Internal Developer Platform adoption and developer satisfaction?

### Q269: How do you architect a multi-year Mainframe Core-Banking exit without jeopardizing daily retail operations?
- **Expected Answer:** Use a domain-by-domain Strangler Fig facade, real-time mainframe CDC into a modern lakehouse/ledger, and a mandatory 30-day penny-exact Shadow Parity Harness before cutting over each domain.
- **Reasoning:** Big-bang core replacements have a >60% industry failure rate; incremental reversible milestones build executive and regulatory trust.
- **Alternatives / Trade-Offs:** Big-bang cutover (existential risk) vs lift-and-shift COBOL emulation (preserves technical debt) vs Strangler Fig + Shadow Parity.
- **Common Mistakes:** Ignoring subtle legacy quirks (leap-year interest conventions, EBCDIC encoding, EOD batch cutoff timing) until cutover weekend.
- **Follow-Up:** How do you design the rollback plan if a newly cut-over domain discovers a ledger discrepancy on Day 3?

### Q270: How do you decide between single-node vectorized engines (Polars/DuckDB) and distributed Spark/Databricks at enterprise scale?
- **Expected Answer:** Establish clear, documented architectural tiers: `< 100 GB` single-node Polars/DuckDB in containers for low TCO and fast iteration; `> 100 GB` or multi-domain Unity Catalog governance on Databricks Photon/PySpark.
- **Reasoning:** 80% of banking ETL jobs process <50 GB daily; running them on distributed JVM clusters wastes 80%+ of compute spend on cluster spin-up and serialization.
- **Alternatives / Trade-Offs:** Spark-for-everything (high FinOps waste) vs Polars-for-everything (OOM risk on multi-TB joins) vs tiered engine selection over shared Parquet/Delta formats.
- **Common Mistakes:** Choosing engines by resume hype rather than data volume, governance needs, and team skills.
- **Follow-Up:** How do you make graduating a Polars pipeline to PySpark painless when data grows 20x?

### Q271: How do you resolve a deadlock between Data Engineering (wants fast schema iteration) and Risk/Finance (wants rigid zero-break stability)?
- **Expected Answer:** Introduce versioned Data Contracts (`v1`/`v2`), Bronze-to-Silver WAP Quarantine, and dual-version Gold views with explicit deprecation SLAs (e.g., 90 days).
- **Reasoning:** Both teams are optimizing valid goals; versioned contracts decouple producer agility from consumer stability.
- **Alternatives / Trade-Offs:** Blocking all producer changes (stalls product) vs breaking consumers silently (regulatory breach) vs versioned contracts with CI compatibility gates.
- **Common Mistakes:** Relying on Slack announcements instead of automated CI schema-compatibility checks.
- **Follow-Up:** Who owns the migration cost when a v1 Gold regulatory view is retired?

### Q272: Design an enterprise Zero-Trust identity architecture spanning GitHub, Azure, Databricks, Kubernetes, and external payment rails.
- **Expected Answer:** Enforce short-lived cryptographic identity everywhere: GitHub OIDC WIF -> Azure Entra ID -> Managed Identities -> Databricks `run_as` SPs -> K8s Workload Identity -> mTLS to payment rails; zero long-lived static secrets.
- **Reasoning:** Static credentials inevitably leak via logs, laptops, or CI; short-lived federated tokens bound to exact workload claims collapse attacker dwell time to minutes.
- **Alternatives / Trade-Offs:** Vault-rotated static secrets (operational rotation failures) vs keyless OIDC/WIF + Private Link.
- **Common Mistakes:** Leaving 'temporary' break-glass static keys active indefinitely after initial migration.
- **Follow-Up:** How do you authenticate legacy mainframe or third-party SFTP partners that do not support OIDC?

### Q273: How do you balance GDPR Right to Erasure with 7-year statutory financial ledger & AML audit retention?
- **Expected Answer:** Separate PII into a segregated encrypted identity store (or use per-customer crypto-shredding keys in KMS) while keeping financial ledger and AML transaction tables linked solely by opaque surrogate IDs.
- **Reasoning:** Statutory banking retention overrides GDPR erasure for financial records, but unnecessary PII copies scattered across Bronze/Silver/logs violate GDPR data minimization.
- **Alternatives / Trade-Offs:** Running expensive `DELETE` rewrites across 7 years of Delta tables (breaks immutability/audit) vs tokenized surrogate IDs + crypto-shredding.
- **Common Mistakes:** Allowing raw customer names, emails, and IBANs to be copied into 50 downstream analytical tables.
- **Follow-Up:** How do you prove to a GDPR auditor that a crypto-shredded customer is irreversibly unrecoverable?

### Q274: How do you defend against a compromised privileged engineer or DBA (Insider Threat) in a banking data platform?
- **Expected Answer:** Enforce zero standing prod write access (Entra ID PIM), Maker-Checker dual control on financial/prod mutations, WORM immutable audit logs in a separate security-owned subscription, and SIEM behavioral alerts.
- **Reasoning:** Traditional perimeter security assumes insiders are trustworthy; regulated banking requires cryptographic separation of duties even against admins.
- **Alternatives / Trade-Offs:** Trusting senior DBAs with standing `SUPERUSER` (fails SOX/PCI) vs PIM just-in-time elevation + recorded sessions + separate-account WORM logs.
- **Common Mistakes:** Storing audit logs in the same database/subscription where the DBA has `DROP` or `DELETE` permissions.
- **Follow-Up:** What happens if an attacker compromises a CI/CD GitHub Actions workflow instead of a DBA account?

### Q275: How do you architect an enterprise Data Mesh when domains have wildly different engineering maturity?
- **Expected Answer:** Use a tiered maturity model: Tier-1 mature domains self-publish via DABs/contracts; Tier-3 nascent domains co-build with embedded Platform Engineers on strict golden templates until certified.
- **Reasoning:** Forcing immature teams into full Data Mesh autonomy immediately produces ungoverned data swamps and broken SLAs.
- **Alternatives / Trade-Offs:** All-or-nothing Data Mesh rollout (high failure rate) vs permanent central bottleneck vs federated maturity tiers.
- **Common Mistakes:** Decentralizing governance along with execution — governance metadata and security policies must stay federated/centralized in Unity Catalog.
- **Follow-Up:** What certification criteria must a domain meet before owning Tier-0 regulatory Gold tables?

### Q276: How do you handle catastrophic third-party dependency compromise (e.g., malicious PyPI wheel) across 60 Python microservices?
- **Expected Answer:** Route all builds through a private vetted artifact proxy with quarantine delay, maintain real-time CycloneDX SBOM inventory across all deployed digests, and automate emergency rebuild + Cosign re-sign pipelines.
- **Reasoning:** Without SBOMs and locked hashes, determining blast radius during a zero-day takes days instead of seconds.
- **Alternatives / Trade-Offs:** Pulling live from public PyPI in CI (high supply-chain exposure) vs private mirrored registry + `uv.lock` hashes + SBOM index.
- **Common Mistakes:** Relying only on base-image scans while ignoring transitive Python packages inside `.venv`.
- **Follow-Up:** How do you safely verify whether a compromised package executed exfiltration inside a production pod?

### Q277: When should an enterprise bank adopt Apache Iceberg / Delta UniForm over proprietary warehouse storage?
- **Expected Answer:** Adopt open table formats (Delta 3.2+ with UniForm / Iceberg) immediately for all analytical lakehouse tiers so Databricks, DuckDB, Polars, Snowflake, and Trino share one zero-copy storage layer on ADLS Gen2/S3.
- **Reasoning:** Open formats eliminate storage lock-in, avoid costly ETL copies between engines, and directly satisfy DORA cloud/vendor exit mandates.
- **Alternatives / Trade-Offs:** Proprietary warehouse-locked storage (high egress/migration cost) vs open lakehouse table formats.
- **Common Mistakes:** Enabling UniForm without verifying feature compatibility (e.g., Deletion Vectors or Liquid Clustering reader versions).
- **Follow-Up:** How do you govern cross-engine RBAC/masking when both Databricks and DuckDB/Trino read the same open tables?

### Q278: How do you design an enterprise observability architecture that doesn't consume 30% of your cloud bill?
- **Expected Answer:** Standardize on OpenTelemetry, enforce strict low-cardinality metric labels, use tail-based trace sampling (100% of errors/slow traces, 5% of fast 200s), and route verbose debug logs to cheap object-store tiers.
- **Reasoning:** Unbounded metric cardinality and 100% head-based trace ingestion routinely create runaway Datadog/Splunk bills without improving MTTR.
- **Alternatives / Trade-Offs:** 100% raw ingestion into commercial SaaS SIEM/APM (massive cost) vs OTel Collector filtering + tail sampling + tiered retention.
- **Common Mistakes:** Sampling out slow/failing traces via naive 1% head-based sampling, making P1 incidents invisible.
- **Follow-Up:** Which logs must NEVER be sampled out in a regulated bank?

### Q279: How do you structure an Architecture Review Board (ARB) that accelerates teams instead of becoming a 6-week bureaucracy?
- **Expected Answer:** Replace monthly PowerPoint tribunals with lightweight async RFC/ADR PR reviews, auto-approve designs following Paved Roads, and reserve live ARB sessions strictly for novel Tier-0 risk, security, or cross-domain shifts.
- **Reasoning:** Heavy ARBs incentivize teams to hide architectural changes as 'small feature tweaks', increasing hidden risk.
- **Alternatives / Trade-Offs:** Mandatory ARB for every PR (gridlock) vs no review (chaos) vs risk-tiered async ADR governance.
- **Common Mistakes:** Reviewing only happy-path diagrams instead of failure modes, blast radius, and exit criteria.
- **Follow-Up:** What 5 non-negotiable questions should every ARB reviewer ask before approving a Tier-0 banking design?

### Q280: How do you architect real-time vs batch reconciliation when payment rails settle asynchronously on T+0, T+1, and T+2?
- **Expected Answer:** Separate real-time operational matching (continuous streaming/micro-batch flagging missing acks in minutes) from authoritative EOD GL-to-subledger accounting reconciliation with explicit T+1/T+2 timing suspense buckets.
- **Reasoning:** Treating T+1 settlement lag as an immediate P1 error causes alert fatigue, while waiting 3 days to notice a broken feed causes massive exposure.
- **Alternatives / Trade-Offs:** Batch-only EOD recon (too slow for rail outages) vs pure real-time exact match (false-positive storm) vs two-tier operational + accounting recon.
- **Common Mistakes:** Allowing suspense/timing buckets to age indefinitely without automated escalation thresholds.
- **Follow-Up:** How do you prevent a fraudulent insider from hiding unauthorized transfers inside a perpetually rolling suspense account?

### Q281: Defend the choice of PostgreSQL + Read-Only DuckDB Sandbox + Databricks Lakehouse over a single 'one-size-fits-all' database.
- **Expected Answer:** Each workload has incompatible physics: OLTP ledgers need row-level ACID locks (`<5ms`), interactive ops analytics needs isolated columnar scans (`DuckDB`), and enterprise multi-TB risk needs distributed governance (`Databricks`).
- **Reasoning:** Forcing OLTP and multi-TB OLAP onto one engine degrades payment SLOs or explodes licensing costs.
- **Alternatives / Trade-Offs:** HTAP single engine (expensive, noisy-neighbor risk) vs purpose-built 3-tier architecture synced via Outbox/CDC and Parquet.
- **Common Mistakes:** Letting synchronization lag between OLTP and analytical tiers go unmonitored (always display `as_of_utc` watermark).
- **Follow-Up:** At what scale would you replace the DuckDB sandbox with Databricks Serverless SQL?

### Q282: How do you design an enterprise-wide data-classification and tagging taxonomy that engineers actually maintain?
- **Expected Answer:** Keep it to 4 clear tiers (`PUBLIC`, `INTERNAL`, `CONFIDENTIAL`, `RESTRICTED_PII_PCI`), declare tags directly alongside Pydantic/SQL/dbt schemas in Git, and enforce automated CI + Unity Catalog policy propagation.
- **Reasoning:** 15-level spreadsheets rot immediately; code-adjacent 4-tier tags drive automated masking, encryption, and retention policies.
- **Alternatives / Trade-Offs:** Manual governance spreadsheets (always stale) vs schema-as-code tags enforced by Unity Catalog ABAC.
- **Common Mistakes:** Defaulting unclassified columns to `PUBLIC` instead of fail-closed `CONFIDENTIAL`.
- **Follow-Up:** How do you detect newly added PII columns that a developer forgot to tag?

### Q283: How do you manage technical risk when adopting Python 3.13+ Free-Threading (no-GIL) or experimental AI frameworks in a bank?
- **Expected Answer:** Enforce a Technology Radar (`Adopt`, `Trial`, `Assess`, `Hold`): run experimental runtimes/frameworks strictly in non-regulated R&D/staging sandboxes until ecosystem C-extensions, security scanners, and LTS support mature.
- **Reasoning:** Being 12 months early on an immature runtime in a regulated bank trades minor speed gains for catastrophic production stability risk.
- **Alternatives / Trade-Offs:** Bleeding-edge production adoption (outage risk) vs permanent stagnation on EOL Python 3.8 (CVE risk) vs disciplined N-1 LTS adoption.
- **Common Mistakes:** Running EOL Python versions past security-fix dates while simultaneously experimenting with unvetted AI libraries.
- **Follow-Up:** What concrete exit criteria move a technology from `Trial` to `Adopt` on your Radar?

### Q284: How do you design a multi-tenant corporate banking API platform to prevent one mega-client from degrading smaller clients?
- **Expected Answer:** Implement cell-based or tiered bulkheads (dedicated pools/quotas for Tier-1 whales), Redis sliding-window rate limits per tenant, cursor pagination, and async bulk export jobs.
- **Reasoning:** Shared-everything pools let one misbehaving client retry loop cause a platform-wide outage.
- **Alternatives / Trade-Offs:** Dedicated single-tenant cloud stacks for every client (unsustainable ops cost) vs shared control plane with bulkheaded tenant cells.
- **Common Mistakes:** Rate-limiting only by IP address (fails when corporate clients sit behind shared NAT gateways).
- **Follow-Up:** How do you handle fair-share scheduling in shared Kafka topics or Celery queues?

### Q285: How do you architect a bank's disaster recovery plan for a catastrophic ransomware or compromised-admin wipe of the primary cloud subscription?
- **Expected Answer:** Maintain an **air-gapped, immutable backup vault** in a separate cloud tenant/subscription with independent IAM/MFA (no shared root admins), WORM retention locks, and Terraform IaC stored in mirrored Git repos.
- **Reasoning:** Standard same-subscription geo-replication replicates `DELETE` commands instantly; true cyber-resilience requires IAM and tenant isolation.
- **Alternatives / Trade-Offs:** Same-subscription geo-backup (vulnerable to compromised admin) vs isolated cyber-recovery vault + quarterly clean-room restore tests.
- **Common Mistakes:** Storing KMS decryption keys only inside the compromised primary subscription.
- **Follow-Up:** What is your Minimum Viable Bank (MVB) recovery sequence during a full cyber-recovery event?

### Q286: How do you govern Shadow AI (analysts pasting customer CSVs into public ChatGPT/Claude)?
- **Expected Answer:** Combine technical controls (egress DLP/CASB blocking public AI uploads) with a superior internal **Governed AI Copilot** (`ADR-005`) offering PII-redacted, grounded, fast assistance inside the bank's private VNet.
- **Reasoning:** Pure prohibition without a usable internal alternative drives engineers and analysts to workarounds; paved-road internal AI wins adoption safely.
- **Alternatives / Trade-Offs:** Total AI ban (creates shadow IT) vs unguarded API keys (data breach) vs private governed AI gateway + egress DLP.
- **Common Mistakes:** Allowing external AI SaaS vendors to train on bank prompts (always enforce zero-data-retention enterprise agreements).
- **Follow-Up:** How do you measure ROI of an internal Governed AI Copilot to justify its compute spend?

### Q287: How do you design a global payment idempotency architecture across multiple gateways, queues, and ledger shards?
- **Expected Answer:** Require client-generated UUID/ULID `Idempotency-Key` scoped by `(tenant_id, endpoint, key)`, store state machine (`IN_PROGRESS`, `COMPLETED`, `FAILED`) + payload SHA-256 hash in the authoritative ledger DB with unique constraint, and propagate it into Outbox/Kafka/downstream rails.
- **Reasoning:** End-to-end idempotency requires carrying the same deterministic key across every hop; local-only deduplication fails on cross-service retries.
- **Alternatives / Trade-Offs:** Redis-only short-TTL dedup (loses protection on eviction/failover) vs durable DB-backed idempotency + Redis fast-path cache.
- **Common Mistakes:** Returning `200 OK` when a client reuses an `Idempotency-Key` with a DIFFERENT amount (must reject with `409 Conflict`!).
- **Follow-Up:** How long should idempotency records be retained in OLTP before archival?

### Q288: How do you architect cross-domain event schemas so 20 downstream consumers don't break when a core domain evolves?
- **Expected Answer:** Separate private internal DB tables from public versioned **Domain Fact Events** registered in Schema Registry with `FULL` compatibility, avoiding leaking internal ORM structures onto Kafka.
- **Reasoning:** Streaming raw internal CDC tables directly to 20 external teams couples every consumer to internal schema refactors.
- **Alternatives / Trade-Offs:** Direct raw CDC sharing (tight coupling) vs Outbox-published curated Domain Events + Schema Registry contracts.
- **Common Mistakes:** Stuffing 50 unrelated fields into a 'fat event' that changes every sprint.
- **Follow-Up:** When IS raw Debezium CDC appropriate vs curated Outbox domain events?

### Q289: How do you lead a post-incident technical recovery after a SEV-1 financial ledger discrepancy discovered by a regulator?
- **Expected Answer:** Immediately freeze affected posting paths, preserve immutable forensic snapshots, quantify exact dollar/account impact via automated Polars/SQL audit, post Maker-Checker compensating reversals, deliver transparent root-cause facts to regulators, and ship permanent systemic invariants.
- **Reasoning:** Regulators penalize cover-ups and weak controls far harder than transparent, disciplined engineering remediation.
- **Alternatives / Trade-Offs:** Quietly patching rows with ad-hoc SQL (catastrophic audit violation) vs transparent immutable reversals + systemic prevention.
- **Common Mistakes:** Resuming automated postings before proving the root cause is fixed and trial balance nets to `0.00`.
- **Follow-Up:** What systemic guardrails would you mandate in CI and runtime to make that discrepancy class impossible?

### Q290: How do you design an engineering career ladder and technical leadership model for Staff, Principal, and Distinguished Engineers?
- **Expected Answer:** Define scope by blast radius and ambiguity: Senior owns a service/pipeline; Staff owns multi-team architecture & paved roads; Principal sets domain/platform strategy & regulatory alignment; Distinguished shapes enterprise multi-year technical direction and industry standards.
- **Reasoning:** Without clear IC leadership expectations, top architects either become ivory-tower diagram drawers or get pulled into firefighting.
- **Alternatives / Trade-Offs:** Management-only promotion track (loses top technical talent) vs dual IC/Manager ladder anchored on measurable business and resilience outcomes.
- **Common Mistakes:** Promoting Staff engineers purely for writing complex code rather than simplifying systems and multiplying team effectiveness.
- **Follow-Up:** How do you keep Principal and Distinguished engineers hands-on enough to stay grounded in production reality?

### Q291: How do you architect a real-time liquidity and intraday treasury risk platform without overloading core payment systems?
- **Expected Answer:** Stream committed ledger postings via Outbox/Debezium into Kafka -> stateful intraday position aggregator (Flink/Spark/Polars) -> read-only materialized liquidity views with explicit sub-minute freshness watermarks.
- **Reasoning:** Querying live OLTP ledgers directly for intraday liquidity stress tests degrades payment rails during market volatility.
- **Alternatives / Trade-Offs:** OLTP read-replica queries (still risks replication lag/bloat) vs event-driven CQRS liquidity projection.
- **Common Mistakes:** Ignoring pending unsettled outbound wires when calculating available intraday liquidity.
- **Follow-Up:** How do you reconcile intraday streaming liquidity positions back to EOD authoritative GL balances?

### Q292: Evaluate Event Sourcing vs State-Based Storage + Immutable Ledger for a modern digital bank.
- **Expected Answer:** Use **State-Based OLTP + Immutable Double-Entry Ledger + Outbox** for most banking modules; reserve full Event Sourcing strictly for domains where replaying every micro-state transition is core (e.g., complex trade lifecycles).
- **Reasoning:** Full Event Sourcing adds steep snapshotting, event-versioning, and query complexity; an immutable double-entry ledger already gives full financial history with simpler SQL semantics.
- **Alternatives / Trade-Offs:** Full Event Sourcing everywhere (high cognitive/migration tax) vs State + Immutable Ledger + Outbox (pragmatic sweet spot).
- **Common Mistakes:** Confusing an append-only ledger/audit log with full Event Sourcing.
- **Follow-Up:** How do you handle event upcasting when an event-sourced domain schema changes after 3 years?

### Q293: How do you architect a zero-trust, multi-country Open Banking (PSD2/OBIE) API platform in Python?
- **Expected Answer:** Enforce FAPI-compliant OAuth2 + mTLS (QWAC/QSEAL certificates), consent-scoped short-lived tokens, strict BOLA ownership checks, per-TPP rate limits, and immutable consent audit trails.
- **Reasoning:** Open Banking exposes core customer data and payment initiation directly to third-party providers (TPPs) under strict regulatory liability.
- **Alternatives / Trade-Offs:** Standard API keys (non-compliant) vs FAPI mTLS + signed request objects + consent state machine.
- **Common Mistakes:** Failing to revoke data-access tokens immediately when a customer withdraws consent in the mobile app.
- **Follow-Up:** How do you protect core ledger availability when an aggregator TPP polls balances every 60 seconds?

### Q294: How do you design a global schema & semantic layer so Business Intelligence (Power BI), Python Analysts (DuckDB), and Regulators see identical KPI definitions?
- **Expected Answer:** Define canonical metrics once in versioned semantic definitions (Databricks Unity Catalog Metric Views / dbt Semantic Layer) over certified Gold tables, banning duplicated metric math inside local BI workbooks.
- **Reasoning:** Duplicated revenue/NPL/LCR formulas across 40 Power BI reports guarantee conflicting executive numbers.
- **Alternatives / Trade-Offs:** Per-report local DAX/SQL formulas (metric drift) vs centralized governed semantic layer.
- **Common Mistakes:** Allowing analysts to bypass Gold metric views and query raw Bronze tables for executive board packs.
- **Follow-Up:** How do you handle metric definition restatements cleanly when accounting rules change?

### Q295: How do you architect automated Chaos Engineering in a regulated financial institution without causing real customer outages?
- **Expected Answer:** Start in production-mirror staging with automated fault injection (Redis kill, DB failover, 2s downstream latency, packet loss); graduate to tightly scoped, time-boxed production GameDays with instant abort switches and zero customer-fund risk.
- **Reasoning:** Untested resilience patterns (circuit breakers, fallbacks, DR failover) almost always fail during their first real outage.
- **Alternatives / Trade-Offs:** Never testing failures (fragile prod) vs uncontrolled random prod kills (reckless) vs hypothesis-driven GameDays.
- **Common Mistakes:** Running chaos experiments without clear steady-state metrics and automated rollback triggers.
- **Follow-Up:** Which 3 failure modes would you test first on the Banking Data Engineering & Intelligence Platform?

### Q296: How do you design an enterprise data-lineage architecture that spans Python APIs, Kafka, Polars, dbt, Databricks, and Power BI?
- **Expected Answer:** Emit OpenLineage events from Python/Airflow/dbt pipelines into Unity Catalog / Marquez, linking column-level lineage from OLTP source tables through Bronze/Silver/Gold to BI dashboards and regulatory reports.
- **Reasoning:** End-to-end lineage turns 2-week manual impact assessments ('what breaks if we change column X?') into 10-second graph queries.
- **Alternatives / Trade-Offs:** Manual Confluence lineage diagrams (stale on day 2) vs automated OpenLineage + Unity Catalog harvesting.
- **Common Mistakes:** Leaving blind spots at custom Python scripts or Streamlit exports that break the lineage chain.
- **Follow-Up:** How do you enforce lineage completeness as a CI/CD release gate?

### Q297: How do you architect a high-assurance KYC/AML Sanctions Screening pipeline where false negatives are a felony and false positives crush ops?
- **Expected Answer:** Run deterministic exact/fuzzy name + watchlist matching in real time on payment initiation, score contextual risk features via versioned ML challenger/champion models, route uncertain hits to a Maker-Checker compliance queue, and log every match decision immutably.
- **Reasoning:** Sanctions misses carry billion-dollar fines; excessive false positives delay legitimate customer wires and overwhelm compliance analysts.
- **Alternatives / Trade-Offs:** Batch-only overnight screening (violates real-time sanctions holds) vs pure strict string match (misses transliterations) vs layered real-time fuzzy + ML triage.
- **Common Mistakes:** Updating sanctions watchlists asynchronously without verifying atomic list swap and version logging.
- **Follow-Up:** How do you audit which exact OFAC/UK-HMT watchlist version cleared a payment 2 years ago?

### Q298: How do you decide when to replace batch ETL with Streaming / Real-Time Lakehouse ingestion?
- **Expected Answer:** Upgrade from batch to streaming ONLY when business value requires sub-5-minute actionability (fraud blocking, intraday liquidity, real-time customer alerts); keep EOD GL recon and statutory filings on deterministic batch.
- **Reasoning:** Streaming multiplies operational complexity (checkpoints, watermarks, late data, DLQs, compaction) and 24/7 compute cost.
- **Alternatives / Trade-Offs:** Streaming-everything (high cost/fragility) vs batch-everything (misses fraud) vs business-driven latency tiering.
- **Common Mistakes:** Building a complex 24/7 streaming pipeline only to feed a dashboard that executives open once every Monday morning.
- **Follow-Up:** How do you unify streaming and batch logic so business rules aren't coded twice (Kappa vs Lambda)?

### Q299: How do you design an enterprise secrets & cryptographic key lifecycle spanning 5+ years of encrypted backups?
- **Expected Answer:** Use envelope encryption (DEK wrapped by CMK in HSM/Key Vault), never destroy historical CMK versions needed for 7-year archival restore (disable for new encryption only, except intentional GDPR crypto-shredding), and automate rotation drills.
- **Reasoning:** Deleting an old CMK version permanently bricks 5-year-old regulatory backups.
- **Alternatives / Trade-Offs:** Single permanent static key (fails rotation audits) vs versioned KMS envelope encryption with strict deletion protection.
- **Common Mistakes:** Forgetting to grant the DR-region identity `unwrapKey` permissions on the replicated Key Vault.
- **Follow-Up:** How do you prove cryptographic key custody (BYOK/HYOK) to a banking regulator?

### Q300: How do you architect a platform to survive a 10x sudden business acquisition (merging another bank's customers and data)?
- **Expected Answer:** Design multi-entity / multi-brand isolation (`legal_entity_id`, `chart_of_accounts_id`, `currency`), isolate legacy ingested feeds behind canonical Silver adapters, and use horizontal sharding/Liquid Clustering so tables scale seamlessly.
- **Reasoning:** Hardcoding single-currency (`GBP`) or single-entity assumptions turns M&A integration into a multi-year rewrite.
- **Alternatives / Trade-Offs:** Running two completely separate banks forever (duplicated ops) vs canonical multi-entity data model with domain adapters.
- **Common Mistakes:** Assuming account numbers are globally unique across two merged banks without prefixing `legal_entity_id`.
- **Follow-Up:** How do you reconcile two banks' charts of accounts during Day-1 regulatory consolidation?

### Q301: How do you prevent 'micro-batch small-file bankruptcy' in a high-frequency Delta/Iceberg lakehouse?
- **Expected Answer:** Enable Auto Optimize / Optimized Writes, schedule Liquid Clustering + `OPTIMIZE` compaction windows, tune micro-batch trigger intervals (e.g., 1–5 min instead of 1 sec where SLA permits), and monitor file-size histograms.
- **Reasoning:** Writing 1 file every second creates 86,400 files/day, crippling metadata planning and object-store listing latency.
- **Alternatives / Trade-Offs:** Sub-second object-store commits (metadata thrash) vs tuned trigger intervals + automated compaction.
- **Common Mistakes:** Running `OPTIMIZE` concurrently with heavy streaming `MERGE` jobs without isolation/conflict handling.
- **Follow-Up:** How do Deletion Vectors change the compaction cadence on update-heavy Silver tables?

### Q302: How do you architect a secure, self-service Analytics & ML Workbench for 100 quantitative analysts?
- **Expected Answer:** Provide isolated ephemeral containers/Databricks Serverless workspaces with Unity Catalog RLS/masking, read-only Gold/Silver access, private PyPI proxy, no public internet egress, and automated FinOps idle termination.
- **Reasoning:** Giving quants local laptops with raw CSV dumps creates massive data-exfiltration and reproducibility risk.
- **Alternatives / Trade-Offs:** Local laptop CSVs (uncontrolled PII) vs locked-down zero-tool portals (quants revolt) vs governed cloud workbench with rich Python/SQL/Polars tooling.
- **Common Mistakes:** Allowing notebooks in dev to write directly into production schemas.
- **Follow-Up:** How do you promote a quant's validated notebook model into a production DABs pipeline?

### Q303: How do you design a resilient webhook & partner integration hub handling 50 flaky external fintech APIs?
- **Expected Answer:** Isolate each partner behind a dedicated adapter, bulkhead queue, circuit breaker, HMAC signature verifier, idempotency store, and DLQ with partner-specific rate limits and SLA dashboards.
- **Reasoning:** One slow or broken external fintech must never exhaust worker threads or block healthy partners.
- **Alternatives / Trade-Offs:** Synchronous inline calls from payment API to partners (cascading outages) vs async bulkheaded integration hub.
- **Common Mistakes:** Failing to verify webhook HMAC signatures and timestamp windows (exposes spoofed payment callbacks).
- **Follow-Up:** How do you safely replay 50,000 queued partner webhooks after a 2-hour partner outage without DDoSing them?

### Q304: How do you handle regulatory 'Explainability' for automated credit or fraud declines?
- **Expected Answer:** Log exact feature snapshots, model version, deterministic rule triggers, and top SHAP/reason codes alongside every decision in an immutable audit table so customer-facing adverse-action notices are generated accurately.
- **Reasoning:** Regulations (ECOA, GDPR Art. 22, FCA Consumer Duty) require meaningful explanations for automated decisions affecting customers.
- **Alternatives / Trade-Offs:** Opaque black-box deep models with no feature logging (regulatory violation) vs interpretable/SHAP-logged models with deterministic policy guardrails.
- **Common Mistakes:** Computing SHAP explanations lazily months later when feature values have already been overwritten.
- **Follow-Up:** When should a bank prefer an interpretable monotonic Gradient Boosted Tree over a neural network?

### Q305: How do you architect a clean deprecation & decommissioning lifecycle for legacy APIs and data tables?
- **Expected Answer:** Track consumer telemetry (caller IDs, Unity Catalog query history), publish sunset headers (`Deprecation`, `Sunset`) and 90-day notices, run brownout scream tests in staging/canary, and archive final snapshots before deletion.
- **Reasoning:** Zombie APIs and orphan tables accumulate security vulnerabilities, cloud cost, and maintenance drag indefinitely.
- **Alternatives / Trade-Offs:** Never deleting anything (infinite bloat) vs sudden unannounced deletion (breaks regulatory reports) vs telemetry-driven sunsetting.
- **Common Mistakes:** Decommissioning a 'low-traffic' table that is only queried once a year for annual statutory tax filing!
- **Follow-Up:** How do you catch annual/quarterly-only consumers before dropping a legacy Gold table?

### Q306: How do you design a high-integrity financial data API for external auditors and regulators?
- **Expected Answer:** Provide read-only, short-lived OIDC-authenticated endpoints backed by immutable Gold/bitemporal snapshots, SHA-256 export manifests, deterministic cursor pagination, and complete access audit trails.
- **Reasoning:** Emailing ad-hoc Excel files to auditors introduces manual tampering risk and version confusion.
- **Alternatives / Trade-Offs:** Manual CSV email attachments (error-prone) vs reproducible, hash-verified read-only audit API/portal.
- **Common Mistakes:** Exposing live mutable OLTP tables to auditors so re-running the same query 10 minutes later yields different totals.
- **Follow-Up:** How do you guarantee bit-for-bit reproducibility of a downloaded regulatory extract?

### Q307: How do you evaluate and mitigate AI vendor concentration risk under DORA?
- **Expected Answer:** Abstract LLM inference behind an internal **Governed AI Gateway** supporting OpenAI-compatible/standard schemas, keep retrieval/redaction/citation logic in bank-owned Python code, and maintain tested fallback routing to a secondary private model.
- **Reasoning:** Coupling prompts, vector stores, and guardrails tightly to one proprietary AI SaaS vendor creates severe operational concentration risk.
- **Alternatives / Trade-Offs:** Direct SDK calls to one vendor from 20 apps (lock-in) vs centralized bank-owned AI Gateway with pluggable model backends.
- **Common Mistakes:** Assuming switching LLM providers is plug-and-play without re-running golden evaluation suites.
- **Follow-Up:** What latency and quality regressions must your golden eval suite verify before failing over to a backup LLM?

### Q308: How do you architect an enterprise testing strategy that catches banking bugs without a 2-hour flaky CI pipeline?
- **Expected Answer:** Build a fast Test Pyramid: 70% microsecond pure-domain + Hypothesis property tests, 20% real DB/DuckDB/FastAPI integration & contract tests, 10% nightly E2E + chaos/load tests; quarantine flaky tests immediately.
- **Reasoning:** Slow, flaky CI pipelines cause developers to batch huge risky PRs and ignore red builds.
- **Alternatives / Trade-Offs:** 100% browser E2E tests (slow, brittle) vs 100% mocked unit tests (misses real SQL/schema bugs) vs balanced Test Pyramid.
- **Common Mistakes:** Ignoring flaky tests instead of fixing or quarantining them within 24 hours.
- **Follow-Up:** Which 5 financial invariants must run on EVERY pull request in under 30 seconds?

### Q309: How do you design a global error-handling and incident taxonomy across APIs, workers, and data pipelines?
- **Expected Answer:** Standardize error classes (`ValidationError` 422, `AuthError` 401/403, `ConflictError` 409, `TransientUpstreamError` 503, `InvariantViolationError` 500/SEV-1) with RFC 7807 payloads, correlation IDs, and direct links to numbered runbooks (`RB-01`–`RB-50`).
- **Reasoning:** Consistent taxonomy lets clients know exactly what is safely retryable and lets on-call jump straight to the right runbook.
- **Alternatives / Trade-Offs:** Returning generic `500 Internal Server Error` for everything (forces blind client retries and slow triage) vs structured RFC 7807 taxonomy.
- **Common Mistakes:** Retrying deterministic `422` validation errors or leaking internal SQL table names in `500` responses.
- **Follow-Up:** How do you prevent a client from misinterpreting an ambiguous `504` payment timeout as a safe `400` failure?

### Q310: How do you architect a sustainable on-call and SRE operating model for a 24/7 banking data platform?
- **Expected Answer:** Tie paging strictly to user/regulatory SLO burn rates, enforce automated self-healing/DLQ/WAP gates, maintain executable runbooks (`RB-01`–`RB-50`), cap toil at `< 50%` SRE time, and track alert-to-action ratios weekly.
- **Reasoning:** Noisy on-call rotations burn out senior engineers and cause alert blindness during real SEV-1 incidents.
- **Alternatives / Trade-Offs:** Paging on every transient job retry (burnout) vs no on-call (missed SLAs) vs SLO-driven paging with blameless postmortems.
- **Common Mistakes:** Treating SRE as a dumping ground for unmaintainable pipelines built by feature teams.
- **Follow-Up:** What operational readiness bar must a new pipeline pass before the SRE rotation accepts on-call ownership?

### Q311: How do you design a multi-currency rounding & FX PnL attribution engine that satisfies external financial auditors?
- **Expected Answer:** Record exact `Decimal` transaction amounts, FX quotes (`6–8 dp`), rounded settlement amounts (`ROUND_HALF_EVEN`), and explicitly post residual rounding pennies to a dedicated `FX_ROUNDING_SUSPENSE` GL account so every journal nets to `0.00`.
- **Reasoning:** Rounding pennies don't vanish — unattributed rounding drift accumulates into unexplained GL breaks.
- **Alternatives / Trade-Offs:** Discarding sub-cent remainders (unbalanced GL) vs explicit rounding-suspense double-entry leg.
- **Common Mistakes:** Using different rounding modes between the payment engine and the EOD reporting warehouse.
- **Follow-Up:** How do you detect if rounding suspense variance is growing asymmetrically (indicating bias or a bug)?

### Q312: How do you balance local developer productivity (`make demo` offline in 30s) with enterprise cloud parity (Azure + Databricks + K8s)?
- **Expected Answer:** Use `Protocol` adapters so local dev runs SQLite/Postgres + DuckDB + Polars + mock OIDC seamlessly via `uv` and `compose.yml`, while production swaps only adapter config (Azure Postgres, ADLS/Delta, Entra ID) with identical domain code.
- **Reasoning:** Requiring a live cloud VPN and 10-minute Databricks cluster spin-up to test a 5-line ledger fix destroys developer velocity.
- **Alternatives / Trade-Offs:** Cloud-only dev (slow, expensive) vs divergent local mocks (parity bugs) vs Hexagonal adapters + integration tests in staging.
- **Common Mistakes:** Letting SQLite-specific syntax leak into queries that fail on PostgreSQL (test against real Postgres in CI!).
- **Follow-Up:** Which production behaviors cannot be faithfully tested locally and require a staging cloud environment?

### Q313: How do you design an enterprise data-sharing architecture with external regulators, credit bureaus, and partners?
- **Expected Answer:** Use **Delta Sharing** (open protocol) or encrypted time-boxed Azure Storage SAS/Private Link drops with SHA-256 manifests, schema contracts, automated PII minimization, and recipient-scoped audit logs.
- **Reasoning:** Eliminates brittle SFTP scripts, unencrypted email drops, and duplicated ETL extracts while maintaining cryptographic governance.
- **Alternatives / Trade-Offs:** Legacy SFTP cron scripts (fragile, poor lineage) vs governed Delta Sharing / API-mediated exports.
- **Common Mistakes:** Sharing entire internal tables instead of purpose-built, column-minimized Gold views.
- **Follow-Up:** How do you revoke an external partner's access instantaneously upon contract termination?

### Q314: How do you lead a high-stakes technical trade-off between Security (wants 100% air-gap) and Product (wants rapid feature launch)?
- **Expected Answer:** Quantify concrete threat scenarios via STRIDE, identify compensating controls (Zero Trust OIDC, Private Link, tokenization, canary kill-switches) that reduce residual risk to acceptable appetite, and document explicit sign-off in an ADR.
- **Reasoning:** Security and Product share the same goal — sustainable trusted business growth; framing risk quantitatively breaks binary stalemates.
- **Alternatives / Trade-Offs:** Bypassing security (catastrophic breach) vs blocking product indefinitely (business failure) vs risk-quantified compensating controls.
- **Common Mistakes:** Accepting temporary security waivers without hard expiration dates and tracking tickets.
- **Follow-Up:** When must a Distinguished Architect say an unconditional 'No' to a launch?

### Q315: How do you architect a real-time customer notification & dispute engine that never spams customers during a downstream outage?
- **Expected Answer:** Route notifications through Transactional Outbox -> Kafka -> deduplicated notification service with per-customer rate limits, TTL expiry (don't send a 6-hour-old OTP!), and template versioning.
- **Reasoning:** Replaying a 4-hour backlog of stale alerts without TTL checks confuses customers and floods call centers.
- **Alternatives / Trade-Offs:** Synchronous inline SMS/email calls inside payment TX (causes payment timeouts) vs Outbox + TTL-bounded async dispatcher.
- **Common Mistakes:** Retrying expired OTPs or sending duplicate 'Payment Declined' alerts on at-least-once consumer redelivery.
- **Follow-Up:** How do you guarantee a customer receives at most one notification per `event_id`?

### Q316: How do you evaluate the architectural health of a newly inherited 5-year-old Python data platform in your first 30 days?
- **Expected Answer:** Audit 6 vital signs: (1) Financial/data correctness & recon breaks, (2) Security/secrets/IAM posture, (3) CI/CD test speed & deployment frequency, (4) On-call pain & top recurring incidents, (5) Cloud FinOps top-10 cost drivers, (6) Team bottlenecks.
- **Reasoning:** Data-driven triage prevents proposing vanity rewrites while ignoring silent ledger drift or leaked static credentials.
- **Alternatives / Trade-Offs:** Immediate 'rewrite from scratch' proposal (usually fails) vs targeted risk-first stabilization roadmap.
- **Common Mistakes:** Making architectural mandates before talking to on-call engineers, DBAs, and finance ops.
- **Follow-Up:** What are your top 3 quick wins in Days 31–60 to build organizational momentum?

### Q317: How do you design an enterprise Python monorepo vs polyrepo strategy for 15 teams?
- **Expected Answer:** Use a **domain-scoped polyrepo** (or well-tooled modular monorepo with strict CODEOWNERS and path-filtered CI) sharing a small versioned internal core SDK (`banking-core-contracts`, `banking-observability`) via private artifact feed.
- **Reasoning:** Uncurated monorepos choke CI and couple releases; unchecked polyrepos duplicate boilerplate and diverge on security standards.
- **Alternatives / Trade-Offs:** One giant uncached monorepo (slow CI) vs 100 copy-pasted polyrepos (drift) vs golden-template polyrepos + shared versioned core libs.
- **Common Mistakes:** Sharing mutable ORM models in a common library, which couples every service's database deployment together.
- **Follow-Up:** What belongs in a shared internal Python package vs copied in each service?

### Q318: How do you ensure long-term maintainability of a massive technical handbook & reference platform like `moderndataengineer` + `data-engineering-handbook`?
- **Expected Answer:** Enforce single-source-of-truth JSON catalogs, automated static validators (AST, Markdown links, Mermaid safety, secret scans), verified inventory generators (`generate_inventory.py`), reusable repository skills (`skills/`), and strict CI gates.
- **Reasoning:** Documentation and reference code rot rapidly unless verified automatically on every commit.
- **Alternatives / Trade-Offs:** Manual periodic doc audits (always behind) vs CI-enforced living documentation and executable tests.
- **Common Mistakes:** Allowing fabricated inventory counts, broken relative links, or duplicated binary asset directories to creep in.
- **Follow-Up:** How do you onboard new contributors so they follow all invariants on their very first PR?

### Q319: How do you design an ethical, compliant AI strategy for customer-facing vs internal banking operations?
- **Expected Answer:** Sequence adoption by risk: start with internal HITL copilots (recon triage, runbook search, code/DQ explanation) with strict PII redaction and MRM evals; gate customer-facing AI behind legal/FCA Consumer Duty sign-off, deterministic policy rails, and instant human escalation.
- **Reasoning:** Internal HITL workflows deliver immediate 50%+ productivity ROI with bounded blast radius while building organizational MRM muscle.
- **Alternatives / Trade-Offs:** Launching unguarded customer-facing financial advice chatbots first (high liability) vs risk-tiered internal-first rollout.
- **Common Mistakes:** Underestimating the ongoing cost of continuous red-teaming, eval maintenance, and model lifecycle management.
- **Follow-Up:** What KPIs prove an internal AI platform is delivering real operational value rather than novelty?

### Q320: What is the single most important principle a Distinguished Architect upholds in regulated financial systems?
- **Expected Answer:** **Verifiable invariants over optimistic assumptions** — every monetary balance, security boundary, failover SLA, and AI guardrail must be continuously proven by automated tests, reconciliation, and rehearsed failure drills.
- **Reasoning:** Complex distributed systems inevitably fail in novel ways; only explicit, continuously verified invariants protect customer funds and institutional trust.
- **Alternatives / Trade-Offs:** Heroic firefighting culture (unsustainable) vs invariant-driven engineering and paved-road automation.
- **Common Mistakes:** Confusing slide-deck architecture completeness with runtime operational truth.
- **Follow-Up:** Give one concrete example where verifying an invariant caught a silent production issue before customers noticed.
