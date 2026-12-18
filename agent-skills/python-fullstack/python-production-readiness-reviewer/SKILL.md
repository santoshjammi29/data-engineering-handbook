---
name: python-production-readiness-reviewer
description: Evaluate services, data pipelines, and releases against banking SRE, observability, resilience, DR (DORA), FinOps, and operational runbook readiness gates.
---

# Python Production Readiness Reviewer (`python-production-readiness-reviewer`)

## Purpose
Evaluate services, data pipelines, and releases against banking SRE, observability, resilience, DR (DORA), FinOps, and operational runbook readiness gates.

## Activation Criteria
Trigger prior to major production go-live, DR GameDay planning, or when auditing `runbooks/`, `flagship-platform/`, and `infrastructure/`.

## Required Inputs
Target service/pipeline, SLO definitions, IaC manifests, observability config, and mapped runbooks.

## Step-by-Step Workflow
1. Verify health probes (`/health/live`, `/health/ready`), graceful `SIGTERM` shutdown, resource limits, and HPA/PDB settings.
2. Verify observability: OpenTelemetry traces/metrics, correlated JSON logs with PII redaction, and SLO error-budget burn alerts.
3. Verify data & financial resilience: idempotency keys, transactional outbox, WAP/Quarantine gates, and automated reconciliation.
4. Verify every critical failure mode maps to a numbered runbook (`RB-01`..`RB-50`) in `docs/troubleshooting/README.md`.
5. Verify FinOps tagging (`domain`, `env`, `cost_center`, `owner`) and tested BCDR RPO/RTO procedures.

## Coding & Documentation Standards
Evidence-based sign-off only; never mark a control 'Passed' without verifying the live code, manifest, or test output.

## Security Requirements
Confirm non-root containers, read-only root filesystems, NetworkPolicies, Cosign signatures, and zero static secrets.

## Validation Commands
```bash
uv run pytest -q
uv run python scripts/validate_track.py
```

## Output Conventions
Production Readiness Review (PRR) checklist with Go / Conditional-Go / No-Go verdict and tracked remediation items.

## Definition of Done
All Tier-0/Tier-1 readiness gates verified with concrete evidence and linked runbooks.

## Common Mistakes to Avoid
Accepting untested DR plans; alerting on raw CPU instead of SLO burn rates; missing rollback triggers on canary deployments.

## References
`../../runbooks/README.md`, `../../docs/troubleshooting/README.md`, `../../PRODUCTION_BEST_PRACTICES.md`
