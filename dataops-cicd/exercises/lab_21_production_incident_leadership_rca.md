# Lab 21: Production Incident Leadership, SEV-1 Command & Blameless RCA

> **Level**: `L4 (Architect / DevOps Lead)` | **Estimated Time**: 90 minutes  
> **Module Alignment**: [`modules/10_devops_leadership_and_architecture/`](../modules/10_devops_leadership_and_architecture/README.md), [`modules/13_enterprise_data_platform_production_support/`](../modules/13_enterprise_data_platform_production_support/README.md)

---

## 1. Learning Objective
Lead a simulated `SEV-1` multi-service banking data platform outage as **Incident Commander (IC)**, coordinate containment/recovery without panic-driven destructive commands, track SLI/SLO error budget burn, and author a systemic blameless RCA converting human errors into automated CI/CD gates.

## 2. Prerequisites
- Completed Labs `18`–`20`

## 3. Architecture
```mermaid
flowchart TD
    Detect["02:00 UTC SEV-1 PagerDuty"] --> IC["Assign Incident<br/>Commander + Comms Lead"]
    IC --> Contain["Contain Blast Radius (Pause<br/>Triggers, Freeze Releases)"]
    Contain --> Triage["Run 12-Step Triage + KQL Correlation"]
    Triage --> Recover["Execute Approved Rollback / PITR"]
    Recover --> RCA["48h Blameless Post-Mortem<br/>-> Automated CI Gate"]
```

## 4. Repository Files Used
- [`modules/10_devops_leadership_and_architecture/README.md`](../modules/10_devops_leadership_and_architecture/README.md)
- [`modules/13_enterprise_data_platform_production_support/azure-monitor-kql-observability.md`](../modules/13_enterprise_data_platform_production_support/azure-monitor-kql-observability.md)
- [`runbooks/15_production_deployment_rollback.md`](../reference/runbooks/15_production_deployment_rollback.md)

## 5. Step-by-Step Tasks
1. Simulate an incident scenario from `cross-service-incident-simulations.md` (e.g., Simulation 7: wrong env parameter, or Simulation 10: WIF Service Connection renamed during hotfix).
2. Draft the 15-minute Executive Stakeholder Status Update (Impact, Current Hypothesis, Containment Action, Next Update UTC).
3. Calculate monthly Error Budget burn (`SLO = 99.5%`, `28-day window`) and write a 5-Whys Blameless RCA with **at least two concrete preventive engineering controls** (CI test, Azure Policy, or KQL watchdog).

## 6. Complete Code Examples
```python
# SRE Error Budget & MTTR Calculator (Local Drill)
slo_target = 0.995
window_runs = 200
error_budget_runs = window_runs * (1 - slo_target)  # 1.0 allowed missed SLA window per 200 runs
actual_failures = 2
remaining_budget = error_budget_runs - actual_failures
print(f"Allowed missed runs: {error_budget_runs:.1f} | Remaining budget: {remaining_budget:.1f}")
if remaining_budget <= 0:
    print("POLICY TRIGGERED: Freeze risky schema/infra releases; prioritize reliability backlog.")
```

## 7. Expected Results
- Calculator demonstrates exact error-budget exhaustion threshold triggering a release freeze policy.

## 8. Common Mistakes
- IC jumping directly onto a keyboard to debug SQL instead of delegating domain triage and maintaining timeline/comms.
- Writing RCA action items like *"Engineer should be more careful next time"* instead of adding an automated CI check.

## 9. Troubleshooting
- **Alert fatigue masking real `SEV-1`**: Follow the Non-Customer-Impacting Alert Runbook in `azure-monitor-kql-observability.md`.

## 10. Completion Checklist
- [ ] Drafted IC status comms and timeline in UTC.
- [ ] Computed error budget impact and authored 2 systemic preventive controls.

## 11. Extension Challenge
Author a Technical Decision Record (`modules/10_devops_leadership_and_architecture/templates/tdr-template.md`) proposing centralized `extends:` Required Templates across 15 domain squads.

## 12. Interview Questions
1. During a `SEV-1` outage at 02:00 UTC where both SQL DWH and Power BI are failing, how do you structure the incident bridge and prevent conflicting recovery commands?
2. Explain how you use Error Budgets to resolve conflict between Product Managers pushing features and SREs demanding stability work.
