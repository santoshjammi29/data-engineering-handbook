"""FastAPI REST API for the Banking Data Engineering & Intelligence Platform (all 20 modules)."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from uuid import uuid4

from fastapi import Depends, FastAPI, Header, HTTPException, Request, Response, status
from fastapi.responses import JSONResponse

from banking_platform.config import PlatformSettings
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
    LineageGraph,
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
    SQLQueryRequest,
    SQLQueryResult,
    TransactionIngestRequest,
    TransactionRecord,
)
from banking_platform.security import (
    AuthorizationError,
    MakerCheckerViolationError,
    UnsafeSQLError,
    decode_access_token,
)
from banking_platform.services import BankingPlatformService


def create_app(
    settings: PlatformSettings | None = None,
    *,
    auto_seed: bool = True,
) -> FastAPI:
    """Build a configured FastAPI application instance."""
    resolved_settings = settings or PlatformSettings()
    service = BankingPlatformService(settings=resolved_settings)
    if auto_seed:
        service.seed_from_synthetic()

    api = FastAPI(
        title="Banking Data Engineering & Intelligence Platform API",
        version="1.0.0",
        description="Governed 20-module banking data engineering & intelligence API.",
    )
    api.state.settings = resolved_settings
    api.state.service = service

    @api.middleware("http")
    async def correlation_id_middleware(
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        corr_id = request.headers.get("X-Correlation-ID") or f"CORR-{uuid4().hex[:12].upper()}"
        request.state.correlation_id = corr_id
        response = await call_next(request)
        response.headers["X-Correlation-ID"] = corr_id
        return response

    @api.exception_handler(AuthorizationError)
    async def handle_authz_error(_request: Request, exc: AuthorizationError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_403_FORBIDDEN,
            content={"error": "FORBIDDEN", "detail": str(exc)},
        )

    @api.exception_handler(MakerCheckerViolationError)
    async def handle_maker_checker_error(
        _request: Request, exc: MakerCheckerViolationError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_403_FORBIDDEN,
            content={"error": "MAKER_CHECKER_VIOLATION", "detail": str(exc)},
        )

    @api.exception_handler(UnsafeSQLError)
    async def handle_unsafe_sql_error(_request: Request, exc: UnsafeSQLError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"error": "UNSAFE_SQL", "detail": str(exc)},
        )

    @api.exception_handler(KeyError)
    async def handle_not_found_error(_request: Request, exc: KeyError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"error": "NOT_FOUND", "detail": str(exc)},
        )

    @api.exception_handler(ValueError)
    async def handle_value_error(_request: Request, exc: ValueError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"error": "BAD_REQUEST", "detail": str(exc)},
        )

    def get_principal(
        request: Request,
        authorization: str | None = Header(default=None),
    ) -> Principal:
        if not authorization or not authorization.lower().startswith("bearer "):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Missing Bearer token.",
            )
        token = authorization.split(" ", 1)[1].strip()
        corr_id = str(getattr(request.state, "correlation_id", "CORR-API"))
        try:
            return decode_access_token(token, resolved_settings, correlation_id=corr_id)
        except AuthorizationError as exc:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=str(exc),
            ) from exc

    # --- Health & Readiness ---
    @api.get("/health", tags=["Health"])
    def health() -> dict[str, str]:
        return {"status": "ok", "environment": resolved_settings.env}

    @api.get("/ready", tags=["Health"])
    def ready() -> dict[str, object]:
        return {"ready": True, "modules": 20}

    # --- Module 1: Platform Overview ---
    @api.get("/api/v1/overview", response_model=PlatformOverview, tags=["01-Overview"])
    def get_overview(principal: Principal = Depends(get_principal)) -> PlatformOverview:  # noqa: B008
        return service.get_overview(principal)

    # --- Module 2: Data Source Administration ---
    @api.get(
        "/api/v1/data-sources",
        response_model=list[DataSourceRecord],
        tags=["02-DataSources"],
    )
    def list_data_sources(
        principal: Principal = Depends(get_principal),  # noqa: B008
    ) -> list[DataSourceRecord]:
        return service.list_data_sources(principal)

    @api.post(
        "/api/v1/data-sources",
        response_model=DataSourceRecord,
        status_code=status.HTTP_201_CREATED,
        tags=["02-DataSources"],
    )
    def register_data_source(
        payload: DataSourceCreate,
        principal: Principal = Depends(get_principal),  # noqa: B008
    ) -> DataSourceRecord:
        return service.register_data_source(principal, payload)

    # --- Module 3: Synthetic Customer & Account Explorer ---
    @api.get(
        "/api/v1/customers",
        response_model=list[CustomerRecord],
        tags=["03-CustomersAccounts"],
    )
    def list_customers(
        limit: int = 50,
        principal: Principal = Depends(get_principal),  # noqa: B008
    ) -> list[CustomerRecord]:
        return service.list_customers(principal, limit=limit)

    @api.get(
        "/api/v1/customers/{customer_id}",
        response_model=CustomerRecord,
        tags=["03-CustomersAccounts"],
    )
    def get_customer(
        customer_id: str,
        principal: Principal = Depends(get_principal),  # noqa: B008
    ) -> CustomerRecord:
        return service.get_customer(principal, customer_id)

    @api.get(
        "/api/v1/accounts",
        response_model=list[AccountRecord],
        tags=["03-CustomersAccounts"],
    )
    def list_accounts(
        customer_id: str | None = None,
        limit: int = 50,
        principal: Principal = Depends(get_principal),  # noqa: B008
    ) -> list[AccountRecord]:
        return service.list_accounts(principal, customer_id=customer_id, limit=limit)

    # --- Module 4: Transaction Ingestion ---
    @api.post(
        "/api/v1/transactions",
        response_model=TransactionRecord,
        tags=["04-Transactions"],
    )
    def ingest_transaction(
        payload: TransactionIngestRequest,
        principal: Principal = Depends(get_principal),  # noqa: B008
    ) -> TransactionRecord:
        return service.ingest_transaction(principal, payload)

    # --- Module 5: Pipeline Configuration ---
    @api.get(
        "/api/v1/pipelines",
        response_model=list[PipelineConfigRecord],
        tags=["05-Pipelines"],
    )
    def list_pipelines(
        principal: Principal = Depends(get_principal),  # noqa: B008
    ) -> list[PipelineConfigRecord]:
        return service.list_pipelines(principal)

    @api.post(
        "/api/v1/pipelines",
        response_model=PipelineConfigRecord,
        status_code=status.HTTP_201_CREATED,
        tags=["05-Pipelines"],
    )
    def configure_pipeline(
        payload: PipelineConfigCreate,
        principal: Principal = Depends(get_principal),  # noqa: B008
    ) -> PipelineConfigRecord:
        return service.configure_pipeline(principal, payload)

    # --- Module 6: Pipeline Execution & Monitoring ---
    @api.post(
        "/api/v1/pipeline-runs",
        response_model=PipelineRunRecord,
        status_code=status.HTTP_201_CREATED,
        tags=["06-PipelineRuns"],
    )
    def execute_pipeline(
        payload: PipelineRunRequest,
        principal: Principal = Depends(get_principal),  # noqa: B008
    ) -> PipelineRunRecord:
        return service.execute_pipeline(principal, payload)

    @api.get(
        "/api/v1/pipeline-runs",
        response_model=list[PipelineRunRecord],
        tags=["06-PipelineRuns"],
    )
    def list_pipeline_runs(
        principal: Principal = Depends(get_principal),  # noqa: B008
    ) -> list[PipelineRunRecord]:
        return service.list_pipeline_runs(principal)

    # --- Module 7: SQL Analytics Workspace ---
    @api.post("/api/v1/sql/query", response_model=SQLQueryResult, tags=["07-SQLWorkspace"])
    def run_sql_query(
        payload: SQLQueryRequest,
        principal: Principal = Depends(get_principal),  # noqa: B008
    ) -> SQLQueryResult:
        return service.run_readonly_sql(principal, payload)

    # --- Module 8: Python / PySpark Execution Workspace ---
    @api.get("/api/v1/jobs/templates", response_model=list[str], tags=["08-JobTemplates"])
    def list_job_templates(
        _principal: Principal = Depends(get_principal),  # noqa: B008
    ) -> list[str]:
        return service.list_job_templates()

    @api.post(
        "/api/v1/jobs/execute",
        response_model=JobTemplateRunResult,
        tags=["08-JobTemplates"],
    )
    def run_job_template(
        payload: JobTemplateRunRequest,
        principal: Principal = Depends(get_principal),  # noqa: B008
    ) -> JobTemplateRunResult:
        return service.run_job_template(principal, payload)

    # --- Module 9: Databricks Job Administration ---
    @api.post(
        "/api/v1/databricks/jobs/trigger",
        response_model=DatabricksJobRunRecord,
        tags=["09-Databricks"],
    )
    def trigger_databricks_job(
        payload: DatabricksJobTriggerRequest,
        principal: Principal = Depends(get_principal),  # noqa: B008
    ) -> DatabricksJobRunRecord:
        return service.trigger_databricks_job(principal, payload)

    @api.get(
        "/api/v1/databricks/jobs/runs",
        response_model=list[DatabricksJobRunRecord],
        tags=["09-Databricks"],
    )
    def list_databricks_runs(
        principal: Principal = Depends(get_principal),  # noqa: B008
    ) -> list[DatabricksJobRunRecord]:
        return service.list_databricks_runs(principal)

    # --- Module 10: Data Quality Management ---
    @api.get("/api/v1/dq/rules", response_model=list[DQRuleRecord], tags=["10-DataQuality"])
    def list_dq_rules(
        _principal: Principal = Depends(get_principal),  # noqa: B008
    ) -> list[DQRuleRecord]:
        return service.list_dq_rules()

    @api.post("/api/v1/dq/check", response_model=DQCheckResult, tags=["10-DataQuality"])
    def run_dq_check(
        payload: DQCheckRequest,
        principal: Principal = Depends(get_principal),  # noqa: B008
    ) -> DQCheckResult:
        return service.run_dq_check(principal, payload)

    # --- Module 11: Financial Reconciliation ---
    @api.post(
        "/api/v1/reconciliations",
        response_model=ReconciliationRecord,
        tags=["11-Reconciliation"],
    )
    def run_reconciliation(
        payload: ReconciliationRequest,
        principal: Principal = Depends(get_principal),  # noqa: B008
    ) -> ReconciliationRecord:
        return service.run_reconciliation(principal, payload)

    # --- Module 12: Metadata & Lineage Graph ---
    @api.get("/api/v1/lineage", response_model=LineageGraph, tags=["12-Lineage"])
    def get_lineage(principal: Principal = Depends(get_principal)) -> LineageGraph:  # noqa: B008
        return service.get_lineage_graph(principal)

    # --- Module 13: Operational Exception Management ---
    @api.post(
        "/api/v1/incidents",
        response_model=IncidentRecord,
        status_code=status.HTTP_201_CREATED,
        tags=["13-Incidents"],
    )
    def create_incident(
        payload: IncidentCreate,
        principal: Principal = Depends(get_principal),  # noqa: B008
    ) -> IncidentRecord:
        return service.create_incident(principal, payload)

    @api.get("/api/v1/incidents", response_model=list[IncidentRecord], tags=["13-Incidents"])
    def list_incidents(
        principal: Principal = Depends(get_principal),  # noqa: B008
    ) -> list[IncidentRecord]:
        return service.list_incidents(principal)

    # --- Module 14: Release & Change Management ---
    @api.post(
        "/api/v1/releases",
        response_model=ReleaseRecord,
        status_code=status.HTTP_201_CREATED,
        tags=["14-Releases"],
    )
    def create_release(
        payload: ReleaseCreate,
        principal: Principal = Depends(get_principal),  # noqa: B008
    ) -> ReleaseRecord:
        return service.create_release(principal, payload)

    @api.get("/api/v1/releases", response_model=list[ReleaseRecord], tags=["14-Releases"])
    def list_releases(
        principal: Principal = Depends(get_principal),  # noqa: B008
    ) -> list[ReleaseRecord]:
        return service.list_releases(principal)

    # --- Module 15: User Access & Maker-Checker Approvals ---
    @api.post(
        "/api/v1/approvals",
        response_model=AccessApprovalRecord,
        status_code=status.HTTP_201_CREATED,
        tags=["15-Approvals"],
    )
    def request_access_approval(
        payload: AccessApprovalCreate,
        principal: Principal = Depends(get_principal),  # noqa: B008
    ) -> AccessApprovalRecord:
        return service.request_access_approval(principal, payload)

    @api.post(
        "/api/v1/approvals/{approval_id}/decision",
        response_model=AccessApprovalRecord,
        tags=["15-Approvals"],
    )
    def decide_access_approval(
        approval_id: str,
        payload: AccessApprovalDecision,
        principal: Principal = Depends(get_principal),  # noqa: B008
    ) -> AccessApprovalRecord:
        return service.decide_access_approval(principal, approval_id, payload)

    # --- Module 16: Audit Event Explorer ---
    @api.get("/api/v1/audit/events", response_model=list[AuditEventRecord], tags=["16-Audit"])
    def list_audit_events(
        limit: int = 100,
        principal: Principal = Depends(get_principal),  # noqa: B008
    ) -> list[AuditEventRecord]:
        return service.list_audit_events(principal, limit=limit)

    @api.get("/api/v1/audit/verify", response_model=AuditChainVerification, tags=["16-Audit"])
    def verify_audit_chain(
        principal: Principal = Depends(get_principal),  # noqa: B008
    ) -> AuditChainVerification:
        return service.verify_audit_chain(principal)

    # --- Module 17: Platform Observability ---
    @api.get(
        "/api/v1/observability",
        response_model=ObservabilitySnapshot,
        tags=["17-Observability"],
    )
    def get_observability(
        principal: Principal = Depends(get_principal),  # noqa: B008
    ) -> ObservabilitySnapshot:
        return service.get_observability(principal)

    # --- Module 18: Cost & Performance Analytics (FinOps) ---
    @api.get("/api/v1/finops/costs", response_model=CostAnalyticsSnapshot, tags=["18-FinOps"])
    def get_cost_analytics(
        principal: Principal = Depends(get_principal),  # noqa: B008
    ) -> CostAnalyticsSnapshot:
        return service.get_cost_analytics(principal)

    # --- Module 19: Governed AI Assistant ---
    @api.post("/api/v1/ai/query", response_model=AIAssistantResponse, tags=["19-GovernedAI"])
    def query_governed_ai(
        payload: AIAssistantQuery,
        principal: Principal = Depends(get_principal),  # noqa: B008
    ) -> AIAssistantResponse:
        return service.query_governed_ai(principal, payload)

    # --- Module 20: Learning & Documentation Centre ---
    @api.get("/api/v1/learning", response_model=LearningCentreResponse, tags=["20-Learning"])
    def get_learning_centre(
        _principal: Principal = Depends(get_principal),  # noqa: B008
    ) -> LearningCentreResponse:
        return service.get_learning_centre()

    return api


app = create_app(auto_seed=False)
