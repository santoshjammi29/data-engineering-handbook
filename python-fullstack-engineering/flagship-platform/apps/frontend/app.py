"""Streamlit Control Centre UI covering all 20 Banking Platform modules (ADR-001)."""

from __future__ import annotations

from datetime import UTC, date, datetime
from decimal import Decimal

import streamlit as st

from banking_platform.config import PlatformSettings
from banking_platform.schemas import (
    AccessApprovalCreate,
    AIAssistantQuery,
    DatabricksJobTriggerRequest,
    DQCheckRequest,
    IncidentCreate,
    JobTemplateRunRequest,
    PipelineRunRequest,
    Principal,
    ReconciliationRequest,
    ReleaseCreate,
    Role,
    SQLQueryRequest,
    TransactionIngestRequest,
)
from banking_platform.services import BankingPlatformService

MODULES: list[str] = [
    "01. Platform Overview",
    "02. Data Source Administration",
    "03. Customer & Account Explorer",
    "04. Transaction Ingestion",
    "05. Pipeline Configuration",
    "06. Pipeline Execution & Monitoring",
    "07. SQL Analytics Workspace",
    "08. Python / PySpark Workspace",
    "09. Databricks Job Administration",
    "10. Data Quality Management",
    "11. Financial Reconciliation",
    "12. Metadata & Lineage Graph",
    "13. Operational Exception Management",
    "14. Release & Change Management",
    "15. Access & Maker-Checker Approvals",
    "16. Audit Event Explorer",
    "17. Platform Observability",
    "18. Cost & Performance Analytics",
    "19. Governed AI Assistant",
    "20. Learning & Documentation Centre",
]


@st.cache_resource
def get_service() -> BankingPlatformService:
    svc = BankingPlatformService(PlatformSettings())
    svc.seed_from_synthetic()
    return svc


def render_control_centre() -> None:
    st.set_page_config(
        page_title="Banking Data Engineering & Intelligence Platform",
        layout="wide",
    )
    svc = get_service()

    st.sidebar.title("BDEIP Control Centre")
    selected_role = st.sidebar.selectbox(
        "Active RBAC Role",
        options=[r.value for r in Role],
        index=4,
    )
    principal = Principal(
        actor_id=f"ui-{selected_role.lower()}@example.com",
        role=Role(selected_role),
        assigned_customer_ids=("CUST-000001", "CUST-000002"),
        correlation_id="CORR-STREAMLIT-UI",
    )
    selection = st.sidebar.radio("Platform Modules (20)", MODULES)

    st.title(selection)

    if selection == MODULES[0]:
        overview = svc.get_overview(principal)
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Customers", overview.customers_count)
        c2.metric("Accounts", overview.accounts_count)
        c3.metric("Transactions", overview.transactions_count)
        c4.metric("Audit Chain Valid", "PASS" if overview.audit_chain_valid else "TAMPERED")
        st.json(overview.model_dump(mode="json"))

    elif selection == MODULES[1]:
        st.dataframe([r.model_dump(mode="json") for r in svc.list_data_sources(principal)])

    elif selection == MODULES[2]:
        st.subheader("Customers (PII masked for non-admin/auditor roles)")
        st.dataframe([c.model_dump(mode="json") for c in svc.list_customers(principal, limit=25)])
        st.subheader("Accounts")
        st.dataframe([a.model_dump(mode="json") for a in svc.list_accounts(principal, limit=25)])

    elif selection == MODULES[3]:
        with st.form("ingest_tx"):
            idem = st.text_input("Idempotency Key", value="IDEM-UI-0001")
            acc = st.text_input("Account ID", value="ACC-0000001")
            tx_type = st.selectbox("Type", ["CREDIT", "DEBIT", "FEE", "REVERSAL"])
            amt = st.text_input("Amount (Decimal)", value="125.50")
            ccy = st.selectbox("Currency", ["GBP", "EUR", "USD"])
            submitted = st.form_submit_button("Ingest Transaction")
            if submitted:
                rec = svc.ingest_transaction(
                    principal,
                    TransactionIngestRequest(
                        idempotency_key=idem,
                        account_id=acc,
                        tx_type=tx_type,
                        amount=Decimal(amt),
                        currency=ccy,
                        business_date=date(2026, 1, 15),
                        event_timestamp=datetime.now(UTC),
                    ),
                )
                st.success(f"Transaction {rec.transaction_id} (deduplicated={rec.deduplicated})")

    elif selection == MODULES[4]:
        st.dataframe([p.model_dump(mode="json") for p in svc.list_pipelines(principal)])

    elif selection == MODULES[5]:
        if st.button("Execute bronze_transactions_ingest"):
            run = svc.execute_pipeline(
                principal,
                PipelineRunRequest(
                    pipeline_name="bronze_transactions_ingest",
                    business_date=date(2026, 1, 15),
                ),
            )
            st.success(f"Run {run.run_id}: {run.status}")
        st.dataframe([r.model_dump(mode="json") for r in svc.list_pipeline_runs(principal)])

    elif selection == MODULES[6]:
        sql = st.text_area(
            "Read-Only DuckDB SQL",
            value="SELECT currency, COUNT(*) AS tx_count FROM transactions GROUP BY currency",
        )
        if st.button("Run Read-Only Query"):
            res = svc.run_readonly_sql(principal, SQLQueryRequest(sql=sql, max_rows=50))
            st.dataframe(res.rows)

    elif selection == MODULES[7]:
        template = st.selectbox("Approved Job Template", svc.list_job_templates())
        if st.button("Run Approved Template"):
            res = svc.run_job_template(
                principal,
                JobTemplateRunRequest(template_name=template, business_date=date(2026, 1, 15)),
            )
            st.json(res.model_dump(mode="json"))

    elif selection == MODULES[8]:
        job_key = st.text_input("Databricks Job Key", value="lakehouse_daily_medallion")
        if st.button("Trigger Databricks Job"):
            run = svc.trigger_databricks_job(
                principal,
                DatabricksJobTriggerRequest(job_key=job_key, business_date=date(2026, 1, 15)),
            )
            st.json(run.model_dump(mode="json"))

    elif selection == MODULES[9]:
        st.dataframe([r.model_dump(mode="json") for r in svc.list_dq_rules()])
        if st.button("Run DQ Check"):
            res = svc.run_dq_check(principal, DQCheckRequest(business_date=date(2026, 1, 15)))
            st.json(res.model_dump(mode="json"))

    elif selection == MODULES[10]:
        src_val = st.text_input("Source Total", value="180971.52")
        tgt_val = st.text_input("Target Total", value="180971.52")
        if st.button("Evaluate Reconciliation"):
            rec = svc.run_reconciliation(
                principal,
                ReconciliationRequest(
                    business_date=date(2026, 1, 15),
                    source_amounts=[Decimal(src_val)],
                    target_amounts=[Decimal(tgt_val)],
                ),
            )
            st.json(rec.model_dump(mode="json"))

    elif selection == MODULES[11]:
        graph = svc.get_lineage_graph(principal)
        st.subheader("Nodes")
        st.dataframe([n.model_dump(mode="json") for n in graph.nodes])
        st.subheader("Edges")
        st.dataframe([e.model_dump(mode="json") for e in graph.edges])

    elif selection == MODULES[12]:
        if st.button("Log Synthetic SEV-3 Incident"):
            inc = svc.create_incident(
                principal,
                IncidentCreate(
                    severity="SEV-3",
                    category="LATENCY",
                    summary="Synthetic alert logged from Control Centre UI",
                ),
            )
            st.success(f"Opened {inc.incident_id}")
        st.dataframe([i.model_dump(mode="json") for i in svc.list_incidents(principal)])

    elif selection == MODULES[13]:
        if st.button("Submit Synthetic Release v1.1.0"):
            rel = svc.create_release(
                principal,
                ReleaseCreate(
                    version="v1.1.0",
                    component="medallion-pipeline",
                    change_summary="Add Decimal FX control total check",
                    change_ticket="CHG-1042",
                ),
            )
            st.success(f"Submitted {rel.release_id}")
        st.dataframe([r.model_dump(mode="json") for r in svc.list_releases(principal)])

    elif selection == MODULES[14]:
        if st.button("Create Access Approval Request"):
            apr = svc.request_access_approval(
                principal,
                AccessApprovalCreate(
                    target_user="analyst_1@example.com",
                    requested_role=Role.DATA_ENGINEER,
                    resource="dataset://banking/gold/reconciliation",
                    justification="Temporary quarter-end audit investigation.",
                ),
            )
            st.info(f"Created {apr.approval_id} (requires distinct checker != {apr.maker_id})")

    elif selection == MODULES[15]:
        verification = svc.verify_audit_chain(principal)
        st.json(verification.model_dump(mode="json"))
        st.dataframe(
            [e.model_dump(mode="json") for e in svc.list_audit_events(principal, limit=50)]
        )

    elif selection == MODULES[16]:
        st.json(svc.get_observability(principal).model_dump(mode="json"))

    elif selection == MODULES[17]:
        costs = svc.get_cost_analytics(principal)
        st.metric("Total Estimated Cost (USD)", f"${costs.total_estimated_cost_usd}")
        st.dataframe([i.model_dump(mode="json") for i in costs.items])

    elif selection == MODULES[18]:
        prompt = st.text_input("Ask Governed AI Assistant", value="How does maker-checker work?")
        if st.button("Submit Query"):
            res = svc.query_governed_ai(principal, AIAssistantQuery(prompt=prompt))
            st.json(res.model_dump(mode="json"))

    elif selection == MODULES[19]:
        centre = svc.get_learning_centre()
        st.dataframe([m.model_dump(mode="json") for m in centre.modules])


if __name__ == "__main__":
    render_control_centre()
