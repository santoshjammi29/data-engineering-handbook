"""Pydantic v2 domain schemas for all 20 Banking Platform modules."""

from __future__ import annotations

from datetime import UTC, date, datetime
from decimal import ROUND_HALF_EVEN, Decimal
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

MONEY_QUANT = Decimal("0.01")


def quantize_money(value: Decimal) -> Decimal:
    """Quantize a monetary Decimal to 2 decimal places using banker's rounding."""
    return value.quantize(MONEY_QUANT, rounding=ROUND_HALF_EVEN)


def ensure_utc(value: datetime) -> datetime:
    """Ensure a datetime is timezone-aware and normalized to UTC."""
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value.astimezone(UTC)


class Role(StrEnum):
    """Role-Based Access Control (RBAC) roles."""

    ANALYST = "ANALYST"
    DATA_ENGINEER = "DATA_ENGINEER"
    APPROVER = "APPROVER"
    AUDITOR = "AUDITOR"
    ADMIN = "ADMIN"


class Principal(BaseModel):
    """Authenticated caller identity and object-level scope."""

    model_config = ConfigDict(frozen=True)

    actor_id: str
    role: Role
    assigned_customer_ids: tuple[str, ...] = ()
    correlation_id: str = "CORR-LOCAL-DEFAULT"


# --- Module 1: Platform Overview ---
class PlatformOverview(BaseModel):
    platform_name: str
    version: str
    environment: str
    module_count: int
    customers_count: int
    accounts_count: int
    transactions_count: int
    pipelines_configured: int
    open_incidents: int
    pending_approvals: int
    audit_chain_valid: bool
    generated_at: datetime


# --- Module 2: Data Source Administration ---
class DataSourceCreate(BaseModel):
    source_id: str = Field(min_length=3, max_length=64)
    name: str = Field(min_length=2, max_length=128)
    source_type: str = Field(pattern=r"^(CORE_BANKING|PAYMENT_RAIL|FX_FEED|LAKEHOUSE|API)$")
    classification: str = Field(pattern=r"^(PUBLIC|INTERNAL|CONFIDENTIAL|RESTRICTED)$")
    endpoint_uri: str = Field(min_length=5, max_length=256)
    owner_team: str = Field(min_length=2, max_length=64)


class DataSourceRecord(DataSourceCreate):
    status: str = "ACTIVE"
    created_at: datetime


# --- Module 3: Synthetic Customer & Account Explorer ---
class CustomerRecord(BaseModel):
    customer_id: str
    full_name: str
    email: str
    segment: str
    branch_id: str
    kyc_status: str
    data_classification: str
    effective_date: date
    created_at: datetime


class AccountRecord(BaseModel):
    account_id: str
    customer_id: str
    branch_id: str
    account_type: str
    currency: str
    status: str
    opened_date: date


# --- Module 4: Transaction Ingestion ---
class TransactionIngestRequest(BaseModel):
    idempotency_key: str = Field(min_length=4, max_length=128)
    account_id: str = Field(min_length=3, max_length=64)
    merchant_id: str | None = None
    tx_type: str = Field(pattern=r"^(DEBIT|CREDIT|FEE|REVERSAL)$")
    amount: Decimal = Field(gt=Decimal("0"))
    currency: str = Field(pattern=r"^(GBP|EUR|USD)$")
    business_date: date
    event_timestamp: datetime
    channel: str = "API"

    @field_validator("amount")
    @classmethod
    def _quantize_amount(cls, value: Decimal) -> Decimal:
        return quantize_money(value)

    @field_validator("event_timestamp")
    @classmethod
    def _utc_event_ts(cls, value: datetime) -> datetime:
        return ensure_utc(value)


class TransactionRecord(BaseModel):
    transaction_id: str
    idempotency_key: str
    account_id: str
    merchant_id: str | None
    tx_type: str
    amount: Decimal
    currency: str
    business_date: date
    event_timestamp: datetime
    processed_at: datetime
    status: str
    channel: str
    deduplicated: bool = False


# --- Module 5 & 6: Pipeline Configuration, Execution & Monitoring ---
class PipelineConfigCreate(BaseModel):
    pipeline_name: str = Field(min_length=3, max_length=100)
    layer: str = Field(pattern=r"^(BRONZE|SILVER|GOLD)$")
    schedule_cron: str = Field(min_length=5, max_length=64)
    source_table: str
    target_table: str
    owner_role: Role = Role.DATA_ENGINEER


class PipelineConfigRecord(PipelineConfigCreate):
    enabled: bool = True
    created_at: datetime


class PipelineRunRequest(BaseModel):
    pipeline_name: str
    business_date: date
    rows_read: int = Field(default=1000, ge=0)
    rows_quarantined: int = Field(default=0, ge=0)


class PipelineRunRecord(BaseModel):
    run_id: str
    pipeline_name: str
    status: str
    rows_read: int
    rows_quarantined: int
    duration_seconds: int
    business_date: date
    event_timestamp: datetime


# --- Module 7: SQL Analytics Workspace ---
class SQLQueryRequest(BaseModel):
    sql: str = Field(min_length=6, max_length=4000)
    max_rows: int = Field(default=50, ge=1, le=500)


class SQLQueryResult(BaseModel):
    columns: list[str]
    rows: list[dict[str, Any]]
    row_count: int
    truncated: bool
    executed_at: datetime


# --- Module 8: Python / PySpark Execution Workspace ---
class JobTemplateRunRequest(BaseModel):
    template_name: str
    business_date: date
    parameters: dict[str, str] = Field(default_factory=dict)


class JobTemplateRunResult(BaseModel):
    run_id: str
    template_name: str
    engine: str
    status: str
    summary: dict[str, Any]
    executed_at: datetime


# --- Module 9: Databricks Job Administration ---
class DatabricksJobTriggerRequest(BaseModel):
    job_key: str
    business_date: date
    cluster_profile: str = Field(default="serverless_standard")


class DatabricksJobRunRecord(BaseModel):
    databricks_run_id: str
    job_key: str
    workspace_host: str
    cluster_profile: str
    business_date: date
    lifecycle_state: str
    result_state: str
    dbu_estimate: Decimal
    triggered_at: datetime


# --- Module 10: Data Quality Management ---
class DQRuleRecord(BaseModel):
    rule_id: str
    name: str
    severity: str
    description: str


class DQCheckRequest(BaseModel):
    dataset_name: str = "transactions"
    business_date: date


class DQCheckResult(BaseModel):
    dataset_name: str
    business_date: date
    total_records: int
    passed_records: int
    quarantined_records: int
    pass_rate_pct: Decimal
    violations: list[dict[str, Any]]
    evaluated_at: datetime


# --- Module 11: Financial Reconciliation ---
class ReconciliationRequest(BaseModel):
    domain: str = "CORE_TRANSACTIONS_VS_LEDGER"
    business_date: date
    source_amounts: list[Decimal]
    target_amounts: list[Decimal]
    tolerance: Decimal = Decimal("0.00")

    @field_validator("source_amounts", "target_amounts")
    @classmethod
    def _quantize_list(cls, values: list[Decimal]) -> list[Decimal]:
        return [quantize_money(v) for v in values]

    @field_validator("tolerance")
    @classmethod
    def _quantize_tol(cls, value: Decimal) -> Decimal:
        return quantize_money(abs(value))


class ReconciliationRecord(BaseModel):
    reconciliation_id: str
    domain: str
    business_date: date
    source_total: Decimal
    target_total: Decimal
    variance: Decimal
    status: str
    evaluated_at: datetime


# --- Module 12: Metadata & Lineage Graph ---
class LineageNode(BaseModel):
    node_id: str
    label: str
    layer: str
    owner: str
    classification: str


class LineageEdge(BaseModel):
    source: str
    target: str
    transformation: str


class LineageGraph(BaseModel):
    nodes: list[LineageNode]
    edges: list[LineageEdge]


# --- Module 13: Operational Exception Management ---
class IncidentCreate(BaseModel):
    severity: str = Field(pattern=r"^SEV-[1-4]$")
    category: str = Field(min_length=2, max_length=64)
    summary: str = Field(min_length=5, max_length=500)


class IncidentRecord(IncidentCreate):
    incident_id: str
    status: str
    opened_at: datetime


# --- Module 14: Release & Change Management ---
class ReleaseCreate(BaseModel):
    version: str = Field(pattern=r"^v\d+\.\d+\.\d+$")
    component: str = Field(min_length=2, max_length=100)
    change_summary: str = Field(min_length=5, max_length=500)
    change_ticket: str = Field(pattern=r"^CHG-\d{4,}$")


class ReleaseRecord(ReleaseCreate):
    release_id: str
    status: str
    approved_by: str | None = None
    created_at: datetime


# --- Module 15: User Access & Maker-Checker Approval Workflows ---
class AccessApprovalCreate(BaseModel):
    target_user: str = Field(min_length=3, max_length=128)
    requested_role: Role
    resource: str = Field(min_length=3, max_length=256)
    justification: str = Field(min_length=5, max_length=500)


class AccessApprovalDecision(BaseModel):
    decision: str = Field(pattern=r"^(APPROVED|REJECTED)$")
    comment: str = Field(default="Reviewed against least-privilege policy.", max_length=500)


class AccessApprovalRecord(BaseModel):
    approval_id: str
    target_user: str
    requested_role: Role
    resource: str
    justification: str
    maker_id: str
    checker_id: str | None = None
    status: str
    decision_comment: str | None = None
    created_at: datetime
    decided_at: datetime | None = None


# --- Module 16: Audit Event Explorer ---
class AuditEventRecord(BaseModel):
    audit_id: str
    correlation_id: str
    actor_id: str
    actor_role: str
    action: str
    resource: str
    outcome: str
    prev_hash: str
    event_hash: str
    event_timestamp: datetime


class AuditChainVerification(BaseModel):
    valid: bool
    event_count: int
    broken_at_audit_id: str | None = None
    verified_at: datetime


# --- Module 17: Platform Observability ---
class SLOMetric(BaseModel):
    name: str
    target: str
    current: str
    status: str


class ObservabilitySnapshot(BaseModel):
    correlation_id: str
    service_status: str
    uptime_seconds: int
    total_audit_events: int
    open_incidents: int
    slos: list[SLOMetric]
    captured_at: datetime


# --- Module 18: Cost & Performance Analytics (FinOps) ---
class CostEstimateItem(BaseModel):
    workload: str
    engine: str
    dbu_hours: Decimal
    unit_rate_usd: Decimal
    estimated_cost_usd: Decimal
    optimization_hint: str


class CostAnalyticsSnapshot(BaseModel):
    currency: str = "USD"
    total_estimated_cost_usd: Decimal
    items: list[CostEstimateItem]
    generated_at: datetime


# --- Module 19: Governed AI Assistant ---
class AIAssistantQuery(BaseModel):
    prompt: str = Field(min_length=2, max_length=2000)


class AIAssistantResponse(BaseModel):
    allowed: bool
    blocked_reason: str | None = None
    redacted_prompt: str
    answer: str
    citations: list[str]
    requires_human_review: bool = True
    responded_at: datetime


# --- Module 20: Learning & Documentation Centre ---
class LearningModuleItem(BaseModel):
    module_number: int
    title: str
    project_slug: str
    controls_focus: str
    status: str = "AVAILABLE"


class LearningCentreResponse(BaseModel):
    track_name: str
    total_modules: int
    modules: list[LearningModuleItem]
