# 03 · From Git to production with Nexus

[Guide](README.md) · Previous [Provisioning](02-provision.md) · Next [Operations](04-operations.md)

## What happens to a change?

A developer updates PDF generation on a short-lived branch. A pull request into protected main runs unit tests, secret scanning and review. The trusted build packages the merged commit. Keep untrusted PR jobs separate from production credentials.

```mermaid
flowchart TD
    A[Reviewed commit] --> B[Build worker image]
    B --> C[Scan image and create SBOM]
    C --> D{Policy passed?}
    D -->|No| E[Fix and review]
    E --> A
    D -->|Yes| F[Publish to Nexus]
    F --> G[DEV and TEST]
    G --> H[Acceptance]
    H --> I{Release approved?}
    I -->|Hold| J[Resolve open risks]
    I -->|Yes| K[Production canary]
    K --> L{Jobs healthy?}
    L -->|Yes| M[Complete rollout]
    L -->|No| N[Pause and recover]
```

**Build once, deploy many.** Record the commit, build ID, image digest, software bill of materials (SBOM), test results and change ID. Promote that digest across environments. Inject endpoints and runtime identity separately. A tag such as 2.4.2 is convenient for humans but can move unless protected.

## Nexus Repository Manager

```mermaid
flowchart TD
    A[Build agent] -->|Read packages| G[Maven group]
    G --> H[Internal hosted releases]
    G --> P[Proxy cache]
    P -->|Cache miss| U[Approved upstream]
    A -->|Publish release| H
    A -->|Push image| D[Docker hosted]
    K[Cluster] -->|Pull by digest| D
```

A **hosted** repository stores internal packages. A **proxy** caches packages from a configured source. A **group** gives consumers a single read endpoint for compatible repositories. Publish to the correct hosted repository. Keep mutable development snapshots separate from immutable releases.

| Symptom | What to check |
|---|---|
| 401 on download | Credential validity, configured repository identifier and authentication |
| 403 on publish | Publisher role and target repository |
| 404 for a dependency | Coordinates, version, group membership and publication record |
| Release rejected | Format, snapshot policy and attempted overwrite |
| Builds slow down | Proxy health, upstream availability, cache and blob storage capacity |

Repository operators should monitor storage, rehearse consistent database and blob-store recovery, and check retention rules against active and recovery releases before cleanup.

## Which gate answers which question?

| Review | Question |
|---|---|
| SonarQube quality gate | Does changed code meet quality and coverage criteria? |
| Fortify or Checkmarx static analysis | Does source analysis flag security weaknesses? |
| Secret scan | Were credentials committed? If real, revoke and rotate them. |
| Software composition analysis | Are direct or transitive components affected by advisories or license restrictions? |
| Infrastructure and container checks | Does the actual build include risky configuration or outdated packages? |
| Acceptance test | Can an authorized user retrieve the correct statement without duplicate jobs? |

## Azure Pipelines exercise

Run the [offline lab](05-lab.md) as a CI test. This step assumes a Linux agent with Python 3 and a repository checkout.

```yaml
steps:
  - checkout: self
  - bash: |
      set -euo pipefail
      python3 -m unittest -v test_rollout.py
    workingDirectory: dataops-cicd/banking-core-infrastructure
    displayName: Test rollout verification logic
```

Passing these tests validates the checker. A real release also needs fresh inventory from the target environment. Configure independent approvals, allowed branches and change checks on protected Azure DevOps resources. Limit who can edit those controls.

## Database changes travel with the app

For a new document reference, add a nullable column first. Review the DACPAC deployment report for unexpected drops or table rebuilds. Release a worker compatible with both schemas, backfill historical rows, reconcile counts and switch readers. Remove the old column in a later approved release after the rollback window. Restoring an old database blindly could erase newer customer activity.

[Azure YAML example](../modules/01_azure_devops_yaml_pipelines/azure-pipelines.yml) · [DACPAC pipeline](../modules/02_sql_server_database_devops/azure-pipelines-dacpac.yml) · [Promotion whiteboard](../../assets/whiteboards/lakehouse_cicd_promotion_lifecycle_architecture.webp)

[Sonatype repository types](https://help.sonatype.com/en/repository-types.html) · [Azure approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals)
