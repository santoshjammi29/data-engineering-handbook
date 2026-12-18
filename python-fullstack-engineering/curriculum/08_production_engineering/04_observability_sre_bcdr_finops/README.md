# 08.04 — Observability, SRE, BC/DR, Chaos Engineering & FinOps

> **Navigation:** [Level 08](../README.md) · [← Banking Controls](../03_banking_controls_and_regulations/README.md) · [Level 09 →](../../09_staff_principal_architecture/README.md)

## Objectives
- Emit structured JSON logs with **structlog** using automatic PII redaction processors (compatible with Azure Monitor / Sentinel / Loki).
- Propagate W3C **OpenTelemetry** `traceparent` headers across distributed calls.
- Define **SLIs**, **SLOs**, **error budgets**, and multi-window **burn-rate alerts** (Prometheus / Grafana style).
- Verify **BC/DR** compliance against **RTO** and **RPO** targets, practice controlled **chaos fault injection**, and measure **FinOps** unit economics.

## Runnable Examples

```bash
uv run python curriculum/08_production_engineering/04_observability_sre_bcdr_finops/observability_sre_bcdr_finops.py
```

Functions in [`observability_sre_bcdr_finops.py`](observability_sre_bcdr_finops.py):
1. `example_structlog_pii_redaction_logger` — Configures a real `structlog` processor chain that redacts sensitive fields into clean JSON logs.
2. `example_otel_traceparent_propagation` — Generates and parses a W3C Trace Context `traceparent` header for distributed tracing.
3. `example_slo_error_budget_and_burn_rate` — Calculates remaining 30-day error budget and flags fast burn-rate paging alerts.
4. `example_bcdr_rto_rpo_verifier` — Validates a disaster recovery drill's measured RTO and RPO against Tier-1 banking tolerances.
5. `example_chaos_fault_injection_and_finops` — Runs a bounded fault-injection test and computes cost per 1M transactions in `Decimal`.
