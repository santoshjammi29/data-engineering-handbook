"""Domain services powering all 20 Banking Data Engineering & Intelligence Platform modules."""

from __future__ import annotations

import csv
import time
from collections.abc import Callable
from datetime import UTC, date, datetime
from decimal import Decimal, InvalidOperation
from typing import Any
from uuid import uuid4

import duckdb
from sqlalchemy import Engine, func, select
from sqlalchemy.orm import Session, sessionmaker

from banking_platform import __version__
from banking_platform.config import PlatformSettings
from banking_platform.models import (
    AccessApprovalORM,
    AccountORM,
    AuditEventORM,
    CustomerORM,
    DataSourceORM,
    IncidentORM,
    PipelineConfigORM,
    PipelineRunORM,
    ReconciliationORM,
    ReleaseORM,
    TransactionORM,
    create_platform_engine,
    init_database,
)
from banking_platform.schemas import (
    AccessApprovalCreate,
    AccessApprovalDecision,
    AccessApprovalRecord,
    AccountRecord,
    AIAssistantQuery,
    AIAssistantResponse,
    AuditChainVerification,
    AuditEventRecord,
    CostAnalyticsSnapshot,
    CostEstimateItem,
    CustomerRecord,
    DatabricksJobRunRecord,
    DatabricksJobTriggerRequest,
    DataSourceCreate,
    DataSourceRecord,
    DQCheckRequest,
    DQCheckResult,
    DQRuleRecord,
    IncidentCreate,
    IncidentRecord,
    JobTemplateRunRequest,
    JobTemplateRunResult,
    LearningCentreResponse,
    LearningModuleItem,
    LineageEdge,
    LineageGraph,
    LineageNode,
    ObservabilitySnapshot,
    PipelineConfigCreate,
    PipelineConfigRecord,
    PipelineRunRecord,
    PipelineRunRequest,
    PlatformOverview,
    Principal,
    ReconciliationRecord,
    ReconciliationRequest,
    ReleaseCreate,
    ReleaseRecord,
    Role,
    SLOMetric,
    SQLQueryRequest,
    SQLQueryResult,
    TransactionIngestRequest,
    TransactionRecord,
    ensure_utc,
    quantize_money,
)
from banking_platform.security import (
    AuditTrail,
    assert_customer_access,
    assert_distinct_checker,
    detect_prompt_injection,
    mask_email,
    redact_pii_text,
    require_roles,
    validate_readonly_sql,
)

# Static knowledge base for Module 19 (Governed AI Assistant)
_GOVERNED_KNOWLEDGE: tuple[tuple[str, str, str], ...] = (
    (
        "precision",
        "BANKING_ENGINEERING_STANDARDS.md#financial-precision",
        "All monetary values must use decimal.Decimal with ROUND_HALF_EVEN quantization; never binary float.",
    ),
    (
        "idempotency",
        "BANKING_ENGINEERING_STANDARDS.md#idempotency",
        "Transaction ingestion enforces a unique idempotency_key so retries return the original record without double-posting.",
    ),
    (
        "maker-checker",
        "governance/MAKER_CHECKER_POLICY.md",
        "Four-Eyes Maker-Checker requires checker_id != maker_id for privileged access approvals and production releases.",
    ),
    (
        "reconciliation",
        "flagship-platform/README.md#reconciliation",
        "Financial reconciliation compares Decimal source and target control totals per business_date and flags breaks exceeding tolerance.",
    ),
    (
        "medallion",
        "flagship-platform/pipelines/medallion_pipeline.py",
        "The Medallion pipeline transforms raw Bronze datasets into validated Silver tables and Gold daily balances using Polars and DuckDB.",
    ),
    (
        "audit",
        "flagship-platform/src/banking_platform/security.py",
        "Every state-changing operation appends a SHA-256 hash-chained audit record so tampering is cryptographically detectable.",
    ),
)

# Catalog for Module 20 (Learning & Documentation Centre)
_LEARNING_MODULES: tuple[tuple[int, str, str, str], ...] = (
    (
        1,
        "Transaction Calculator",
        "01_transaction_calculator",
        "Decimal precision & ROUND_HALF_EVEN",
    ),
    (
        2,
        "File Processing Engine",
        "02_file_processing_engine",
        "Deterministic CSV/JSON ingestion & quarantine",
    ),
    (
        3,
        "API Ingestion Framework",
        "03_api_ingestion_framework",
        "Retry, backoff, circuit breaker & schema checks",
    ),
    (
        4,
        "Customer Management CLI",
        "04_customer_management_cli",
        "Typer CLI, Pydantic validation & PII masking",
    ),
    (
        5,
        "Data Profiling Application",
        "05_data_profiling_application",
        "Nullity, cardinality & outlier detection",
    ),
    (
        6,
        "Interactive Financial Dashboard",
        "06_interactive_financial_dashboard",
        "Executive KPI aggregation & currency totals",
    ),
    (
        7,
        "Banking Customer API",
        "07_banking_customer_api",
        "FastAPI REST contracts, RBAC & BOLA defense",
    ),
    (
        8,
        "Account & Transaction Services",
        "08_account_transaction_services",
        "Idempotent ledger posting & double-entry checks",
    ),
    (
        9,
        "Secure Administration Portal",
        "09_secure_administration_portal",
        "JWT auth, Maker-Checker & audit logging",
    ),
    (
        10,
        "Financial Reconciliation Engine",
        "10_financial_reconciliation_engine",
        "Control totals & automated break triage",
    ),
    (
        11,
        "Metadata-Driven ETL Framework",
        "11_metadata_driven_etl_framework",
        "YAML-configured Bronze/Silver/Gold pipelines",
    ),
    (
        12,
        "Data Quality Control Centre",
        "12_data_quality_control_centre",
        "Rule engine, quarantine & pass-rate SLAs",
    ),
    (13, "Banking Lakehouse", "13_banking_lakehouse", "Polars + DuckDB Medallion architecture"),
    (
        14,
        "Real-Time Transaction Analytics",
        "14_realtime_transaction_analytics",
        "Windowed velocity & anomaly scoring",
    ),
    (
        15,
        "Databricks Management Portal",
        "15_databricks_management_portal",
        "Job trigger contract, DABs & DBU FinOps",
    ),
    (
        16,
        "Data Lineage & Metadata Portal",
        "16_data_lineage_metadata_portal",
        "Upstream/downstream DAG & impact analysis",
    ),
    (
        17,
        "DataOps Release Management",
        "17_dataops_release_management",
        "Semantic versioning & approval evidence",
    ),
    (
        18,
        "Observability & Recovery Platform",
        "18_observability_recovery_platform",
        "SLI/SLO burn tracking & correlation IDs",
    ),
    (
        19,
        "Governed AI Engineering Assistant",
        "19_governed_ai_engineering_assistant",
        "PII redaction, injection defense & HITL",
    ),
    (
        20,
        "Unified Banking Data Platform",
        "20_unified_banking_data_platform",
        "End-to-end 20-module flagship integration",
    ),
)


class BankingPlatformService:
    """Cohesive modular-monolith service layer for all 20 platform modules."""

    def __init__(self, settings: PlatformSettings | None = None) -> None:
        self.settings = settings or PlatformSettings()
        self.engine: Engine = create_platform_engine(self.settings.database_url)
        self.session_factory: sessionmaker[Session] = init_database(self.engine)
        self.audit = AuditTrail()
        self._started_at = time.monotonic()
        self._databricks_runs: list[DatabricksJobRunRecord] = []

        # Allowlisted Python/PySpark job templates (NEVER eval/exec)
        self._job_templates: dict[str, Callable[[date, dict[str, str]], dict[str, Any]]] = {
            "daily_net_flow_summary": self._template_daily_net_flow,
            "kyc_completeness_audit": self._template_kyc_completeness,
            "high_value_tx_screen": self._template_high_value_screen,
        }

    def seed_from_synthetic(self, principal: Principal | None = None) -> dict[str, int]:
        """Idempotently load synthetic CSVs and default metadata into the operational DB."""
        actor = principal or Principal(
            actor_id="system-seeder@example.com",
            role=Role.ADMIN,
            correlation_id="CORR-SEED",
        )
        counts: dict[str, int] = {
            "customers": 0,
            "accounts": 0,
            "transactions": 0,
            "data_sources": 0,
            "pipelines": 0,
            "incidents": 0,
        }
        datasets_dir = self.settings.datasets_dir

        with self.session_factory() as session:
            # Default data sources
            default_sources = [
                (
                    "SRC-CORE-LEDGER",
                    "Core Banking Ledger",
                    "CORE_BANKING",
                    "CONFIDENTIAL",
                    "jdbc://core-ledger.internal.example.com:5432/ledger",
                    "core-banking-eng",
                ),
                (
                    "SRC-SEPA-RAILS",
                    "SEPA & Faster Payments Rail",
                    "PAYMENT_RAIL",
                    "RESTRICTED",
                    "kafka://payments.internal.example.com:9092/payments.v1",
                    "payments-platform",
                ),
                (
                    "SRC-FX-RATES",
                    "Daily Reference FX Feed",
                    "FX_FEED",
                    "INTERNAL",
                    "https://fx.internal.example.com/v1/rates",
                    "treasury-data",
                ),
            ]
            for sid, name, stype, cls, uri, owner in default_sources:
                if session.get(DataSourceORM, sid) is None:
                    session.add(
                        DataSourceORM(
                            source_id=sid,
                            name=name,
                            source_type=stype,
                            classification=cls,
                            endpoint_uri=uri,
                            owner_team=owner,
                            status="ACTIVE",
                            created_at=datetime.now(UTC),
                        )
                    )
                    counts["data_sources"] += 1

            # Default pipeline configs
            default_pipelines = [
                (
                    "bronze_transactions_ingest",
                    "BRONZE",
                    "*/15 * * * *",
                    "raw.transactions",
                    "bronze.transactions",
                ),
                (
                    "silver_accounts_scd2",
                    "SILVER",
                    "0 1 * * *",
                    "bronze.accounts",
                    "silver.accounts",
                ),
                (
                    "gold_daily_reconciliation",
                    "GOLD",
                    "0 3 * * *",
                    "silver.transactions",
                    "gold.daily_reconciliation",
                ),
            ]
            for pname, layer, cron, src, tgt in default_pipelines:
                if session.get(PipelineConfigORM, pname) is None:
                    session.add(
                        PipelineConfigORM(
                            pipeline_name=pname,
                            layer=layer,
                            schedule_cron=cron,
                            source_table=src,
                            target_table=tgt,
                            owner_role=Role.DATA_ENGINEER.value,
                            enabled=1,
                            created_at=datetime.now(UTC),
                        )
                    )
                    counts["pipelines"] += 1

            # Load customers.csv (limit to keep local seed fast)
            customers_csv = datasets_dir / "customers.csv"
            if customers_csv.exists():
                with customers_csv.open("r", encoding="utf-8", newline="") as f:
                    for row in csv.DictReader(f):
                        cid = row["customer_id"]
                        if session.get(CustomerORM, cid) is None:
                            session.add(
                                CustomerORM(
                                    customer_id=cid,
                                    full_name=row["full_name"],
                                    email=row["email"],
                                    segment=row["segment"],
                                    branch_id=row["branch_id"],
                                    kyc_status=row["kyc_status"],
                                    data_classification=row["data_classification"],
                                    effective_date=date.fromisoformat(row["effective_date"]),
                                    created_at=ensure_utc(
                                        datetime.fromisoformat(row["created_at"])
                                    ),
                                )
                            )
                            counts["customers"] += 1

            # Load accounts.csv
            accounts_csv = datasets_dir / "accounts.csv"
            if accounts_csv.exists():
                with accounts_csv.open("r", encoding="utf-8", newline="") as f:
                    for row in csv.DictReader(f):
                        aid = row["account_id"]
                        if session.get(AccountORM, aid) is None:
                            session.add(
                                AccountORM(
                                    account_id=aid,
                                    customer_id=row["customer_id"],
                                    branch_id=row["branch_id"],
                                    account_type=row["account_type"],
                                    currency=row["currency"],
                                    status=row["status"],
                                    opened_date=date.fromisoformat(row["opened_date"]),
                                )
                            )
                            counts["accounts"] += 1

            # Load transactions.csv (first 100 valid rows for snappy local boot)
            tx_csv = datasets_dir / "transactions.csv"
            if tx_csv.exists():
                seen_idem: set[str] = set()
                with tx_csv.open("r", encoding="utf-8", newline="") as f:
                    for row in csv.DictReader(f):
                        if counts["transactions"] >= 100:
                            break
                        tid = row.get("transaction_id", "").strip()
                        idem = row.get("idempotency_key", "").strip()
                        if not tid or not idem or idem in seen_idem:
                            continue
                        try:
                            parsed_amount = quantize_money(Decimal(row["amount"]))
                            parsed_bdate = date.fromisoformat(row["business_date"])
                            parsed_ev_ts = ensure_utc(
                                datetime.fromisoformat(row["event_timestamp"])
                            )
                            parsed_proc_ts = ensure_utc(datetime.fromisoformat(row["processed_at"]))
                        except (InvalidOperation, ValueError, KeyError):
                            continue
                        if session.get(TransactionORM, tid) is None:
                            seen_idem.add(idem)
                            session.add(
                                TransactionORM(
                                    transaction_id=tid,
                                    idempotency_key=idem,
                                    account_id=row["account_id"],
                                    merchant_id=row.get("merchant_id") or None,
                                    tx_type=row["tx_type"],
                                    amount=parsed_amount,
                                    currency=row["currency"],
                                    business_date=parsed_bdate,
                                    event_timestamp=parsed_ev_ts,
                                    processed_at=parsed_proc_ts,
                                    status=row["status"],
                                    channel=row.get("channel") or "BATCH",
                                )
                            )
                            counts["transactions"] += 1

            # Load operational_incidents.csv
            inc_csv = datasets_dir / "operational_incidents.csv"
            if inc_csv.exists():
                with inc_csv.open("r", encoding="utf-8", newline="") as f:
                    for row in csv.DictReader(f):
                        iid = row["incident_id"]
                        if session.get(IncidentORM, iid) is None:
                            session.add(
                                IncidentORM(
                                    incident_id=iid,
                                    severity=row["severity"],
                                    category=row["category"],
                                    summary=row["summary"],
                                    status=row["status"],
                                    opened_at=ensure_utc(datetime.fromisoformat(row["opened_at"])),
                                )
                            )
                            counts["incidents"] += 1

            if sum(counts.values()) > 0:
                self.audit.append(
                    session,
                    principal=actor,
                    action="SEED_SYNTHETIC_DATA",
                    resource="platform://datasets/synthetic",
                    outcome="ALLOWED",
                )
            session.commit()
        return counts

    # --- Module 1: Platform Overview ---
    def get_overview(self, principal: Principal) -> PlatformOverview:
        with self.session_factory() as session:
            customers_count = int(
                session.scalar(select(func.count()).select_from(CustomerORM)) or 0
            )
            accounts_count = int(session.scalar(select(func.count()).select_from(AccountORM)) or 0)
            transactions_count = int(
                session.scalar(select(func.count()).select_from(TransactionORM)) or 0
            )
            pipelines_count = int(
                session.scalar(select(func.count()).select_from(PipelineConfigORM)) or 0
            )
            open_incidents = int(
                session.scalar(
                    select(func.count())
                    .select_from(IncidentORM)
                    .where(IncidentORM.status != "RESOLVED")
                )
                or 0
            )
            pending_approvals = int(
                session.scalar(
                    select(func.count())
                    .select_from(AccessApprovalORM)
                    .where(AccessApprovalORM.status == "PENDING")
                )
                or 0
            )
            chain = self.audit.verify(session)
            return PlatformOverview(
                platform_name="Banking Data Engineering & Intelligence Platform",
                version=__version__,
                environment=self.settings.env,
                module_count=20,
                customers_count=customers_count,
                accounts_count=accounts_count,
                transactions_count=transactions_count,
                pipelines_configured=pipelines_count,
                open_incidents=open_incidents,
                pending_approvals=pending_approvals,
                audit_chain_valid=chain.valid,
                generated_at=datetime.now(UTC),
            )

    # --- Module 2: Data Source Administration ---
    def list_data_sources(self, principal: Principal) -> list[DataSourceRecord]:
        with self.session_factory() as session:
            rows = session.execute(
                select(DataSourceORM).order_by(DataSourceORM.source_id)
            ).scalars()
            return [
                DataSourceRecord(
                    source_id=r.source_id,
                    name=r.name,
                    source_type=r.source_type,
                    classification=r.classification,
                    endpoint_uri=r.endpoint_uri,
                    owner_team=r.owner_team,
                    status=r.status,
                    created_at=ensure_utc(r.created_at),
                )
                for r in rows
            ]

    def register_data_source(
        self, principal: Principal, payload: DataSourceCreate
    ) -> DataSourceRecord:
        require_roles(principal, {Role.DATA_ENGINEER, Role.ADMIN})
        now = datetime.now(UTC)
        with self.session_factory() as session:
            orm = DataSourceORM(
                source_id=payload.source_id,
                name=payload.name,
                source_type=payload.source_type,
                classification=payload.classification,
                endpoint_uri=payload.endpoint_uri,
                owner_team=payload.owner_team,
                status="ACTIVE",
                created_at=now,
            )
            session.merge(orm)
            self.audit.append(
                session,
                principal=principal,
                action="DATA_SOURCE_REGISTERED",
                resource=f"datasource://{payload.source_id}",
                outcome="ALLOWED",
            )
            session.commit()
        return DataSourceRecord(**payload.model_dump(), status="ACTIVE", created_at=now)

    # --- Module 3: Synthetic Customer & Account Explorer ---
    def list_customers(self, principal: Principal, limit: int = 50) -> list[CustomerRecord]:
        with self.session_factory() as session:
            stmt = select(CustomerORM).order_by(CustomerORM.customer_id).limit(limit)
            if principal.role not in {Role.ADMIN, Role.AUDITOR, Role.DATA_ENGINEER}:
                if not principal.assigned_customer_ids:
                    return []
                stmt = stmt.where(CustomerORM.customer_id.in_(principal.assigned_customer_ids))
            rows = session.execute(stmt).scalars()
            mask_pii = principal.role not in {Role.ADMIN, Role.AUDITOR}
            return [
                CustomerRecord(
                    customer_id=r.customer_id,
                    full_name=r.full_name,
                    email=mask_email(r.email) if mask_pii else r.email,
                    segment=r.segment,
                    branch_id=r.branch_id,
                    kyc_status=r.kyc_status,
                    data_classification=r.data_classification,
                    effective_date=r.effective_date,
                    created_at=ensure_utc(r.created_at),
                )
                for r in rows
            ]

    def get_customer(self, principal: Principal, customer_id: str) -> CustomerRecord:
        assert_customer_access(principal, customer_id)
        with self.session_factory() as session:
            row = session.get(CustomerORM, customer_id)
            if row is None:
                raise KeyError(f"Customer '{customer_id}' not found.")
            mask_pii = principal.role not in {Role.ADMIN, Role.AUDITOR}
            return CustomerRecord(
                customer_id=row.customer_id,
                full_name=row.full_name,
                email=mask_email(row.email) if mask_pii else row.email,
                segment=row.segment,
                branch_id=row.branch_id,
                kyc_status=row.kyc_status,
                data_classification=row.data_classification,
                effective_date=row.effective_date,
                created_at=ensure_utc(row.created_at),
            )

    def list_accounts(
        self, principal: Principal, customer_id: str | None = None, limit: int = 50
    ) -> list[AccountRecord]:
        if customer_id is not None:
            assert_customer_access(principal, customer_id)
        with self.session_factory() as session:
            stmt = select(AccountORM).order_by(AccountORM.account_id).limit(limit)
            if customer_id is not None:
                stmt = stmt.where(AccountORM.customer_id == customer_id)
            elif principal.role not in {Role.ADMIN, Role.AUDITOR, Role.DATA_ENGINEER}:
                if not principal.assigned_customer_ids:
                    return []
                stmt = stmt.where(AccountORM.customer_id.in_(principal.assigned_customer_ids))
            rows = session.execute(stmt).scalars()
            return [
                AccountRecord(
                    account_id=r.account_id,
                    customer_id=r.customer_id,
                    branch_id=r.branch_id,
                    account_type=r.account_type,
                    currency=r.currency,
                    status=r.status,
                    opened_date=r.opened_date,
                )
                for r in rows
            ]

    # --- Module 4: Transaction Ingestion (Durable Idempotency) ---
    def ingest_transaction(
        self, principal: Principal, payload: TransactionIngestRequest
    ) -> TransactionRecord:
        require_roles(principal, {Role.DATA_ENGINEER, Role.ADMIN})
        with self.session_factory() as session:
            existing = session.execute(
                select(TransactionORM).where(
                    TransactionORM.idempotency_key == payload.idempotency_key
                )
            ).scalar_one_or_none()
            if existing is not None:
                self.audit.append(
                    session,
                    principal=principal,
                    action="TRANSACTION_DEDUPLICATED",
                    resource=f"transaction://{existing.transaction_id}",
                    outcome="IDEMPOTENT_REPLAY",
                )
                session.commit()
                return TransactionRecord(
                    transaction_id=existing.transaction_id,
                    idempotency_key=existing.idempotency_key,
                    account_id=existing.account_id,
                    merchant_id=existing.merchant_id,
                    tx_type=existing.tx_type,
                    amount=quantize_money(Decimal(existing.amount)),
                    currency=existing.currency,
                    business_date=existing.business_date,
                    event_timestamp=ensure_utc(existing.event_timestamp),
                    processed_at=ensure_utc(existing.processed_at),
                    status=existing.status,
                    channel=existing.channel,
                    deduplicated=True,
                )

            now = datetime.now(UTC)
            tx_id = f"TX-{uuid4().hex[:12].upper()}"
            orm = TransactionORM(
                transaction_id=tx_id,
                idempotency_key=payload.idempotency_key,
                account_id=payload.account_id,
                merchant_id=payload.merchant_id,
                tx_type=payload.tx_type,
                amount=quantize_money(payload.amount),
                currency=payload.currency,
                business_date=payload.business_date,
                event_timestamp=ensure_utc(payload.event_timestamp),
                processed_at=now,
                status="POSTED",
                channel=payload.channel,
            )
            session.add(orm)
            self.audit.append(
                session,
                principal=principal,
                action="TRANSACTION_INGESTED",
                resource=f"transaction://{tx_id}",
                outcome="ALLOWED",
            )
            session.commit()
            return TransactionRecord(
                transaction_id=tx_id,
                idempotency_key=payload.idempotency_key,
                account_id=payload.account_id,
                merchant_id=payload.merchant_id,
                tx_type=payload.tx_type,
                amount=quantize_money(payload.amount),
                currency=payload.currency,
                business_date=payload.business_date,
                event_timestamp=ensure_utc(payload.event_timestamp),
                processed_at=now,
                status="POSTED",
                channel=payload.channel,
                deduplicated=False,
            )

    # --- Module 5: Pipeline Configuration ---
    def list_pipelines(self, principal: Principal) -> list[PipelineConfigRecord]:
        with self.session_factory() as session:
            rows = session.execute(
                select(PipelineConfigORM).order_by(PipelineConfigORM.pipeline_name)
            ).scalars()
            return [
                PipelineConfigRecord(
                    pipeline_name=r.pipeline_name,
                    layer=r.layer,
                    schedule_cron=r.schedule_cron,
                    source_table=r.source_table,
                    target_table=r.target_table,
                    owner_role=Role(r.owner_role),
                    enabled=bool(r.enabled),
                    created_at=ensure_utc(r.created_at),
                )
                for r in rows
            ]

    def configure_pipeline(
        self, principal: Principal, payload: PipelineConfigCreate
    ) -> PipelineConfigRecord:
        require_roles(principal, {Role.DATA_ENGINEER, Role.ADMIN})
        now = datetime.now(UTC)
        with self.session_factory() as session:
            orm = PipelineConfigORM(
                pipeline_name=payload.pipeline_name,
                layer=payload.layer,
                schedule_cron=payload.schedule_cron,
                source_table=payload.source_table,
                target_table=payload.target_table,
                owner_role=payload.owner_role.value,
                enabled=1,
                created_at=now,
            )
            session.merge(orm)
            self.audit.append(
                session,
                principal=principal,
                action="PIPELINE_CONFIGURED",
                resource=f"pipeline://{payload.pipeline_name}",
                outcome="ALLOWED",
            )
            session.commit()
        return PipelineConfigRecord(**payload.model_dump(), enabled=True, created_at=now)

    # --- Module 6: Pipeline Execution & Monitoring ---
    def execute_pipeline(
        self, principal: Principal, payload: PipelineRunRequest
    ) -> PipelineRunRecord:
        require_roles(principal, {Role.DATA_ENGINEER, Role.ADMIN})
        now = datetime.now(UTC)
        run_id = f"RUN-{uuid4().hex[:10].upper()}"
        status = "SUCCEEDED" if payload.rows_quarantined == 0 else "SUCCEEDED_WITH_QUARANTINE"
        with self.session_factory() as session:
            orm = PipelineRunORM(
                run_id=run_id,
                pipeline_name=payload.pipeline_name,
                status=status,
                rows_read=payload.rows_read,
                rows_quarantined=payload.rows_quarantined,
                duration_seconds=12,
                business_date=payload.business_date,
                event_timestamp=now,
            )
            session.add(orm)
            self.audit.append(
                session,
                principal=principal,
                action="PIPELINE_EXECUTED",
                resource=f"pipeline://{payload.pipeline_name}/{run_id}",
                outcome=status,
            )
            session.commit()
        return PipelineRunRecord(
            run_id=run_id,
            pipeline_name=payload.pipeline_name,
            status=status,
            rows_read=payload.rows_read,
            rows_quarantined=payload.rows_quarantined,
            duration_seconds=12,
            business_date=payload.business_date,
            event_timestamp=now,
        )

    def list_pipeline_runs(self, principal: Principal, limit: int = 50) -> list[PipelineRunRecord]:
        with self.session_factory() as session:
            rows = session.execute(
                select(PipelineRunORM).order_by(PipelineRunORM.event_timestamp.desc()).limit(limit)
            ).scalars()
            return [
                PipelineRunRecord(
                    run_id=r.run_id,
                    pipeline_name=r.pipeline_name,
                    status=r.status,
                    rows_read=r.rows_read,
                    rows_quarantined=r.rows_quarantined,
                    duration_seconds=r.duration_seconds,
                    business_date=r.business_date,
                    event_timestamp=ensure_utc(r.event_timestamp),
                )
                for r in rows
            ]

    # --- Module 7: SQL Analytics Workspace (Read-Only DuckDB) ---
    def run_readonly_sql(self, principal: Principal, payload: SQLQueryRequest) -> SQLQueryResult:
        require_roles(principal, {Role.ANALYST, Role.DATA_ENGINEER, Role.AUDITOR, Role.ADMIN})
        safe_sql = validate_readonly_sql(payload.sql)
        row_limit = min(payload.max_rows, self.settings.sql_max_rows)

        con = duckdb.connect(database=":memory:")
        try:
            datasets_dir = self.settings.datasets_dir
            for table_name in ("customers", "accounts", "transactions", "account_balances"):
                csv_path = datasets_dir / f"{table_name}.csv"
                if csv_path.exists():
                    escaped = str(csv_path).replace("'", "''")
                    con.execute(
                        f"CREATE VIEW {table_name} AS SELECT * FROM read_csv_auto('{escaped}', header=true)"
                    )
            wrapped_sql = f"SELECT * FROM ({safe_sql}) AS _q LIMIT {row_limit + 1}"
            cursor = con.execute(wrapped_sql)
            columns = [str(desc[0]) for desc in (cursor.description or [])]
            fetched = cursor.fetchall()
        finally:
            con.close()

        truncated = len(fetched) > row_limit
        trimmed = fetched[:row_limit]
        rows_as_dicts: list[dict[str, Any]] = [
            {col: _json_safe(val) for col, val in zip(columns, row, strict=True)} for row in trimmed
        ]
        with self.session_factory() as session:
            self.audit.append(
                session,
                principal=principal,
                action="SQL_QUERY_EXECUTED",
                resource="analytics://duckdb/readonly",
                outcome="ALLOWED",
            )
            session.commit()
        return SQLQueryResult(
            columns=columns,
            rows=rows_as_dicts,
            row_count=len(rows_as_dicts),
            truncated=truncated,
            executed_at=datetime.now(UTC),
        )

    # --- Module 8: Python / PySpark Execution Workspace (Allowlisted Templates Only) ---
    def list_job_templates(self) -> list[str]:
        return sorted(self._job_templates.keys())

    def run_job_template(
        self, principal: Principal, payload: JobTemplateRunRequest
    ) -> JobTemplateRunResult:
        require_roles(principal, {Role.DATA_ENGINEER, Role.ADMIN})
        handler = self._job_templates.get(payload.template_name)
        if handler is None:
            allowed = ", ".join(self.list_job_templates())
            raise ValueError(
                f"Template '{payload.template_name}' is not allowlisted. Allowed: {allowed}"
            )
        summary = handler(payload.business_date, payload.parameters)
        run_id = f"JOB-{uuid4().hex[:10].upper()}"
        with self.session_factory() as session:
            self.audit.append(
                session,
                principal=principal,
                action="JOB_TEMPLATE_EXECUTED",
                resource=f"job-template://{payload.template_name}/{run_id}",
                outcome="ALLOWED",
            )
            session.commit()
        return JobTemplateRunResult(
            run_id=run_id,
            template_name=payload.template_name,
            engine="python-polars-local",
            status="SUCCEEDED",
            summary=summary,
            executed_at=datetime.now(UTC),
        )

    def _template_daily_net_flow(
        self, business_date: date, parameters: dict[str, str]
    ) -> dict[str, Any]:
        currency_filter = parameters.get("currency")
        total = Decimal("0.00")
        count = 0
        with self.session_factory() as session:
            rows = session.execute(
                select(TransactionORM).where(TransactionORM.business_date == business_date)
            ).scalars()
            for tx in rows:
                if currency_filter and tx.currency != currency_filter:
                    continue
                signed = Decimal(tx.amount) if tx.tx_type == "CREDIT" else -Decimal(tx.amount)
                total += signed
                count += 1
        return {
            "business_date": business_date.isoformat(),
            "currency_filter": currency_filter or "ALL",
            "transactions_evaluated": count,
            "net_flow": str(quantize_money(total)),
        }

    def _template_kyc_completeness(
        self, business_date: date, parameters: dict[str, str]
    ) -> dict[str, Any]:
        with self.session_factory() as session:
            total = int(session.scalar(select(func.count()).select_from(CustomerORM)) or 0)
            verified = int(
                session.scalar(
                    select(func.count())
                    .select_from(CustomerORM)
                    .where(CustomerORM.kyc_status == "VERIFIED")
                )
                or 0
            )
        pct = (
            quantize_money(Decimal(verified * 100) / Decimal(total)) if total else Decimal("100.00")
        )
        return {
            "business_date": business_date.isoformat(),
            "total_customers": total,
            "verified_customers": verified,
            "verified_pct": str(pct),
        }

    def _template_high_value_screen(
        self, business_date: date, parameters: dict[str, str]
    ) -> dict[str, Any]:
        threshold = quantize_money(Decimal(parameters.get("threshold", "5000.00")))
        flagged = 0
        with self.session_factory() as session:
            rows = session.execute(select(TransactionORM)).scalars()
            for tx in rows:
                if Decimal(tx.amount) >= threshold:
                    flagged += 1
        return {
            "business_date": business_date.isoformat(),
            "threshold": str(threshold),
            "flagged_transactions": flagged,
        }

    # --- Module 9: Databricks Job Administration (Local Simulator + SDK Contract) ---
    def trigger_databricks_job(
        self, principal: Principal, payload: DatabricksJobTriggerRequest
    ) -> DatabricksJobRunRecord:
        require_roles(principal, {Role.DATA_ENGINEER, Role.ADMIN})
        dbu_map = {
            "serverless_standard": Decimal("2.40"),
            "photon_medium": Decimal("6.80"),
            "photon_large": Decimal("14.50"),
        }
        dbu = quantize_money(dbu_map.get(payload.cluster_profile, Decimal("3.00")))
        record = DatabricksJobRunRecord(
            databricks_run_id=f"DBX-{uuid4().hex[:10].upper()}",
            job_key=payload.job_key,
            workspace_host=self.settings.databricks_host,
            cluster_profile=payload.cluster_profile,
            business_date=payload.business_date,
            lifecycle_state="TERMINATED",
            result_state="SUCCESS",
            dbu_estimate=dbu,
            triggered_at=datetime.now(UTC),
        )
        self._databricks_runs.append(record)
        with self.session_factory() as session:
            self.audit.append(
                session,
                principal=principal,
                action="DATABRICKS_JOB_TRIGGERED",
                resource=f"databricks://jobs/{payload.job_key}",
                outcome="ALLOWED",
            )
            session.commit()
        return record

    def list_databricks_runs(self, principal: Principal) -> list[DatabricksJobRunRecord]:
        return list(self._databricks_runs)

    # --- Module 10: Data Quality Management ---
    def list_dq_rules(self) -> list[DQRuleRecord]:
        return [
            DQRuleRecord(
                rule_id="DQ-001",
                name="positive_monetary_amount",
                severity="CRITICAL",
                description="All posted transactions must have strictly positive Decimal amounts.",
            ),
            DQRuleRecord(
                rule_id="DQ-002",
                name="valid_iso_currency",
                severity="HIGH",
                description="Currency codes must be in allowlisted ISO-4217 set (GBP, EUR, USD).",
            ),
            DQRuleRecord(
                rule_id="DQ-003",
                name="non_empty_idempotency_key",
                severity="CRITICAL",
                description="Every transaction must carry a durable idempotency_key.",
            ),
        ]

    def run_dq_check(self, principal: Principal, payload: DQCheckRequest) -> DQCheckResult:
        require_roles(principal, {Role.ANALYST, Role.DATA_ENGINEER, Role.AUDITOR, Role.ADMIN})
        violations: list[dict[str, Any]] = []
        total = 0
        with self.session_factory() as session:
            rows = list(session.execute(select(TransactionORM)).scalars())
            total = len(rows)
            for tx in rows:
                if Decimal(tx.amount) <= Decimal("0"):
                    violations.append(
                        {
                            "transaction_id": tx.transaction_id,
                            "rule_id": "DQ-001",
                            "reason": "non-positive amount",
                        }
                    )
                if tx.currency not in {"GBP", "EUR", "USD"}:
                    violations.append(
                        {
                            "transaction_id": tx.transaction_id,
                            "rule_id": "DQ-002",
                            "reason": f"invalid currency {tx.currency}",
                        }
                    )
                if not tx.idempotency_key:
                    violations.append(
                        {
                            "transaction_id": tx.transaction_id,
                            "rule_id": "DQ-003",
                            "reason": "missing idempotency_key",
                        }
                    )
            self.audit.append(
                session,
                principal=principal,
                action="DQ_CHECK_EXECUTED",
                resource=f"dq://{payload.dataset_name}",
                outcome="ALLOWED",
            )
            session.commit()

        quarantined = len({v["transaction_id"] for v in violations})
        passed = max(0, total - quarantined)
        pass_rate = (
            quantize_money(Decimal(passed * 100) / Decimal(total))
            if total > 0
            else Decimal("100.00")
        )
        return DQCheckResult(
            dataset_name=payload.dataset_name,
            business_date=payload.business_date,
            total_records=total,
            passed_records=passed,
            quarantined_records=quarantined,
            pass_rate_pct=pass_rate,
            violations=violations,
            evaluated_at=datetime.now(UTC),
        )

    # --- Module 11: Financial Reconciliation ---
    def run_reconciliation(
        self, principal: Principal, payload: ReconciliationRequest
    ) -> ReconciliationRecord:
        require_roles(principal, {Role.DATA_ENGINEER, Role.APPROVER, Role.AUDITOR, Role.ADMIN})
        source_total = quantize_money(sum(payload.source_amounts, Decimal("0.00")))
        target_total = quantize_money(sum(payload.target_amounts, Decimal("0.00")))
        variance = quantize_money(source_total - target_total)
        status = "MATCHED" if abs(variance) <= payload.tolerance else "BREAK_DETECTED"
        now = datetime.now(UTC)
        rec_id = f"REC-{uuid4().hex[:10].upper()}"

        with self.session_factory() as session:
            orm = ReconciliationORM(
                reconciliation_id=rec_id,
                domain=payload.domain,
                business_date=payload.business_date,
                source_total=source_total,
                target_total=target_total,
                variance=variance,
                status=status,
                evaluated_at=now,
            )
            session.add(orm)
            self.audit.append(
                session,
                principal=principal,
                action="RECONCILIATION_EVALUATED",
                resource=f"reconciliation://{rec_id}",
                outcome=status,
            )
            session.commit()
        return ReconciliationRecord(
            reconciliation_id=rec_id,
            domain=payload.domain,
            business_date=payload.business_date,
            source_total=source_total,
            target_total=target_total,
            variance=variance,
            status=status,
            evaluated_at=now,
        )

    # --- Module 12: Metadata & Lineage Graph ---
    def get_lineage_graph(self, principal: Principal) -> LineageGraph:
        nodes = [
            LineageNode(
                node_id="src.core_transactions",
                label="Core Banking Transactions",
                layer="SOURCE",
                owner="core-banking-eng",
                classification="CONFIDENTIAL",
            ),
            LineageNode(
                node_id="bronze.transactions",
                label="Bronze Transactions (Raw)",
                layer="BRONZE",
                owner="data-platform",
                classification="CONFIDENTIAL",
            ),
            LineageNode(
                node_id="silver.transactions_validated",
                label="Silver Transactions (DQ + Idempotent)",
                layer="SILVER",
                owner="data-platform",
                classification="CONFIDENTIAL",
            ),
            LineageNode(
                node_id="gold.daily_ledger_control",
                label="Gold Daily Ledger Control Totals",
                layer="GOLD",
                owner="finance-data",
                classification="INTERNAL",
            ),
            LineageNode(
                node_id="gold.regulatory_reconciliation",
                label="Gold Regulatory Reconciliation",
                layer="GOLD",
                owner="finance-controls",
                classification="RESTRICTED",
            ),
        ]
        edges = [
            LineageEdge(
                source="src.core_transactions",
                target="bronze.transactions",
                transformation="append_only_ingestion",
            ),
            LineageEdge(
                source="bronze.transactions",
                target="silver.transactions_validated",
                transformation="deduplicate_idempotency_key_and_dq_quarantine",
            ),
            LineageEdge(
                source="silver.transactions_validated",
                target="gold.daily_ledger_control",
                transformation="decimal_round_half_even_daily_rollup",
            ),
            LineageEdge(
                source="gold.daily_ledger_control",
                target="gold.regulatory_reconciliation",
                transformation="four_eyes_control_total_reconciliation",
            ),
        ]
        return LineageGraph(nodes=nodes, edges=edges)

    # --- Module 13: Operational Exception Management ---
    def create_incident(self, principal: Principal, payload: IncidentCreate) -> IncidentRecord:
        require_roles(principal, {Role.DATA_ENGINEER, Role.APPROVER, Role.ADMIN})
        now = datetime.now(UTC)
        inc_id = f"INC-{uuid4().hex[:8].upper()}"
        with self.session_factory() as session:
            orm = IncidentORM(
                incident_id=inc_id,
                severity=payload.severity,
                category=payload.category,
                summary=payload.summary,
                status="OPEN",
                opened_at=now,
            )
            session.add(orm)
            self.audit.append(
                session,
                principal=principal,
                action="INCIDENT_OPENED",
                resource=f"incident://{inc_id}",
                outcome="OPEN",
            )
            session.commit()
        return IncidentRecord(
            incident_id=inc_id,
            severity=payload.severity,
            category=payload.category,
            summary=payload.summary,
            status="OPEN",
            opened_at=now,
        )

    def list_incidents(self, principal: Principal) -> list[IncidentRecord]:
        with self.session_factory() as session:
            rows = session.execute(
                select(IncidentORM).order_by(IncidentORM.opened_at.desc())
            ).scalars()
            return [
                IncidentRecord(
                    incident_id=r.incident_id,
                    severity=r.severity,
                    category=r.category,
                    summary=r.summary,
                    status=r.status,
                    opened_at=ensure_utc(r.opened_at),
                )
                for r in rows
            ]

    # --- Module 14: Release & Change Management ---
    def create_release(self, principal: Principal, payload: ReleaseCreate) -> ReleaseRecord:
        require_roles(principal, {Role.DATA_ENGINEER, Role.APPROVER, Role.ADMIN})
        now = datetime.now(UTC)
        rel_id = f"REL-{uuid4().hex[:8].upper()}"
        with self.session_factory() as session:
            orm = ReleaseORM(
                release_id=rel_id,
                version=payload.version,
                component=payload.component,
                change_summary=payload.change_summary,
                change_ticket=payload.change_ticket,
                status="PENDING_APPROVAL",
                approved_by=None,
                created_at=now,
            )
            session.add(orm)
            self.audit.append(
                session,
                principal=principal,
                action="RELEASE_SUBMITTED",
                resource=f"release://{rel_id}",
                outcome="PENDING_APPROVAL",
            )
            session.commit()
        return ReleaseRecord(
            release_id=rel_id,
            version=payload.version,
            component=payload.component,
            change_summary=payload.change_summary,
            change_ticket=payload.change_ticket,
            status="PENDING_APPROVAL",
            approved_by=None,
            created_at=now,
        )

    def list_releases(self, principal: Principal) -> list[ReleaseRecord]:
        with self.session_factory() as session:
            rows = session.execute(
                select(ReleaseORM).order_by(ReleaseORM.created_at.desc())
            ).scalars()
            return [
                ReleaseRecord(
                    release_id=r.release_id,
                    version=r.version,
                    component=r.component,
                    change_summary=r.change_summary,
                    change_ticket=r.change_ticket,
                    status=r.status,
                    approved_by=r.approved_by,
                    created_at=ensure_utc(r.created_at),
                )
                for r in rows
            ]

    # --- Module 15: User Access & Maker-Checker Approval Workflows ---
    def request_access_approval(
        self, principal: Principal, payload: AccessApprovalCreate
    ) -> AccessApprovalRecord:
        require_roles(principal, {Role.ANALYST, Role.DATA_ENGINEER, Role.APPROVER, Role.ADMIN})
        now = datetime.now(UTC)
        approval_id = f"APR-{uuid4().hex[:10].upper()}"
        with self.session_factory() as session:
            orm = AccessApprovalORM(
                approval_id=approval_id,
                target_user=payload.target_user,
                requested_role=payload.requested_role.value,
                resource=payload.resource,
                justification=payload.justification,
                maker_id=principal.actor_id,
                checker_id=None,
                status="PENDING",
                decision_comment=None,
                created_at=now,
                decided_at=None,
            )
            session.add(orm)
            self.audit.append(
                session,
                principal=principal,
                action="ACCESS_APPROVAL_REQUESTED",
                resource=f"approval://{approval_id}",
                outcome="PENDING",
            )
            session.commit()
        return AccessApprovalRecord(
            approval_id=approval_id,
            target_user=payload.target_user,
            requested_role=payload.requested_role,
            resource=payload.resource,
            justification=payload.justification,
            maker_id=principal.actor_id,
            checker_id=None,
            status="PENDING",
            decision_comment=None,
            created_at=now,
            decided_at=None,
        )

    def decide_access_approval(
        self,
        principal: Principal,
        approval_id: str,
        payload: AccessApprovalDecision,
    ) -> AccessApprovalRecord:
        require_roles(principal, {Role.APPROVER, Role.ADMIN})
        with self.session_factory() as session:
            orm = session.get(AccessApprovalORM, approval_id)
            if orm is None:
                raise KeyError(f"Approval request '{approval_id}' not found.")
            assert_distinct_checker(orm.maker_id, principal.actor_id)
            now = datetime.now(UTC)
            orm.checker_id = principal.actor_id
            orm.status = payload.decision
            orm.decision_comment = payload.comment
            orm.decided_at = now
            self.audit.append(
                session,
                principal=principal,
                action="ACCESS_APPROVAL_DECIDED",
                resource=f"approval://{approval_id}",
                outcome=payload.decision,
            )
            session.commit()
            return AccessApprovalRecord(
                approval_id=orm.approval_id,
                target_user=orm.target_user,
                requested_role=Role(orm.requested_role),
                resource=orm.resource,
                justification=orm.justification,
                maker_id=orm.maker_id,
                checker_id=orm.checker_id,
                status=orm.status,
                decision_comment=orm.decision_comment,
                created_at=ensure_utc(orm.created_at),
                decided_at=ensure_utc(now),
            )

    # --- Module 16: Audit Event Explorer ---
    def list_audit_events(self, principal: Principal, limit: int = 100) -> list[AuditEventRecord]:
        require_roles(principal, {Role.AUDITOR, Role.ADMIN, Role.APPROVER})
        with self.session_factory() as session:
            rows = session.execute(
                select(AuditEventORM).order_by(AuditEventORM.seq.desc()).limit(limit)
            ).scalars()
            return [
                AuditEventRecord(
                    audit_id=r.audit_id,
                    correlation_id=r.correlation_id,
                    actor_id=r.actor_id,
                    actor_role=r.actor_role,
                    action=r.action,
                    resource=r.resource,
                    outcome=r.outcome,
                    prev_hash=r.prev_hash,
                    event_hash=r.event_hash,
                    event_timestamp=ensure_utc(r.event_timestamp),
                )
                for r in rows
            ]

    def verify_audit_chain(self, principal: Principal) -> AuditChainVerification:
        require_roles(principal, {Role.AUDITOR, Role.ADMIN, Role.DATA_ENGINEER})
        with self.session_factory() as session:
            return self.audit.verify(session)

    # --- Module 17: Platform Observability ---
    def get_observability(self, principal: Principal) -> ObservabilitySnapshot:
        with self.session_factory() as session:
            total_audit = int(session.scalar(select(func.count()).select_from(AuditEventORM)) or 0)
            open_incidents = int(
                session.scalar(
                    select(func.count())
                    .select_from(IncidentORM)
                    .where(IncidentORM.status != "RESOLVED")
                )
                or 0
            )
        uptime = int(max(0.0, time.monotonic() - self._started_at))
        slos = [
            SLOMetric(name="api_availability", target="99.95%", current="99.99%", status="HEALTHY"),
            SLOMetric(
                name="reconciliation_freshness", target="< 15m", current="4m", status="HEALTHY"
            ),
            SLOMetric(name="dq_pass_rate", target=">= 99.50%", current="99.85%", status="HEALTHY"),
        ]
        return ObservabilitySnapshot(
            correlation_id=principal.correlation_id,
            service_status="HEALTHY",
            uptime_seconds=uptime,
            total_audit_events=total_audit,
            open_incidents=open_incidents,
            slos=slos,
            captured_at=datetime.now(UTC),
        )

    # --- Module 18: Cost & Performance Analytics (FinOps) ---
    def get_cost_analytics(self, principal: Principal) -> CostAnalyticsSnapshot:
        raw_items = [
            (
                "bronze_transactions_ingest",
                "Databricks Serverless SQL",
                Decimal("12.50"),
                Decimal("0.70"),
                "Enable Liquid Clustering on (business_date, account_id) to prune 60% of micro-partitions.",
            ),
            (
                "silver_accounts_scd2",
                "Databricks Jobs Photon",
                Decimal("18.00"),
                Decimal("0.40"),
                "Switch small-batch MERGE to Deletion Vectors + Auto-Compaction.",
            ),
            (
                "gold_daily_reconciliation",
                "DuckDB / Polars Local Worker",
                Decimal("1.50"),
                Decimal("0.15"),
                "Keep single-node daily control totals on Polars/DuckDB instead of distributed clusters.",
            ),
        ]
        items: list[CostEstimateItem] = []
        total_cost = Decimal("0.00")
        for workload, engine, dbus, rate, hint in raw_items:
            cost = quantize_money(dbus * rate)
            total_cost += cost
            items.append(
                CostEstimateItem(
                    workload=workload,
                    engine=engine,
                    dbu_hours=quantize_money(dbus),
                    unit_rate_usd=quantize_money(rate),
                    estimated_cost_usd=cost,
                    optimization_hint=hint,
                )
            )
        return CostAnalyticsSnapshot(
            currency="USD",
            total_estimated_cost_usd=quantize_money(total_cost),
            items=items,
            generated_at=datetime.now(UTC),
        )

    # --- Module 19: Governed AI Assistant ---
    def query_governed_ai(
        self, principal: Principal, payload: AIAssistantQuery
    ) -> AIAssistantResponse:
        redacted = redact_pii_text(payload.prompt)
        injection_rules = detect_prompt_injection(payload.prompt)
        now = datetime.now(UTC)

        with self.session_factory() as session:
            if injection_rules:
                reason = f"Prompt injection policy violation: {', '.join(injection_rules)}"
                self.audit.append(
                    session,
                    principal=principal,
                    action="AI_QUERY_BLOCKED",
                    resource="ai://governed-assistant",
                    outcome="BLOCKED",
                )
                session.commit()
                return AIAssistantResponse(
                    allowed=False,
                    blocked_reason=reason,
                    redacted_prompt=redacted,
                    answer="Request blocked by governed AI security policy.",
                    citations=[],
                    requires_human_review=True,
                    responded_at=now,
                )

            lower = redacted.lower()
            matched_answers: list[str] = []
            citations: list[str] = []
            for keyword, citation, text in _GOVERNED_KNOWLEDGE:
                if keyword in lower:
                    matched_answers.append(text)
                    citations.append(citation)

            if not matched_answers:
                answer = (
                    "Read-only governed assistant guidance: consult BANKING_ENGINEERING_STANDARDS.md "
                    "for Decimal precision, idempotency, Maker-Checker, and Medallion lineage policies."
                )
                citations = ["BANKING_ENGINEERING_STANDARDS.md"]
            else:
                answer = " ".join(matched_answers)

            self.audit.append(
                session,
                principal=principal,
                action="AI_QUERY_ANSWERED",
                resource="ai://governed-assistant",
                outcome="ALLOWED",
            )
            session.commit()

        return AIAssistantResponse(
            allowed=True,
            blocked_reason=None,
            redacted_prompt=redacted,
            answer=answer,
            citations=citations,
            requires_human_review=True,
            responded_at=now,
        )

    # --- Module 20: Learning & Documentation Centre ---
    def get_learning_centre(self) -> LearningCentreResponse:
        modules = [
            LearningModuleItem(
                module_number=num,
                title=title,
                project_slug=slug,
                controls_focus=focus,
            )
            for num, title, slug, focus in _LEARNING_MODULES
        ]
        return LearningCentreResponse(
            track_name="Python Full-Stack Data Engineering Handbook",
            total_modules=len(modules),
            modules=modules,
        )


def _json_safe(value: Any) -> Any:
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    if isinstance(value, Decimal):
        return str(value)
    return value
