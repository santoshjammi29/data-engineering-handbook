# Gap analysis

| Severity | Path | Issue | Reproduction | Correction | Verification | Status |
| --- | --- | --- | --- | --- | --- | --- |
| High | src/handbook/runner.py | The runner cleaned every table in default and reused session configuration | Read the cleanup loop on the baseline revision and its mock test expecting DROP TABLE default | Use a child session and unique temporary database per run | Check the scoped statement and rerun all T2 notebooks | Implemented |
| High | src/handbook/generators/mod10.py | Recipe 105 matched stale updates and only asserted shared totals | Inspect the old MERGE assignments and count/total assertions | Guard updates by event sequence and assert every Silver and Gold data row plus the quarantined payload | Replay duplicates and apply an older event against local Delta | Implemented in the generator and regenerated |
| Medium | src/handbook/audit.py | Generated descriptions could be read as execution records and did not enforce an AST signal for T3 | Read baseline docs/verification.md and tier consistency conditions | Describe eligibility and reject false T3 labels | Check generated report drift and exercise local CLI selection | Implemented |
| Medium | databricks.yml; resources/ | Bundle syntax validation gives no managed-service runtime evidence | Run handbook validate --target bundle without deploying | Add separately authorized workspace test profiles with result capture | Exercise dev-target managed features in a disposable workspace | Open. No workspace execution in this batch |

The [coverage matrix](COVERAGE_MATRIX.json) records catalog membership and the evidence level for each item. This is a targeted stabilization audit. It does not characterize the semantic correctness of every lesson, platform integration or imported project.
