# ServiceNow / SM9 Change Management & Maker-Checker Gates

In Tier-1 banking environments, production promotions require auditable segregation of duties (`CTRL-04`, `CTRL-30`):

1. **Maker (Engineer)**: Opens PR, passes automated CI/SAST/SBOM gates, attaches test evidence and rollback plan to a ServiceNow/SM9 Normal or Standard Change Request (`CHG00xxxxx`).
2. **Checker (Independent Approver / CAB)**: Cannot be the same principal as the Maker (`maker_id != checker_id`). Verifies test results, risk assessment, and maintenance window.
3. **Automated Pipeline Gate**: CD workflow queries the ITSM API to confirm the change ticket is in `Implement` state and within the approved window before deploying to `prod`.
4. **Post-Implementation Closure**: Pipeline posts deployment digest, SLO health snapshot, and reconciliation status back to the change record and closes it with audit evidence.
