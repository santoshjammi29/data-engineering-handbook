-- Run through scripts/run_all_exercises.py to load the shared fixture.
-- DuckDB uses fixed-point ROUND for values derived from DECIMAL inputs.
-- Production staged query scopes for the paid-invoice margin report
WITH stg_active_invoices AS (
    -- Step 1 & 2: Filter out non-actionable invoices BEFORE downstream joins and grouping
    SELECT
        inv.invoice_id,
        inv.tenant_id,
        inv.billing_cycle_month,
        t.organization_name,
        t.pricing_tier,
        t.contract_discount_pct
    FROM saas_billing_invoices inv
    INNER JOIN saas_tenants t ON inv.tenant_id = t.tenant_id
    WHERE inv.invoice_status = 'PAID'
),
invoice_waterfall_aggregates AS (
    -- Step 3 & 4: Aggregate line items to tenant/month grain, computing net revenue and total COGS
    SELECT
        inv.tenant_id,
        inv.organization_name,
        inv.pricing_tier,
        inv.billing_cycle_month,
        COUNT(l.line_item_id) AS total_line_items,
        SUM(l.raw_units * l.unit_rate_usd) AS gross_billed_usd,
        ROUND(SUM(l.raw_units * l.unit_rate_usd * (1.0 - inv.contract_discount_pct)), 2) AS net_billed_usd,
        ROUND(SUM(l.allocated_infra_cogs_usd), 2) AS total_cogs_usd
    FROM stg_active_invoices inv
    INNER JOIN saas_invoice_lines l ON inv.invoice_id = l.invoice_id
    GROUP BY
        inv.tenant_id,
        inv.organization_name,
        inv.pricing_tier,
        inv.billing_cycle_month,
        inv.contract_discount_pct
),
margin_evaluation AS (
    -- Step 5: Project calculated margin expressions in a separate query scope
    -- This resolves aliases so downstream steps can safely filter and sort without
    -- violating ANSI SQL logical evaluation order!
    SELECT
        tenant_id,
        organization_name,
        pricing_tier,
        billing_cycle_month,
        gross_billed_usd,
        net_billed_usd,
        total_cogs_usd,
        ROUND(net_billed_usd - total_cogs_usd, 2) AS gross_margin_usd,
        ROUND((net_billed_usd - total_cogs_usd) / NULLIF(net_billed_usd, 0.0), 4) AS effective_margin_pct
    FROM invoice_waterfall_aggregates
)
-- Step 6: Final presentation & audit threshold filtering
SELECT
    tenant_id,
    organization_name,
    pricing_tier,
    billing_cycle_month,
    net_billed_usd,
    total_cogs_usd,
    gross_margin_usd,
    effective_margin_pct,
    CASE
        WHEN effective_margin_pct >= 0.50 THEN 'HEALTHY_EXPANSION'
        WHEN effective_margin_pct >= 0.35 THEN 'STABLE_STANDARD'
        ELSE 'CRITICAL_MARGIN_EROSION'
    END AS financial_health_grade
FROM margin_evaluation
WHERE billing_cycle_month = '2024-05'
ORDER BY effective_margin_pct ASC, net_billed_usd DESC, tenant_id;
