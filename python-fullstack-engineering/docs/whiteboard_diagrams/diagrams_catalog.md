# 32 Architecture Diagrams Catalog (`DIA-01` – `DIA-32`)

> Mermaid-safe architecture diagrams for the **Python Full-Stack Data Engineering & Banking Platform**, paired with canonical `.webp` visual whiteboards from [`../../../assets/whiteboards/README.md`](../../../assets/whiteboards/README.md).

---

## DIA-01: Unified Banking Data Platform C4 Context
```mermaid
flowchart LR
    OPS["Banking Ops & Risk Analysts"] -->|"HTTPS / Entra ID"| UI["Streamlit Control Centre"]
    EXT["Payment Gateways & Core Feeds"] -->|"mTLS / Webhook"| API["FastAPI Modular Monolith"]
    UI -->|"Authenticated HTTPX"| API
    API -->|"ACID SQL"| OLTP["PostgreSQL / SQLite OLTP Ledger"]
    API -->|"Outbox Events"| KFK["Kafka / Event Hubs"]
    KFK -->|"Bronze-Silver-Gold"| LH["Databricks Lakehouse & DuckDB Sandbox"]
    LH -->|"BCBS 239 Reports"| REG["Regulatory & Audit Exports"]
```
- **Related Canonical Whiteboard:** [`banking_risk_alm_bcbs239_architecture.webp`](../../../assets/whiteboards/banking_risk_alm_bcbs239_architecture.webp)

---

## DIA-02: Modular Monolith Domain Boundaries
```mermaid
flowchart TD
    subgraph API_LAYER["FastAPI Presentation & Auth Layer"]
        R1["Transfers Router"]
        R2["Recon Router"]
        R3["Analytics Router"]
        R4["Governance Router"]
    end
    subgraph DOMAINS["Strictly Bounded Domain Modules"]
        D1["Ledger & Double-Entry"]
        D2["Payments & FX"]
        D3["Reconciliation Engine"]
        D4["Fraud & AML Scoring"]
        D5["Maker-Checker & Audit"]
    end
    R1 --> D2
    D2 -->|"Public Service Interface"| D1
    D2 -->|"Outbox Event"| D4
    R2 --> D3
    D3 -->|"Read-Only DTO"| D1
    R4 --> D5
```
- **Related ADR:** [ADR-002: Modular Monolith First](../adr/ADR-002-modular-monolith-first.md)

---

## DIA-03: CPython GIL, Asyncio Event Loop & Worker Offloading
```mermaid
flowchart LR
    REQ["Concurrent ASGI Requests"] --> LOOP["Single-Threaded Asyncio Event Loop"]
    LOOP -->|"Non-Blocking I/O"| HTTP["HTTPX AsyncClient / asyncpg"]
    LOOP -->|"Sync Blocking I/O"| TP["Bounded ThreadPoolExecutor"]
    LOOP -->|"CPU-Bound Polars / Crypto"| PP["ProcessPoolExecutor / Rust Extension"]
    HTTP --> RES["Low-Latency JSON Response"]
    TP --> RES
    PP --> RES
```

---

## DIA-04: FastAPI Request, Middleware & Dependency Lifecycle
```mermaid
sequenceDiagram
    participant C as Client
    participant MW as ASGI Middleware
    participant AUTH as OIDC / RBAC Dep
    participant VAL as Pydantic v2 Schema
    participant SVC as Domain Service
    participant DB as SQLAlchemy Session
    C->>MW: POST /v1/transfers with Idempotency-Key
    MW->>MW: Attach X-Correlation-ID and OTel span
    MW->>AUTH: Verify JWT signature and scopes
    AUTH->>VAL: Parse Decimal strings with extra forbid
    VAL->>SVC: Execute transfer with idempotency check
    SVC->>DB: Begin TX, lock accounts in PK order, commit
    DB-->>C: 201 Created with audit receipt
```

---

## DIA-05: Streamlit Control Centre & API-First Separation
```mermaid
flowchart LR
    USER["Internal Analyst Browser"] -->|"WebSocket"| ST["Streamlit App Container"]
    ST -->|"Session State + Cache TTL"| CLIENT["Typed HTTPX API Client"]
    CLIENT -->|"Bearer JWT + Correlation ID"| API["FastAPI Backend"]
    API -->|"RBAC + Maker-Checker"| SVC["Domain Services"]
    SVC --> DB["OLTP Ledger & Audit DB"]
    SVC --> DDB["Read-Only DuckDB Sandbox"]
```
- **Related ADR:** [ADR-001: Frontend Framework Selection](../adr/ADR-001-frontend-framework-selection.md)

---

## DIA-06: Pydantic v2 Strict Financial Contract Pipeline
```mermaid
flowchart LR
    RAW["Untrusted JSON Payload"] --> P1["Strict Schema (extra forbid)"]
    P1 -->|"String to Decimal"| P2["ISO 4217 Scale & ROUND_HALF_EVEN"]
    P2 -->|"UTC Awareness Check"| P3["Separate business_date & processed_at"]
    P3 -->|"Pass"| DOMAIN["Frozen Domain Command DTO"]
    P1 -->|"Fail"| ERR["RFC 7807 422 Problem Details"]
    P2 -->|"Fail"| ERR
```

---

## DIA-07: Immutable Double-Entry Financial Ledger
```mermaid
flowchart TD
    CMD["Transfer Command (100.00 USD)"] --> IDEM{"Idempotency Key Exists?"}
    IDEM -->|"Yes"| REPLAY["Return Stored Receipt"]
    IDEM -->|"No"| JRN["Create Journal Batch"]
    JRN --> DR["Debit Leg: Source Account (-100.00)"]
    JRN --> CR["Credit Leg: Target Account (+100.00)"]
    DR --> CHK{"SUM(Debit) == SUM(Credit)?"}
    CR --> CHK
    CHK -->|"Yes"| COMMIT["Atomic Commit + Outbox Row"]
    CHK -->|"No"| ROLL["Rollback & Alert P1"]
```
- **Related ADR:** [ADR-003: Decimal Financial Ledger](../adr/ADR-003-decimal-financial-ledger.md)

---

## DIA-08: Idempotent Payment Execution & Replay Safety
```mermaid
sequenceDiagram
    participant CL as Payment Client
    participant API as FastAPI Gateway
    participant DB as Ledger Database
    CL->>API: POST /payments (Key K1, Payload Hash H1)
    API->>DB: INSERT idempotency_records (K1, H1, IN_PROGRESS)
    DB-->>API: Unique Constraint OK
    API->>DB: Post Double-Entry Ledger + Store Response R1
    API-->>CL: 201 Created (R1)
    Note over CL,API: Network timeout triggers client retry with Key K1
    CL->>API: Retry POST /payments (Key K1, Hash H1)
    API->>DB: Lookup K1 - Found COMPLETED with Hash H1
    API-->>CL: 200 OK (Replayed R1, zero duplicate posting)
```

---

## DIA-09: Transactional Outbox & Reliable Event Relay
```mermaid
flowchart LR
    SVC["Payment Service"] -->|"Single ACID TX"| DB["OLTP Postgres"]
    subgraph DB_TABLES["Atomic Commit"]
        T1["ledger_entries"]
        T2["outbox_events (PENDING)"]
    end
    DB --> T1
    DB --> T2
    RELAY["Outbox Poller / Debezium CDC"] -->|"Read PENDING"| T2
    RELAY -->|"Publish with Event ID"| KFK["Kafka Topic"]
    KFK -->|"Idempotent Consumer"| CONS["Fraud / Recon / Analytics"]
```
- **Related Canonical Whiteboard:** [`cdc_debezium_lakehouse_pipeline.webp`](../../../assets/whiteboards/cdc_debezium_lakehouse_pipeline.webp)

---

## DIA-10: Cross-Border FX Settlement Saga with Compensation
```mermaid
stateDiagram-v2
    [*] --> ReserveSourceFunds
    ReserveSourceFunds --> LockFXQuote : Reserved
    ReserveSourceFunds --> Failed : InsufficientFunds
    LockFXQuote --> CreditBeneficiary : QuoteLocked
    LockFXQuote --> CompensateReleaseFunds : QuoteExpired
    CreditBeneficiary --> Settled : BeneficiaryCredited
    CreditBeneficiary --> CompensateReleaseFunds : DownstreamTimeout
    CompensateReleaseFunds --> Reversed : ReversalJournalPosted
    Settled --> [*]
    Reversed --> [*]
    Failed --> [*]
```
- **Related Canonical Whiteboard:** [`distributed_systems_resilience_architecture.webp`](../../../assets/whiteboards/distributed_systems_resilience_architecture.webp)

---

## DIA-11: Deterministic Lock Ordering for Deadlock Prevention
```mermaid
flowchart TD
    T1["Transfer A to B"] --> SORT1["Sort Account IDs: (A, B)"]
    T2["Transfer B to A"] --> SORT2["Sort Account IDs: (A, B)"]
    SORT1 --> L1["SELECT FOR UPDATE A then B"]
    SORT2 --> L2["Wait on A, then lock B"]
    L1 --> COMMIT1["Commit T1 & Release Locks"]
    COMMIT1 --> L2
    L2 --> COMMIT2["Commit T2 (Zero Deadlock)"]
```
- **Related Canonical Whiteboard:** [`lakehouse_acid_concurrency.webp`](../../../assets/whiteboards/lakehouse_acid_concurrency.webp)

---

## DIA-12: Read-Only DuckDB Analytics Sandbox Architecture
```mermaid
flowchart LR
    OLTP["OLTP Ledger DB"] -->|"Async Export + PII Mask"| PARQ["Curated Silver/Gold Parquet"]
    USER["Analyst SQL Query"] --> AST["SQL AST Allowlist (SELECT Only)"]
    AST -->|"Rejected"| DENY["403 Forbidden + Audit Log"]
    AST -->|"Allowed"| DDB["DuckDB In-Memory (512MB, 2 Threads, No External Access)"]
    PARQ -->|"Pre-Registered Views"| DDB
    DDB -->|"Capped 1000 Rows"| RES["JSON / Arrow Result + Watermark"]
```
- **Related ADR:** [ADR-004: Read-Only DuckDB Sandbox](../adr/ADR-004-readonly-duckdb-analytics-sandbox.md)

---

## DIA-13: Polars, Apache Arrow & Zero-Copy Columnar Execution
```mermaid
flowchart LR
    FILES["Partitioned Parquet Files"] -->|"Predicate & Projection Pushdown"| SCAN["Polars LazyFrame (scan_parquet)"]
    SCAN -->|"Rust Multi-Threaded Engine"| ARROW["Apache Arrow Columnar Memory"]
    ARROW -->|"Zero-Copy PyCapsule"| DDB["DuckDB SQL / PyArrow"]
    ARROW -->|"Streaming Sink"| OUT["Gold Parquet / Delta Table"]
```
- **Related Canonical Whiteboard:** [`python_arrow_polars_architecture.webp`](../../../assets/whiteboards/python_arrow_polars_architecture.webp)

---

## DIA-14: Medallion Lakehouse with Write-Audit-Publish (WAP) & Quarantine
```mermaid
flowchart LR
    SRC["Raw Banking Feeds"] --> BRZ["Bronze (Append-Only Raw)"]
    BRZ --> STAGE["Silver Staging Branch"]
    STAGE --> DQ{"Data Quality & Contract Gate"}
    DQ -->|"Valid Rows"| SLV["Silver (Conformed, Deduplicated)"]
    DQ -->|"Invalid Rows"| QUAR["Quarantine Table + Alert"]
    SLV --> GLD["Gold (BCBS 239 Aggregates & Recon Views)"]
```
- **Related Canonical Whiteboards:** [`databricks_medallion_architecture.webp`](../../../assets/whiteboards/databricks_medallion_architecture.webp) · [`data_quality_wap_quarantine_architecture.webp`](../../../assets/whiteboards/data_quality_wap_quarantine_architecture.webp)

---

## DIA-15: CDC Debezium to Lakehouse Merge Pipeline
```mermaid
flowchart LR
    PG["PostgreSQL WAL (Logical Replication)"] --> DEB["Debezium Connector"]
    DEB --> KFK["Kafka CDC Topics (Compacted)"]
    KFK -->|"Structured Streaming / Polars"| BRZ["Bronze Change Log"]
    BRZ -->|"Delta MERGE + Sequence Ordering"| SLV["Silver Current & SCD2 Tables"]
```
- **Related Canonical Whiteboard:** [`cdc_debezium_lakehouse_pipeline.webp`](../../../assets/whiteboards/cdc_debezium_lakehouse_pipeline.webp)

---

## DIA-16: Real-Time Card Fraud Scoring & DLQ Recovery
```mermaid
flowchart LR
    CARD["Card Auth Events"] --> KFK["Kafka Partitions (Key: account_id)"]
    KFK --> ENG["Stateful Fraud Scoring Engine"]
    ENG -->|"Velocity & Geo Rules"| SCORE{"Risk Score Threshold"}
    SCORE -->|"High Risk"| HOLD["Block & Alert Case Queue"]
    SCORE -->|"Normal"| APPROVE["Approve Event"]
    ENG -->|"Poison Pill / Schema Error"| DLQ["Dead-Letter Queue + Replay Tool"]
```
- **Related Canonical Whiteboards:** [`kafka_event_streaming_pipeline.webp`](../../../assets/whiteboards/kafka_event_streaming_pipeline.webp) · [`streaming_dlq_recovery_flow_architecture.webp`](../../../assets/whiteboards/streaming_dlq_recovery_flow_architecture.webp)

---

## DIA-17: Bitemporal SCD Type 2 Regulatory Lineage
```mermaid
flowchart TD
    EVT["Account Status Change Event"] --> VAL["Valid Time (business_date)"]
    EVT --> SYS["System Time (recorded_at_utc)"]
    VAL --> SCD["SCD2 Dimension Row (valid_from, valid_to, is_current)"]
    SYS --> SCD
    SCD --> Q1["As-Of Query: What was true on Date T?"]
    SCD --> Q2["As-Known Query: What did we know on Audit Date A?"]
```
- **Related Canonical Whiteboard:** [`scd_types_lakehouse.webp`](../../../assets/whiteboards/scd_types_lakehouse.webp)

---

## DIA-18: Automated GL-to-Subledger Reconciliation Engine
```mermaid
flowchart LR
    SUB["Subledger Postings (Polars)"] --> NORM["Normalize Currency & Decimal Scale"]
    GL["General Ledger Extract"] --> NORM
    NORM --> JOIN["Full Outer Join on Journal + Business Date"]
    JOIN -->|"Delta == 0.00"| MATCH["Matched & Signed Off"]
    JOIN -->|"Delta != 0.00"| BREAK["Break Queue + Root Cause Triage"]
    BREAK -->|"Maker-Checker"| ADJ["Compensating Adjustment Journal"]
```

---

## DIA-19: Azure Zero-Trust Landing Zone & Private Networking
```mermaid
flowchart TD
    INTERNET["External Users"] -->|"WAF + TLS 1.3"| AFD["Azure Front Door / App Gateway"]
    subgraph VNET["Private Azure VNet (No Public IPs)"]
        ACA["Azure Container Apps (FastAPI + Streamlit)"]
        PE1["Private Endpoint: PostgreSQL Flexible"]
        PE2["Private Endpoint: ADLS Gen2"]
        PE3["Private Endpoint: Key Vault"]
        PE4["Private Endpoint: Databricks Workspace"]
    end
    AFD --> ACA
    ACA --> PE1
    ACA --> PE2
    ACA --> PE3
    ACA --> PE4
```
- **Related Canonical Whiteboard:** [`adf_hybrid_architecture.webp`](../../../assets/whiteboards/adf_hybrid_architecture.webp)

---

## DIA-20: Databricks Unity Catalog & Asset Bundles (DABs) Promotion
```mermaid
flowchart LR
    GIT["Git PR (databricks.yml)"] -->|"OIDC + CI Tests"| DEV["Dev Target (dev_catalog)"]
    DEV -->|"Automated DQ & Integration"| STG["Staging Target (stg_catalog)"]
    STG -->|"Change Approval + Run-As SP"| PRD["Prod Target (prod_catalog)"]
    UC["Unity Catalog (Lineage, ABAC, Masking)"] -.->|"Governs All"| DEV
    UC -.->|"Governs All"| STG
    UC -.->|"Governs All"| PRD
```
- **Related Canonical Whiteboards:** [`unity_catalog_architecture.webp`](../../../assets/whiteboards/unity_catalog_architecture.webp) · [`databricks_dabs_devops_pipeline.webp`](../../../assets/whiteboards/databricks_dabs_devops_pipeline.webp)

---

## DIA-21: Orchestration & Idempotent Backfill Lifecycle
```mermaid
flowchart LR
    TRIG["Scheduled / Manual Backfill (Date Range)"] --> PART["Partitioned Asset DAG (Airflow / Dagster)"]
    PART -->|"Dynamic Date Partition"| RUN["Idempotent Overwrite (replaceWhere business_date)"]
    RUN --> GATE["Automated Row-Count & Reconciliation Gate"]
    GATE -->|"Pass"| PUB["Promote Partition & Update Watermark"]
    GATE -->|"Fail"| ROLL["Halt Downstream & Page On-Call"]
```
- **Related Canonical Whiteboards:** [`apache_airflow_architecture.webp`](../../../assets/whiteboards/apache_airflow_architecture.webp) · [`orchestration_backfill_lifecycle_architecture.webp`](../../../assets/whiteboards/orchestration_backfill_lifecycle_architecture.webp)

---

## DIA-22: Kubernetes Production Topology & Horizontal Autoscaling
```mermaid
flowchart TD
    ING["Ingress Controller (mTLS)"] --> SVC["K8s ClusterIP Service"]
    SVC --> P1["FastAPI Pod 1 (Non-Root, Read-Only FS)"]
    SVC --> P2["FastAPI Pod 2 (Non-Root, Read-Only FS)"]
    HPA["HorizontalPodAutoscaler (CPU & Request Queue)"] -.->|"Scale 2 to 20"| P1
    HPA -.->|"Scale 2 to 20"| P2
    PDB["PodDisruptionBudget (minAvailable 1)"] -.-> P1
    NP["NetworkPolicy (Deny-All Default)"] -.-> P1
```

---

## DIA-23: Enterprise DevSecOps CI/CD & Supply-Chain Pipeline
```mermaid
flowchart LR
    PR["Pull Request"] --> LINT["Ruff + Mypy + Pytest"]
    LINT --> SAST["Bandit + Semgrep SAST"]
    SAST --> SCA["pip-audit + Trivy Container Scan"]
    SCA --> SBOM["CycloneDX SBOM + Cosign Image Sign"]
    SBOM -->|"All Gates Green"| DEPLOY["Canary Rollout + Auto-Rollback"]
```
- **Related Canonical Whiteboard:** [`enterprise_devsecops_scanner_pipeline.webp`](../../../assets/whiteboards/enterprise_devsecops_scanner_pipeline.webp)

---

## DIA-24: Secret Scanning & Keyless Defense-in-Depth
```mermaid
flowchart LR
    DEV["Local Pre-Commit (Gitleaks)"] --> PR["GitHub Actions Secret Scan"]
    PR --> PUSH["Push Protection Block"]
    PUSH --> RT["Runtime: Managed Identity + Key Vault"]
    RT --> LOG["Log Scrubber (PAN, IBAN, JWT Redaction)"]
```
- **Related Canonical Whiteboard:** [`secret_scanning_defense_in_depth.webp`](../../../assets/whiteboards/secret_scanning_defense_in_depth.webp)

---

## DIA-25: Zero-Trust Identity, OIDC Federation & Short-Lived Tokens
```mermaid
sequenceDiagram
    participant WORK as Workload / CI Runner
    participant IDP as Entra ID / GitHub OIDC
    participant STS as Cloud STS / Key Vault
    participant RES as ADLS Gen2 / Databricks
    WORK->>IDP: Request signed OIDC JWT (aud, sub, branch)
    IDP-->>WORK: Short-lived OIDC Token (5 min TTL)
    WORK->>STS: Exchange OIDC Token via Federated Credential
    STS-->>WORK: Scoped Access Token (No Static Secret Stored)
    WORK->>RES: Authorized API Call over Private Link
```
- **Related Canonical Whiteboard:** [`zero_trust_lakehouse_security_architecture.webp`](../../../assets/whiteboards/zero_trust_lakehouse_security_architecture.webp)

---

## DIA-26: Maker-Checker Dual-Control State Machine
```mermaid
stateDiagram-v2
    [*] --> Draft : Maker creates request
    Draft --> PendingApproval : Maker submits (creator_id locked)
    PendingApproval --> Approved : Checker approves (approver_id != creator_id)
    PendingApproval --> Rejected : Checker rejects with reason
    PendingApproval --> Expired : SLA TTL elapsed
    Approved --> Executed : Idempotent execution + Audit Event
    Executed --> [*]
    Rejected --> [*]
    Expired --> [*]
```

---

## DIA-27: RBAC, Row-Level Security & Dynamic Column Masking
```mermaid
flowchart LR
    Q["Authenticated Query (Role + Region Claim)"] --> POL["Policy Decision Point (FastAPI / Unity Catalog)"]
    POL --> RLS["Row Filter (region == user.region)"]
    POL --> MASK["Column Mask (PAN Masked to ****-1234)"]
    RLS --> RES["Least-Privilege Result Set"]
    MASK --> RES
    POL --> AUD["Immutable Access Audit Log"]
```
- **Related Canonical Whiteboard:** [`lakehouse_access_masking_lifecycle_architecture.webp`](../../../assets/whiteboards/lakehouse_access_masking_lifecycle_architecture.webp)

---

## DIA-28: OpenTelemetry Observability & SLO Burn-Rate Alerting
```mermaid
flowchart LR
    APP["FastAPI + Workers + Polars"] -->|"OTLP gRPC"| COL["OTel Collector"]
    COL -->|"Traces"| TR["Tempo / Application Insights"]
    COL -->|"Metrics"| MET["Prometheus / Azure Monitor"]
    COL -->|"Structured JSON Logs"| LOG["Loki / Log Analytics"]
    MET --> SLO["Multi-Window Error Budget Burn Alerts"]
    SLO -->|"Fast Burn (2% in 1h)"| PAGE["PagerDuty P1 On-Call"]
```

---

## DIA-29: Multi-Region Active-Passive BCDR Failover (DORA)
```mermaid
flowchart LR
    GLB["Global Traffic Manager (Health Probes)"] -->|"Active 100%"| REG1["Primary Region (UK South)"]
    GLB -.->|"Failover Target"| REG2["DR Region (UK West)"]
    REG1 -->|"Async WAL & Delta Deep Clone"| REG2
    DRILL["Quarterly GameDay Failover Test"] -.->|"Verify RPO & RTO"| REG2
```
- **Related Canonical Whiteboard:** [`lakehouse_bcdr_failover_architecture.webp`](../../../assets/whiteboards/lakehouse_bcdr_failover_architecture.webp)

---

## DIA-30: Enterprise FinOps & Lakehouse Chargeback Attribution
```mermaid
flowchart LR
    TAGS["Mandatory Resource & Query Tags (domain, env, owner)"] --> SYS["Databricks system.billing.usage + Azure Cost Exports"]
    SYS --> AGG["Daily Polars FinOps Pipeline"]
    AGG --> SHOW["Domain Showback / Chargeback Dashboard"]
    AGG --> ANOM{"Spend Anomaly Exceeds 20%"}
    ANOM -->|"Yes"| ALERT["Budget Alert & Auto-Terminate Idle Compute"]
```
- **Related Canonical Whiteboard:** [`lakehouse_finops_cost_optimization.webp`](../../../assets/whiteboards/lakehouse_finops_cost_optimization.webp)

---

## DIA-31: Governed AI Copilot & Human-in-the-Loop (HITL) RAG Pipeline
```mermaid
flowchart LR
    Q["Analyst Triage Prompt"] --> RED["Deterministic PII Redaction Gateway"]
    RED --> GUARD["Prompt-Injection & Policy Filter"]
    GUARD --> RET["ACL-Filtered Vector & BM25 Retrieval"]
    RET --> LLM["Private LLM Endpoint (Structured JSON Output)"]
    LLM --> CIT["Citation & Schema Verifier"]
    CIT --> HITL["Draft Action Ticket (Mandatory Human Approval)"]
    HITL --> AUD["MRM Audit Trail (Model, Prompt, Decision)"]
```
- **Related Canonical Whiteboard:** [`governed_agentic_rag_pipeline_architecture.webp`](../../../assets/whiteboards/governed_agentic_rag_pipeline_architecture.webp) · **Related ADR:** [ADR-005](../adr/ADR-005-governed-ai-hitl-architecture.md)

---

## DIA-32: Legacy Mainframe Core-Banking Strangler Fig Modernization
```mermaid
flowchart LR
    CLIENTS["Channels & APIs"] --> FACADE["Strangler API Facade (FastAPI)"]
    FACADE -->|"Migrated Domains"| NEW["Modern Python + Lakehouse Platform"]
    FACADE -->|"Unmigrated Domains"| LEG["Legacy Mainframe Core"]
    LEG -->|"CDC Shadow Feed"| PARITY["Shadow Parity & Reconciliation Harness"]
    NEW --> PARITY
    PARITY -->|"Zero-Break Cutover Gate"| FACADE
```
- **Related Canonical Whiteboard:** [`data_mesh_enterprise_architecture.webp`](../../../assets/whiteboards/data_mesh_enterprise_architecture.webp)
