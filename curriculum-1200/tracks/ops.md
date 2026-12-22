# Azure DevOps and platform engineering

> Track ID: `ops` · Source reference: `Azure_DevOps_200.pdf` · **20 modules** · **200 concepts** · **40 interview drills** · **20 advanced cases**

Return to [Curriculum 1200 Index](../README.md).

## Modules

- [`ops-01` Git internals](#ops-01-git-internals)
- [`ops-02` Branching and recovery](#ops-02-branching-and-recovery)
- [`ops-03` Shell automation](#ops-03-shell-automation)
- [`ops-04` Azure Pipelines YAML](#ops-04-azure-pipelines-yaml)
- [`ops-05` Variables and templates](#ops-05-variables-and-templates)
- [`ops-06` Release gates](#ops-06-release-gates)
- [`ops-07` Builds and artifacts](#ops-07-builds-and-artifacts)
- [`ops-08` Testing and supply chain](#ops-08-testing-and-supply-chain)
- [`ops-09` Docker builds](#ops-09-docker-builds)
- [`ops-10` Containers and registries](#ops-10-containers-and-registries)
- [`ops-11` Kubernetes objects](#ops-11-kubernetes-objects)
- [`ops-12` Kubernetes operations](#ops-12-kubernetes-operations)
- [`ops-13` Terraform workflow](#ops-13-terraform-workflow)
- [`ops-14` Terraform state and modules](#ops-14-terraform-state-and-modules)
- [`ops-15` Bicep and ARM](#ops-15-bicep-and-arm)
- [`ops-16` Ansible automation](#ops-16-ansible-automation)
- [`ops-17` Identity and networks](#ops-17-identity-and-networks)
- [`ops-18` Database and data releases](#ops-18-database-and-data-releases)
- [`ops-19` Observability and SLOs](#ops-19-observability-and-slos)
- [`ops-20` Incident and recovery practice](#ops-20-incident-and-recovery-practice)

## ops-01 — Git internals

### Concepts

#### ops-001 (#1): Repository

Initializes versioned metadata for a working directory. *(p. 3)*

```bash
git init
```

#### ops-002 (#2): Working tree

Reports changes outside or inside the index. *(p. 3)*

```bash
git status --short
```

#### ops-003 (#3): Unstaged diff

Shows edits since staging. *(p. 3)*

```bash
git diff
```

#### ops-004 (#4): Selective staging

Chooses individual changes for the next snapshot. *(p. 3)*

```bash
git add -p
```

#### ops-005 (#5): Index diff

Reviews exactly what the next commit contains. *(p. 3)*

```bash
git diff --cached
```

#### ops-006 (#6): Commit

Records a named checkpoint of staged work. *(p. 3)*

```bash
git commit -m "Add load validation"
```

#### ops-007 (#7): Object identity

Resolves a reference to its current object ID. *(p. 3)*

```bash
git rev-parse HEAD
```

#### ops-008 (#8): Tree inspection

Lists files recorded in a specific revision. *(p. 3)*

```bash
git ls-tree -r HEAD
```

#### ops-009 (#9): Parent graph

Shows how branches and merges relate. *(p. 3)*

```bash
git log --graph --oneline --all
```

#### ops-010 (#10): Remote tracking

Refreshes remote references without merging local edits. *(p. 3)*

```bash
git fetch origin
```

### Interview Drills

- **`ops-01-q1` (p. 3):** What is the difference between staged and committed work?
  - **Answer:** The index is a candidate snapshot. A commit records that snapshot with metadata and parent history.
- **`ops-01-q2` (p. 3):** How do you inspect the next commit?
  - **Answer:** Run git diff --cached and check git status for accidental untracked omissions.

### Advanced Case: Build input integrity

- **Symptom:** A developer cannot reproduce a binary identified by the correct commit.
- **Diagnostic Check:** Compare tracked inputs, ignored generated files, submodule revisions and dependency locks against a clean checkout.
- **Decision & Trade-off:** Build from an isolated checkout with declared inputs and persist the toolchain version.
- **Acceptance Test:** Two clean runs agree on the declared artifact contents or explicitly documented nondeterministic fields.

## ops-02 — Branching and recovery

### Concepts

#### ops-011 (#11): Short-lived branch

Isolates a small change for trunk-based delivery. *(p. 4)*

```bash
git switch -c fix/timeout
```

#### ops-012 (#12): Common ancestor

Finds the starting point for comparing divergent histories. *(p. 4)*

```bash
git merge-base HEAD origin/main
```

#### ops-013 (#13): Change scope

Shows files changed since the common ancestor. *(p. 4)*

```bash
git diff --name-only origin/main...HEAD
```

#### ops-014 (#14): Fast-forward

Allows integration only when no merge commit is needed. *(p. 4)*

```bash
git merge --ff-only origin/main
```

#### ops-015 (#15): Rebase

Replays private branch changes onto a newer base. *(p. 4)*

```bash
git rebase origin/main
```

#### ops-016 (#16): Conflict recovery

Returns to the pre-rebase state during a stopped rebase. *(p. 4)*

```bash
git rebase --abort
```

#### ops-017 (#17): Cherry-pick

Applies one selected commit to the current branch. *(p. 4)*

```bash
git cherry-pick "$FIX"
```

#### ops-018 (#18): Reversal

Creates an inverse change for a selected commit. *(p. 4)*

```bash
git revert "$BAD"
```

#### ops-019 (#19): Reflog

Lists local reference movements for recovery. *(p. 4)*

```bash
git reflog -10
```

#### ops-020 (#20): Release tag

Creates an annotated version reference. *(p. 4)*

```bash
git tag -a v1.2.0 -m "Release 1.2"
```

### Interview Drills

- **`ops-02-q1` (p. 4):** Why revert a shared commit instead of resetting main?
  - **Answer:** Revert records a compensating commit and preserves history that other developers already use.
- **`ops-02-q2` (p. 4):** Which branch strategy reduces merge conflicts?
  - **Answer:** Integrate small reviewed changes frequently. Keep incomplete functionality behind tested controls.

### Advanced Case: Selective rollback

- **Symptom:** Two features shipped together but only one causes errors.
- **Diagnostic Check:** Trace dependency commits and reproduce the failure on a temporary branch with the suspected change reverted.
- **Decision & Trade-off:** Revert the smallest coherent unit on shared history. Include any schema or configuration compatibility requirement.
- **Acceptance Test:** The regression test passes and the unrelated feature remains usable.

## ops-03 — Shell automation

### Concepts

#### ops-021 (#21): Strict handling

Enables early exit, unset-variable checks and pipeline failure propagation. *(p. 5)*

```bash
set -euo pipefail
```

#### ops-022 (#22): Required parameter

Stops a script when a required variable is absent or empty. *(p. 5)*

```bash
"${ENV:?environment required}"
```

#### ops-023 (#23): Default argument

Chooses a fallback for missing input. *(p. 5)*

```bash
target=${1:-dev}
```

#### ops-024 (#24): Safe quoting

Preserves arguments containing spaces or wildcards. *(p. 5)*

```bash
printf '%s\n' "$target"
```

#### ops-025 (#25): Temporary directory

Allocates an isolated workspace. *(p. 5)*

```bash
work=$(mktemp -d)
```

#### ops-026 (#26): Exit hook

Runs a defined cleanup function when the shell exits. *(p. 5)*

```bash
trap cleanup EXIT
```

#### ops-027 (#27): Command check

Detects missing dependencies before deployment. *(p. 5)*

```bash
command -v terraform
```

#### ops-028 (#28): Status handling

Exits with a clear status if verification fails. *(p. 5)*

```bash
verify_release || exit 1
```

#### ops-029 (#29): JSON extraction

Rejects missing or false fields with jq exit status. *(p. 5)*

```bash
jq -er '.version' manifest.json
```

#### ops-030 (#30): Bounded network wait

Limits total time for an application health probe. *(p. 5)*

```bash
curl -fsS --max-time 5 "$HEALTH_URL"
```

### Interview Drills

- **`ops-03-q1` (p. 5):** Why did a broken producer appear successful?
  - **Answer:** Bash normally reports the last pipeline status. Use pipefail and inspect expected nonzero outcomes explicitly.
- **`ops-03-q2` (p. 5):** Why quote command variables?
  - **Answer:** Unquoted values may split into multiple arguments or expand wildcard characters.

### Advanced Case: Masked pipeline failure

- **Symptom:** A producer exits nonzero while a logging process returns success.
- **Diagnostic Check:** Capture individual pipeline statuses immediately after an isolated test failure.
- **Decision & Trade-off:** Enable pipefail and distinguish expected nonzero results from genuine errors. Preserve the failing status through cleanup.
- **Acceptance Test:** A failing producer fails the job even when log collection succeeds.

## ops-04 — Azure Pipelines YAML

Projects: [`project-04`](../projects-and-labs.md#project-04)

### Concepts

#### ops-031 (#31): CI trigger

Starts a build for matching branch pushes. *(p. 6)*

```yaml
trigger: [main]
```

#### ops-032 (#32): Path filter

Limits CI to relevant file changes. *(p. 6)*

```yaml
paths: { include: [src/**] }
```

#### ops-033 (#33): Agent image

Chooses the hosted environment. *(p. 6)*

```yaml
pool: { vmImage: ubuntu-latest }
```

#### ops-034 (#34): Stage

Groups a major release phase. *(p. 6)*

```yaml
- stage: Build
```

#### ops-035 (#35): Job

Defines a unit assigned to an agent. *(p. 6)*

```yaml
- job: UnitTests
```

#### ops-036 (#36): Checkout

Materializes the repository in an agent workspace. *(p. 6)*

```yaml
- checkout: self
```

#### ops-037 (#37): Script step

Runs a shell command as one task. *(p. 6)*

```yaml
- bash: python -m pytest
```

#### ops-038 (#38): Task version

Pins an Azure task to its major version. *(p. 6)*

```yaml
- task: PublishTestResults@2
```

#### ops-039 (#39): Dependency

Waits on named upstream stages or jobs. *(p. 6)*

```yaml
dependsOn: [Build, Test]
```

#### ops-040 (#40): Job timeout

Limits execution in minutes. *(p. 6)*

```yaml
timeoutInMinutes: 30
```

### Interview Drills

- **`ops-04-q1` (p. 6):** Why does a job start before its sibling finishes?
  - **Answer:** Jobs without explicit dependencies can run concurrently if agents are available.
- **`ops-04-q2` (p. 6):** Where do job files go after an agent changes?
  - **Answer:** Publish required build outputs explicitly. A later agent may have a separate workspace.

### Advanced Case: Untrusted build separation

- **Symptom:** A pull request executes a pipeline template used for publishing.
- **Diagnostic Check:** Trace which agent pool, variable groups and service connections are available to unreviewed changes.
- **Decision & Trade-off:** Run validation with minimal permissions and promote only reviewed immutable artifacts through protected deployment jobs.
- **Acceptance Test:** An unapproved test branch can build but has no release credentials or target authorization.

## ops-05 — Variables and templates

### Concepts

#### ops-041 (#41): Typed input

Declares a validated template argument. *(p. 7)*

```yaml
- { name: env, type: string, default: dev }
```

#### ops-042 (#42): Compile-time value

Resolves a parameter while expanding the pipeline. *(p. 7)*

```yaml
${{ parameters.env }}
```

#### ops-043 (#43): Runtime variable

Evaluates a variable when the execution graph runs. *(p. 7)*

```yaml
$[variables['Build.SourceBranch']]
```

#### ops-044 (#44): Macro expansion

Substitutes a variable before a task starts. *(p. 7)*

```yaml
$(Build.BuildId)
```

#### ops-045 (#45): Variable group

References centrally managed settings. *(p. 7)*

```yaml
- group: app-dev
```

#### ops-046 (#46): Template inclusion

Imports reusable steps from a YAML file. *(p. 7)*

```yaml
- template: steps/test.yml
```

#### ops-047 (#47): Conditional inclusion

Adds steps only for selected template inputs. *(p. 7)*

```yaml
- ${{ if eq(parameters.env, 'dev') }}:
```

#### ops-048 (#48): Logging command

Sets a variable for later tasks in the same job. *(p. 7)*

```bash
echo "##vso[task.setvariable variable=rev]42"
```

#### ops-049 (#49): Named output

Publishes a variable from a named step. *(p. 7)*

```bash
echo "##vso[task.setvariable variable=rev;isOutput=true]42"
```

#### ops-050 (#50): Dependent output

Reads an upstream job output through its step name. *(p. 7)*

```yaml
$[dependencies.Build.outputs['meta.rev']]
```

### Interview Drills

- **`ops-05-q1` (p. 7):** Why is a runtime value absent in template expansion?
  - **Answer:** Templates expand before scripts run. Use a named output and a runtime dependency expression.
- **`ops-05-q2` (p. 7):** Why avoid secrets in template parameters?
  - **Answer:** Template expansion can expose parameter values in the compiled configuration. Use protected secret inputs.

### Advanced Case: Output scoping

- **Symptom:** A release deploys an empty version after stages were reorganized.
- **Diagnostic Check:** Check the producing step name, output flag, stage dependency and expression evaluation time.
- **Decision & Trade-off:** Expose a named output through explicit dependencies and reject a missing version before contacting deployment targets.
- **Acceptance Test:** A missing output blocks deployment and a valid output matches the original artifact manifest.

## ops-06 — Release gates

Projects: [`project-04`](../projects-and-labs.md#project-04) · Verified Labs: [`lab-09`](../projects-and-labs.md#lab-09)

### Concepts

#### ops-051 (#51): Success condition

Runs only when required dependencies succeed. *(p. 8)*

```yaml
condition: succeeded()
```

#### ops-052 (#52): Failure branch

Collects evidence after an unsuccessful dependency. *(p. 8)*

```yaml
condition: failed()
```

#### ops-053 (#53): Cleanup condition

Requests cleanup even after failure or cancellation. *(p. 8)*

```yaml
condition: always()
```

#### ops-054 (#54): Branch condition

Restricts release logic to successful main builds. *(p. 8)*

```yaml
condition: and(succeeded(),eq(variables['Build.SourceBranch'],'refs/heads/main'))
```

#### ops-055 (#55): Deployment job

Tracks deployments against an environment. *(p. 8)*

```yaml
- deployment: DeployApi
```

#### ops-056 (#56): Environment target

Associates deployment with protected resource history. *(p. 8)*

```yaml
environment: prod
```

#### ops-057 (#57): Single deployment

Runs a deployment lifecycle once per target. *(p. 8)*

```yaml
strategy: { runOnce: { deploy: { steps: [] } } }
```

#### ops-058 (#58): Exclusive lock behavior

Queues runs in order when an exclusive lock check exists. *(p. 8)*

```yaml
lockBehavior: sequential
```

#### ops-059 (#59): Manual validation

Pauses an agentless job for operator review. *(p. 8)*

```yaml
- task: ManualValidation@1
```

#### ops-060 (#60): Change evidence

Captures the exact revision linked to a change ticket. *(p. 8)*

```bash
git show -s --format='%H %s' HEAD
```

### Interview Drills

- **`ops-06-q1` (p. 8):** Can a YAML condition alone enforce production approval?
  - **Answer:** Administrators should protect the target environment and service connection with checks outside editable pipeline code.
- **`ops-06-q2` (p. 8):** What prevents two simultaneous deployments?
  - **Answer:** Configure a protected exclusive lock and choose a queue policy that matches the release sequence.

### Advanced Case: Approval drift

- **Symptom:** An approved environment receives a newer artifact than the one reviewed.
- **Diagnostic Check:** Compare approval evidence with the resolved artifact digest and environment revision.
- **Decision & Trade-off:** Bind release approval to an immutable candidate and invalidate approval after any candidate change.
- **Acceptance Test:** Replacing the candidate forces a fresh review before production access.

## ops-07 — Builds and artifacts

Projects: [`project-09`](../projects-and-labs.md#project-09)

### Concepts

#### ops-061 (#61): Clean dependencies

Reconstructs a Node project from its lockfile. *(p. 9)*

```bash
npm ci
```

#### ops-062 (#62): Python isolation

Creates a local dependency environment. *(p. 9)*

```bash
python -m venv .venv
```

#### ops-063 (#63): Python package

Produces distribution artifacts from project metadata. *(p. 9)*

```bash
python -m build
```

#### ops-064 (#64): .NET restore

Uses a committed dependency graph without modifying it. *(p. 9)*

```bash
dotnet restore --locked-mode
```

#### ops-065 (#65): Release compilation

Compiles production configuration after restore. *(p. 9)*

```bash
dotnet build -c Release --no-restore
```

#### ops-066 (#66): Version stamp

Records source identity beside output files. *(p. 9)*

```bash
git rev-parse HEAD > dist/revision.txt
```

#### ops-067 (#67): Integrity manifest

Records artifact digests for later comparison. *(p. 9)*

```bash
sha256sum dist/*.whl > sums.txt
```

#### ops-068 (#68): Integrity verification

Checks artifact bytes against a trusted manifest. *(p. 9)*

```bash
sha256sum -c sums.txt
```

#### ops-069 (#69): Pipeline publishing

Stores files for downstream jobs. *(p. 9)*

```yaml
- publish: dist
  artifact: app
```

#### ops-070 (#70): Artifact retrieval

Downloads the same build output for deployment. *(p. 9)*

```yaml
- download: current
  artifact: app
```

### Interview Drills

- **`ops-07-q1` (p. 9):** How do you prevent environment drift between test and production?
  - **Answer:** Build once, record integrity and provenance, then promote the verified artifact with separate environment settings.
- **`ops-07-q2` (p. 9):** Is a checksum sufficient to prove origin?
  - **Answer:** Only if the expected value comes from a trusted source. Verify provenance independently.

### Advanced Case: Reproducible builds

- **Symptom:** An unchanged source revision now generates different dependency contents.
- **Diagnostic Check:** Compare lockfiles, package sources, base digests and build timestamps between runs.
- **Decision & Trade-off:** Pin dependency inputs and separate expected timestamp metadata from content verification. Maintain a scheduled update process.
- **Acceptance Test:** A clean rebuild resolves the same dependency inventory and passes provenance checks.

## ops-08 — Testing and supply chain

Projects: [`project-10`](../projects-and-labs.md#project-10)

### Concepts

#### ops-071 (#71): Unit testing

Runs fast checks and emits portable test results. *(p. 10)*

```bash
pytest -q --junitxml=tests.xml
```

#### ops-072 (#72): Coverage threshold

Fails when measured coverage falls below a chosen floor. *(p. 10)*

```bash
coverage report --fail-under=85
```

#### ops-073 (#73): Static analysis

Examines source patterns without running the application. *(p. 10)*

```bash
ruff check src
```

#### ops-074 (#74): SonarQube gate

Waits for the configured quality gate after analysis. *(p. 10)*

```bash
sonar-scanner -Dsonar.qualitygate.wait=true
```

#### ops-075 (#75): Secret screening

Checks tracked history for accidental credentials with redacted output. *(p. 10)*

```bash
gitleaks git --redact
```

#### ops-076 (#76): Package advisory audit

Compares locked dependencies with published advisories. *(p. 10)*

```bash
npm audit --audit-level=high
```

#### ops-077 (#77): Dependency tracing

Finds why a package appears in the dependency graph. *(p. 10)*

```bash
npm explain lodash
```

#### ops-078 (#78): SBOM

Inventories software components in a build. *(p. 10)*

```bash
syft dir:. -o spdx-json > sbom.json
```

#### ops-079 (#79): Image policy

Reports severe known package findings in a locally built image. *(p. 10)*

```bash
trivy image --exit-code 1 --severity HIGH,CRITICAL app:dev
```

#### ops-080 (#80): Signature verification

Validates an image reference against a trusted public key. *(p. 10)*

```bash
cosign verify --key cosign.pub "$IMAGE"
```

### Interview Drills

- **`ops-08-q1` (p. 10):** A scanner flags a transitive library. What next?
  - **Answer:** Identify the dependency owner, evaluate the affected runtime, update the parent or lockfile and rerun tests and scans.
- **`ops-08-q2` (p. 10):** A credential was committed. Is deletion enough?
  - **Answer:** Revoke or rotate the exposed credential immediately and follow the incident process for history and logs.

### Advanced Case: Advisory triage

- **Symptom:** A high-severity dependency finding appears in a production image.
- **Diagnostic Check:** Identify the installed package version, dependency path, affected runtime and vendor-fixed release.
- **Decision & Trade-off:** Upgrade the owning dependency, rerun tests and rebuild the image. Record owner and expiry for any approved temporary exception.
- **Acceptance Test:** The rebuilt digest passes the policy and application smoke tests.

## ops-09 — Docker builds

### Concepts

#### ops-081 (#81): Base image

Provides the starting filesystem and runtime. *(p. 11)*

```text
FROM python:3.12-slim
```

#### ops-082 (#82): Named build stage

Separates compilation from runtime packaging. *(p. 11)*

```text
FROM golang:1.25 AS build
```

#### ops-083 (#83): Working directory

Defines the base path for subsequent commands. *(p. 11)*

```text
WORKDIR /app
```

#### ops-084 (#84): Dependency layer

Copies dependency specifications independently. *(p. 11)*

```text
COPY requirements.txt .
```

#### ops-085 (#85): Install layer

Installs dependencies during image construction. *(p. 11)*

```text
RUN pip install --no-cache-dir -r requirements.txt
```

#### ops-086 (#86): Stage transfer

Moves only selected compiled artifacts into a final image. *(p. 11)*

```text
COPY --from=build /out/api /app/api
```

#### ops-087 (#87): Runtime identity

Selects an unprivileged numeric user with suitable file permissions. *(p. 11)*

```text
USER 10001
```

#### ops-088 (#88): Port metadata

Documents a listening port without publishing it. *(p. 11)*

```text
EXPOSE 8080
```

#### ops-089 (#89): Exec entrypoint

Starts the process directly for signal delivery. *(p. 11)*

```text
ENTRYPOINT ["/app/api"]
```

#### ops-090 (#90): Build tag

Labels a local image using the source revision. *(p. 11)*

```bash
docker build -t app:"$(git rev-parse --short HEAD)" .
```

### Interview Drills

- **`ops-09-q1` (p. 11):** Why does changing one Python file reinstall packages?
  - **Answer:** Copy dependency manifests before source code so application edits preserve the install layer.
- **`ops-09-q2` (p. 11):** Why use a multi-stage container build?
  - **Answer:** Keep compilation dependencies out of the final runtime image and copy only required artifacts.

### Advanced Case: Layer invalidation

- **Symptom:** A one-line application edit triggers a full dependency install.
- **Diagnostic Check:** Compare build cache hits before and after editing only an application file.
- **Decision & Trade-off:** Copy lockfiles before application code and reduce the build context. Keep credential material outside image layers.
- **Acceptance Test:** An app-only edit reuses the dependency layer and a lockfile edit invalidates it.

## ops-10 — Containers and registries

### Concepts

#### ops-091 (#91): Local inventory

Shows images and their known repository digests. *(p. 12)*

```bash
docker images --digests
```

#### ops-092 (#92): Runtime inspection

Reads the effective configured user. *(p. 12)*

```bash
docker inspect app:dev --format '{{.Config.User}}'
```

#### ops-093 (#93): Local port binding

Publishes a container only on loopback. *(p. 12)*

```bash
docker run -p 127.0.0.1:8080:8080 app:dev
```

#### ops-094 (#94): Read-only root

Prevents changes to the image filesystem during execution. *(p. 12)*

```bash
docker run --read-only app:dev
```

#### ops-095 (#95): Memory limit

Bounds container memory consumption. *(p. 12)*

```bash
docker run --memory=512m app:dev
```

#### ops-096 (#96): CPU limit

Caps CPU allocation for a local experiment. *(p. 12)*

```bash
docker run --cpus=1 app:dev
```

#### ops-097 (#97): Resource view

Reports a point-in-time usage sample. *(p. 12)*

```bash
docker stats --no-stream
```

#### ops-098 (#98): Log tail

Restricts diagnosis to recent output. *(p. 12)*

```bash
docker logs --tail 50 api
```

#### ops-099 (#99): Registry authentication

Uses an existing Azure identity to access ACR. *(p. 12)*

```bash
az acr login --name labregistry
```

#### ops-100 (#100): Registry catalogue

Lists accessible repositories in ACR. *(p. 12)*

```bash
az acr repository list -n labregistry
```

### Interview Drills

- **`ops-10-q1` (p. 12):** Why does the same tag run different code on two hosts?
  - **Answer:** Tags can move and caches can differ. Resolve and deploy a verified immutable digest.
- **`ops-10-q2` (p. 12):** A process fails on a read-only root. Why?
  - **Answer:** Find legitimate temporary writes and provide a narrowly scoped writable mount.

### Advanced Case: Registry immutability

- **Symptom:** Two clusters running the same tag report different dependencies.
- **Diagnostic Check:** Resolve the workload image digest and platform-specific manifest on each cluster.
- **Decision & Trade-off:** Promote the signed immutable image reference and preserve the build manifest for each target architecture.
- **Acceptance Test:** A fresh rollout resolves the reviewed digest on every intended platform.

## ops-11 — Kubernetes objects

### Concepts

#### ops-101 (#101): Context

Identifies the cluster configuration currently selected. *(p. 13)*

```bash
kubectl config current-context
```

#### ops-102 (#102): Namespace

Scopes names and many access controls. *(p. 13)*

```bash
kubectl get pods -n lab
```

#### ops-103 (#103): Deployment

Reconciles stateless replicas through ReplicaSets. *(p. 13)*

```bash
kubectl get deployments -n lab
```

#### ops-104 (#104): ReplicaSet

Maintains a desired count of matching pods. *(p. 13)*

```bash
kubectl get rs -n lab
```

#### ops-105 (#105): Pod

Schedules tightly coupled containers together. *(p. 13)*

```bash
kubectl describe pod api -n lab
```

#### ops-106 (#106): Service

Provides a stable network identity for selected backends. *(p. 13)*

```bash
kubectl describe svc api -n lab
```

#### ops-107 (#107): EndpointSlice

Records addresses for service backends. *(p. 13)*

```bash
kubectl get endpointslices -n lab
```

#### ops-108 (#108): Ingress

Describes HTTP routing implemented by a controller. *(p. 13)*

```bash
kubectl get ingress -n lab
```

#### ops-109 (#109): StatefulSet

Maintains stable pod identities and ordered lifecycle rules. *(p. 13)*

```bash
kubectl get statefulsets -n lab
```

#### ops-110 (#110): Persistent claim

Requests storage matching declared requirements. *(p. 13)*

```bash
kubectl get pvc -n lab
```

### Interview Drills

- **`ops-11-q1` (p. 13):** A Service has no endpoints. Where do you start?
  - **Answer:** Compare its selector with pod labels, then inspect readiness and EndpointSlices in the same namespace.
- **`ops-11-q2` (p. 13):** Why isolate namespaces?
  - **Answer:** They separate names and many access controls. Enforce network and workload policies separately.

### Advanced Case: Selector overlap

- **Symptom:** A service sends production traffic to preview pods.
- **Diagnostic Check:** Compare selectors, EndpointSlice addresses and pod ownership for both revisions.
- **Decision & Trade-off:** Use explicit route labels and separate preview services. Evaluate the transition before changing selectors.
- **Acceptance Test:** Endpoint membership contains only ready pods from the intended release.

## ops-12 — Kubernetes operations

Projects: [`project-09`](../projects-and-labs.md#project-09)

### Concepts

#### ops-111 (#111): Readiness probe

Removes unready pods from normal service traffic. *(p. 14)*

```yaml
readinessProbe: { httpGet: { path: /ready, port: 8080 } }
```

#### ops-112 (#112): Liveness probe

Restarts a container after repeated health failures. *(p. 14)*

```yaml
livenessProbe: { httpGet: { path: /live, port: 8080 } }
```

#### ops-113 (#113): Startup probe

Delays other probes until initialization succeeds. *(p. 14)*

```yaml
startupProbe: { tcpSocket: { port: 8080 }, failureThreshold: 30 }
```

#### ops-114 (#114): Resource request

Guides scheduler placement using expected capacity. *(p. 14)*

```yaml
requests: { cpu: 250m, memory: 256Mi }
```

#### ops-115 (#115): Resource limit

Bounds use and can cause throttling or memory termination. *(p. 14)*

```yaml
limits: { cpu: "1", memory: 512Mi }
```

#### ops-116 (#116): Autoscaling

Adjusts desired replicas using configured metrics. *(p. 14)*

```bash
kubectl get hpa -n lab
```

#### ops-117 (#117): Rollout status

Waits for a deployment to finish progressing. *(p. 14)*

```bash
kubectl rollout status deployment/api -n lab --timeout=120s
```

#### ops-118 (#118): Revision history

Lists retained deployment changes. *(p. 14)*

```bash
kubectl rollout history deployment/api -n lab
```

#### ops-119 (#119): Previous logs

Reads the preceding crashed container instance. *(p. 14)*

```bash
kubectl logs api -n lab --previous
```

#### ops-120 (#120): Event chronology

Orders scheduling and health events by creation. *(p. 14)*

```bash
kubectl get events -n lab --sort-by=.metadata.creationTimestamp
```

### Interview Drills

- **`ops-12-q1` (p. 14):** Why does a pod restart during initial model loading?
  - **Answer:** A liveness probe may fire before startup finishes. Add a measured startup budget and separate readiness.
- **`ops-12-q2` (p. 14):** Why can a healthy process receive no traffic?
  - **Answer:** A failed readiness probe can exclude it while liveness continues to pass.

### Advanced Case: Rollout capacity deadlock

- **Symptom:** New pods remain pending while old replicas cannot terminate.
- **Diagnostic Check:** Compare scheduling events, quota, node headroom and unavailable versus surge limits.
- **Decision & Trade-off:** Provision temporary headroom or reduce surge within availability constraints. Keep minimum serving capacity explicit.
- **Acceptance Test:** A staged rollout progresses without violating the minimum ready replica count.

## ops-13 — Terraform workflow

### Concepts

#### ops-121 (#121): Initialization

Configures the backend and downloads required providers. *(p. 15)*

```bash
terraform init
```

#### ops-122 (#122): Format gate

Checks consistent syntax formatting in nested modules. *(p. 15)*

```bash
terraform fmt -check -recursive
```

#### ops-123 (#123): Validation

Checks internal configuration consistency. *(p. 15)*

```bash
terraform validate
```

#### ops-124 (#124): Provider graph

Lists provider dependencies of modules and state. *(p. 15)*

```bash
terraform providers
```

#### ops-125 (#125): Saved plan

Previews changes and stores proposed actions. *(p. 15)*

```bash
terraform plan -out=review.tfplan
```

#### ops-126 (#126): Plan review

Displays a saved plan for authorized review. *(p. 15)*

```bash
terraform show review.tfplan
```

#### ops-127 (#127): Approved apply

Executes a previously reviewed plan in the selected environment. *(p. 15)*

```bash
terraform apply review.tfplan
```

#### ops-128 (#128): Output value

Reads one named nonsecret output. *(p. 15)*

```bash
terraform output service_url
```

#### ops-129 (#129): Dependency graph

Exports infrastructure relationships in DOT format. *(p. 15)*

```bash
terraform graph > graph.dot
```

#### ops-130 (#130): Detailed exit code

Distinguishes no change, error and pending change as 0, 1 and 2. *(p. 15)*

```bash
terraform plan -detailed-exitcode
```

### Interview Drills

- **`ops-13-q1` (p. 15):** Why apply a saved plan instead of generating one after approval?
  - **Answer:** It binds deployment to reviewed actions. Protect the plan because it may include sensitive values.
- **`ops-13-q2` (p. 15):** What does exit code 2 mean in a detailed plan?
  - **Answer:** Pending changes were detected. A CI wrapper must distinguish this from a planning error.

### Advanced Case: Stale infrastructure plan

- **Symptom:** A reviewed plan becomes obsolete after another change applies.
- **Diagnostic Check:** Compare backend identity, state serial, target inputs and plan creation time.
- **Decision & Trade-off:** Serialize changes per environment and regenerate a plan after intervening state changes. Reapprove if the action set changes.
- **Acceptance Test:** The applied change list matches the signed-off plan and the next plan is clean.

## ops-14 — Terraform state and modules

### Concepts

#### ops-131 (#131): Remote backend

Stores shared state in a configured Azure storage backend. *(p. 16)*

```text
terraform {
  backend "azurerm" {}
}
```

#### ops-132 (#132): State inventory

Lists managed resource addresses. *(p. 16)*

```bash
terraform state list
```

#### ops-133 (#133): State lock wait

Waits for concurrent activity without disabling coordination. *(p. 16)*

```bash
terraform plan -lock-timeout=5m
```

#### ops-134 (#134): Drift assessment

Previews changes to recorded state from remote objects. *(p. 16)*

```bash
terraform plan -refresh-only
```

#### ops-135 (#135): Input variable

Declares a typed module interface. *(p. 16)*

```text
variable "region" { type = string }
```

#### ops-136 (#136): Local value

Names an expression reused inside a module. *(p. 16)*

```text
locals { prefix = "lab-${var.region}" }
```

#### ops-137 (#137): Module call

Instantiates a reusable infrastructure definition. *(p. 16)*

```text
module "net" { source = "./modules/net" }
```

#### ops-138 (#138): Stable instances

Keys resource instances by durable names. *(p. 16)*

```text
for_each = toset(["dev","test"])
```

#### ops-139 (#139): Dependency override

Declares ordering when no value reference expresses it. *(p. 16)*

```text
depends_on = [module.net]
```

#### ops-140 (#140): Moved declaration

Preserves resource identity across a module rename. *(p. 16)*

```text
moved {
  from = module.old
  to = module.net
}
```

### Interview Drills

- **`ops-14-q1` (p. 16):** An address changes after refactoring. Must the resource be recreated?
  - **Answer:** Use a moved block mapping the old address to the new one and inspect the plan for replacement.
- **`ops-14-q2` (p. 16):** Does a sensitive output disappear from state?
  - **Answer:** No. Secure the backend, plans and logs independently of console masking.

### Advanced Case: State address migration

- **Symptom:** Reordering a list proposes replacement of healthy resources.
- **Diagnostic Check:** Map old numeric addresses to stable business keys and inspect the planned action for each object.
- **Decision & Trade-off:** Move addresses explicitly before changing resource configuration. Keep the backend protected and locked.
- **Acceptance Test:** No unplanned delete or replacement remains in the reviewed plan.

## ops-15 — Bicep and ARM

### Concepts

#### ops-141 (#141): Target scope

Sets the deployment boundary for a file. *(p. 17)*

```text
targetScope = 'resourceGroup'
```

#### ops-142 (#142): Typed parameter

Accepts an environment-specific value. *(p. 17)*

```text
param prefix string
```

#### ops-143 (#143): Default location

Uses the resource group location if not overridden. *(p. 17)*

```text
param location string = resourceGroup().location
```

#### ops-144 (#144): Allowed values

Restricts an input to approved options. *(p. 17)*

```text
@allowed(['dev','prod'])
param env string
```

#### ops-145 (#145): Secure input

Marks a parameter as sensitive in deployment history. *(p. 17)*

```text
@secure()
param password string
```

#### ops-146 (#146): Derived name

Combines a prefix with a deterministic scope suffix. *(p. 17)*

```text
var n = '${prefix}${uniqueString(resourceGroup().id)}'
```

#### ops-147 (#147): Existing resource

References a deployed vault by name. *(p. 17)*

```text
resource kv 'Microsoft.KeyVault/vaults@2023-07-01' existing = { name: vaultName }
```

#### ops-148 (#148): Output contract

Returns a resource ID to another deployment. *(p. 17)*

```text
output vaultId string = kv.id
```

#### ops-149 (#149): Compile

Translates Bicep into an ARM template. *(p. 17)*

```bash
az bicep build --file main.bicep
```

#### ops-150 (#150): Preview

Shows expected resource changes for a target group. *(p. 17)*

```bash
az deployment group what-if -g lab -f main.bicep
```

### Interview Drills

- **`ops-15-q1` (p. 17):** What does an existing declaration do?
  - **Answer:** It references an existing resource for names, IDs or properties without creating a duplicate.
- **`ops-15-q2` (p. 17):** Why validate a template before applying it?
  - **Answer:** Catch invalid resource shapes and scope mismatches, then review live differences separately.

### Advanced Case: Scope mismatch

- **Symptom:** A template validation passes but the target resource belongs to another group.
- **Diagnostic Check:** Inspect fully resolved resource IDs and the deployment principal's authorized scopes.
- **Decision & Trade-off:** Use explicit module scopes and typed resource references. Avoid inferring a subscription from the operator's local context.
- **Acceptance Test:** Preview and smoke tests resolve the intended resource IDs in each environment.

## ops-16 — Ansible automation

### Concepts

#### ops-151 (#151): Inventory groups

Shows the host grouping used for targeting. *(p. 18)*

```bash
ansible-inventory -i hosts --graph
```

#### ops-152 (#152): Connectivity check

Verifies Ansible can execute Python on authorized lab hosts. *(p. 18)*

```bash
ansible lab -i hosts -m ansible.builtin.ping
```

#### ops-153 (#153): Syntax validation

Checks playbook parsing before execution. *(p. 18)*

```bash
ansible-playbook site.yml --syntax-check
```

#### ops-154 (#154): Dry run

Simulates supported module operations. *(p. 18)*

```bash
ansible-playbook site.yml --check --limit lab
```

#### ops-155 (#155): Rolling batches

Limits hosts changed concurrently by a play. *(p. 18)*

```yaml
serial: 2
```

#### ops-156 (#156): Package convergence

Ensures an approved package is installed. *(p. 18)*

```yaml
ansible.builtin.package: { name: nginx, state: present }
```

#### ops-157 (#157): Configuration template

Renders host-specific content on a managed node. *(p. 18)*

```yaml
ansible.builtin.template: { src: app.j2, dest: /etc/app.conf }
```

#### ops-158 (#158): Handler notification

Requests a handler only when the task changes state. *(p. 18)*

```yaml
notify: Reload service
```

#### ops-159 (#159): Conditional task

Uses gathered facts to select matching hosts. *(p. 18)*

```yaml
when: ansible_facts['os_family'] == 'Debian'
```

#### ops-160 (#160): Sensitive output

Suppresses sensitive task results from ordinary logs. *(p. 18)*

```yaml
no_log: true
```

### Interview Drills

- **`ops-16-q1` (p. 18):** How do you verify idempotency?
  - **Answer:** Apply to disposable hosts twice. The second run should report no unintended changes. Check mode alone is insufficient.
- **`ops-16-q2` (p. 18):** Why prefer a handler for restarts?
  - **Answer:** It runs on actual change and can consolidate multiple notifications into a single restart.

### Advanced Case: Rolling configuration failure

- **Symptom:** A service restarts across all hosts after a cosmetic template change.
- **Diagnostic Check:** Inspect rendered diffs and handler notifications on a disposable group.
- **Decision & Trade-off:** Normalize nondeterministic template values and validate configuration before rolling through small batches.
- **Acceptance Test:** A second identical run reports no unintended changes or restarts.

## ops-17 — Identity and networks

Projects: [`project-08`](../projects-and-labs.md#project-08)

### Concepts

#### ops-161 (#161): Subscription context

Shows the tenant and selected Azure subscription. *(p. 19)*

```bash
az account show --query '[tenantId,id]'
```

#### ops-162 (#162): Managed identity

Uses an identity attached to an Azure compute resource. *(p. 19)*

```bash
az login --identity --output none
```

#### ops-163 (#163): Federated connection

References an Azure service connection configured for workload federation. *(p. 19)*

```yaml
azureSubscription: lab-federated
```

#### ops-164 (#164): Role assignment

Lists role grants visible at an approved target scope. *(p. 19)*

```bash
az role assignment list --scope "$SCOPE"
```

#### ops-165 (#165): Key Vault metadata

Checks vault configuration without retrieving secrets. *(p. 19)*

```bash
az keyvault show -n labvault --query properties.enableRbacAuthorization
```

#### ops-166 (#166): Virtual network

Defines a private address space for cloud workloads. *(p. 19)*

```bash
az network vnet show -g lab -n app --query addressSpace
```

#### ops-167 (#167): Subnet

Segments network address space for related resources. *(p. 19)*

```bash
az network vnet subnet list -g lab --vnet-name app
```

#### ops-168 (#168): Network security group

Applies priority-ordered traffic rules. *(p. 19)*

```bash
az network nsg rule list -g lab --nsg-name app
```

#### ops-169 (#169): Private endpoint

Connects supported services to private network addresses. *(p. 19)*

```bash
az network private-endpoint list -g lab
```

#### ops-170 (#170): DNS mapping

Validates the application hostname resolves as expected. *(p. 19)*

```bash
nslookup lab.database.windows.net
```

### Interview Drills

- **`ops-17-q1` (p. 19):** A pipeline authenticates but receives a 403. What does that mean?
  - **Answer:** Confirm the active principal, resource scope and data-plane permissions. Authentication alone grants no resource action.
- **`ops-17-q2` (p. 19):** Why check the subscription before a deployment?
  - **Answer:** A valid identity can reach several environments. Confirm destination scope independently.

### Advanced Case: Identity-plane mismatch

- **Symptom:** The deployment can create a storage account but cannot read its objects.
- **Diagnostic Check:** Verify effective service identity, token audience, storage data roles and network route.
- **Decision & Trade-off:** Grant only the necessary data action at the approved path or container. Preserve a separate management identity.
- **Acceptance Test:** Positive access succeeds in scope and the test identity cannot read unrelated data.

## ops-18 — Database and data releases

Projects: [`project-04`](../projects-and-labs.md#project-04)

### Concepts

#### ops-171 (#171): SQL project

Builds a compatible SDK-style database project into a DACPAC. *(p. 20)*

```bash
dotnet build db.sqlproj -c Release
```

#### ops-172 (#172): Deployment report

Predicts schema changes without publishing. *(p. 20)*

```bash
SqlPackage /Action:DeployReport /SourceFile:app.dacpac "/TargetConnectionString:$DB" /OutputPath:plan.xml
```

#### ops-173 (#173): Deployment script

Generates SQL for a controlled review. *(p. 20)*

```bash
SqlPackage /Action:Script /SourceFile:app.dacpac "/TargetConnectionString:$DB" /OutputPath:change.sql
```

#### ops-174 (#174): Loss guard

Blocks supported changes flagged as potential data loss. *(p. 20)*

```text
/p:BlockOnPossibleDataLoss=True
```

#### ops-175 (#175): Drop protection

Leaves unrelated target objects in place. *(p. 20)*

```text
/p:DropObjectsNotInSource=False
```

#### ops-176 (#176): Expand phase

Adds a compatible nullable column before client migration. *(p. 20)*

```sql
ALTER TABLE Orders ADD NewCode varchar(40)
```

#### ops-177 (#177): Backfill

Fills a bounded set of rows without touching converted data. *(p. 20)*

```sql
UPDATE TOP (500) Orders SET NewCode=Code WHERE NewCode IS NULL AND Code IS NOT NULL
```

#### ops-178 (#178): Parity check

Counts remaining old values without a replacement. *(p. 20)*

```sql
SELECT COUNT(*) FROM Orders WHERE Code IS NOT NULL AND NewCode IS NULL
```

#### ops-179 (#179): ADF build validation

Checks factory artifacts through an installed build wrapper. *(p. 20)*

```bash
npm run build validate ./factory "$FACTORY_ID"
```

#### ops-180 (#180): Job bundle review

Validates Databricks deployment settings. *(p. 20)*

```bash
databricks bundle validate -t test
```

### Interview Drills

- **`ops-18-q1` (p. 20):** Can redeploying yesterday's DACPAC restore deleted values?
  - **Answer:** No. Review forward fixes or restore an isolated backup and reconcile data written after the deployment.
- **`ops-18-q2` (p. 20):** When do you remove an old column?
  - **Answer:** After every client stops using it, backfill parity is proven and the compatibility window closes.

### Advanced Case: Backward-compatible schema

- **Symptom:** Version two writes a new field while version one remains live during rollback.
- **Diagnostic Check:** Test both client versions against the expanded schema with old and new records.
- **Decision & Trade-off:** Use dual-compatible writes during transition, validate parity and postpone removal until the rollback interval closes.
- **Acceptance Test:** Both client versions can read newly committed data without silent loss.

## ops-19 — Observability and SLOs

Projects: [`project-03`](../projects-and-labs.md#project-03), [`project-07`](../projects-and-labs.md#project-07) · Verified Labs: [`lab-10`](../projects-and-labs.md#lab-10)

### Concepts

#### ops-181 (#181): Request volume

Counts traffic in regular intervals. *(p. 21)*

```sql
requests | summarize count() by bin(timestamp,5m)
```

#### ops-182 (#182): Error rate

Divides unsuccessful calls by total calls. *(p. 21)*

```sql
requests | summarize pct=100.0*countif(success==false)/count()
```

#### ops-183 (#183): Tail latency

Measures the slow end of the response distribution. *(p. 21)*

```sql
requests | summarize percentile(duration, 99)
```

#### ops-184 (#184): Release cohort

Groups failures by deployed version. *(p. 21)*

```sql
requests | summarize countif(success==false) by application_Version
```

#### ops-185 (#185): Dependency delay

Identifies high-latency downstream calls. *(p. 21)*

```sql
dependencies | summarize percentile(duration,95) by target
```

#### ops-186 (#186): Exception grouping

Ranks recurring application failures by type. *(p. 21)*

```sql
exceptions | summarize count() by type
```

#### ops-187 (#187): Trace correlation

Retrieves related requests for one operation. *(p. 21)*

```sql
requests | where operation_Id=="sample"
```

#### ops-188 (#188): Time filter

Limits an investigation to a recent interval. *(p. 21)*

```sql
requests | where timestamp>ago(15m)
```

#### ops-189 (#189): Error budget

Converts an availability goal into allowed bad minutes over 30 days. *(p. 21)*

```bash
python -c 'print(43200*(1-0.999))'
```

#### ops-190 (#190): Burn rate

Compares observed failure fraction to its allowed fraction. *(p. 21)*

```bash
python -c 'print(0.005/0.001)'
```

### Interview Drills

- **`ops-19-q1` (p. 21):** Why use the 99th percentile alongside the mean?
  - **Answer:** A severe slowdown for one customer segment can disappear in an average. Segment by operation and release.
- **`ops-19-q2` (p. 21):** How much downtime does 99.9% allow?
  - **Answer:** A 30-day time-based window allows 43.2 minutes. A request-based objective uses failed events instead.

### Advanced Case: Multi-window budget burn

- **Symptom:** One sharp spike pages operators while a slower sustained outage goes unnoticed.
- **Diagnostic Check:** Compare short and long bad-event fractions against the allowed error fraction, weighted by request count.
- **Decision & Trade-off:** Require corroboration across suitable windows for urgent pages and create a lower-priority path for sustained slow consumption.
- **Acceptance Test:** Replay a short spike, a sustained incident and a low-volume window to verify routing.

## ops-20 — Incident and recovery practice

Projects: [`project-08`](../projects-and-labs.md#project-08)

### Concepts

#### ops-191 (#191): Deployment evidence

Identifies the exact changes between two releases. *(p. 22)*

```bash
git diff --stat v1.1 v1.2
```

#### ops-192 (#192): Targeted rollback

Restores a retained Kubernetes deployment revision in the lab. *(p. 22)*

```bash
kubectl rollout undo deployment/api -n lab --to-revision=2
```

#### ops-193 (#193): Canary comparison

Separates outcomes by release before increasing traffic. *(p. 22)*

```sql
requests | summarize avg(duration) by application_Version
```

#### ops-194 (#194): Feature switch

Disables an optional code path through application configuration. *(p. 22)*

```text
ENABLE_NEW_READER=false
```

#### ops-195 (#195): Recovery verification

Checks service readiness after a change. *(p. 22)*

```bash
curl -fsS "$HEALTH_URL"
```

#### ops-196 (#196): Restore integrity

Verifies a restored database for structural consistency in a lab. *(p. 22)*

```sql
DBCC CHECKDB('Recovered') WITH NO_INFOMSGS
```

#### ops-197 (#197): RPO measurement

Measures the interval of potentially missing data. *(p. 22)*

```sql
SELECT DATEDIFF(second,@last_good, @failure)
```

#### ops-198 (#198): RTO measurement

Measures elapsed downtime until verified recovery. *(p. 22)*

```sql
SELECT DATEDIFF(second,@failure,@ready)
```

#### ops-199 (#199): Ticket linkage

Records a change identifier in version history. *(p. 22)*

```bash
git log --grep='CHG-421' --oneline
```

#### ops-200 (#200): Post-incident timeline

Orders revisions with timestamps for correlation. *(p. 22)*

```bash
git log -10 --format='%aI %h %s'
```

### Interview Drills

- **`ops-20-q1` (p. 22):** Should a failed release always trigger an immediate rollback?
  - **Answer:** Check data compatibility, side effects and migration reversibility. Prefer a forward repair if reversal would corrupt state.
- **`ops-20-q2` (p. 22):** What makes rollback testable?
  - **Answer:** Record the exact previous version, compatibility assumptions, verification query and decision owner.

### Advanced Case: Rollback after durable effects

- **Symptom:** An application release issues external requests before it fails.
- **Diagnostic Check:** Compare deployment times, durable outbox records and external receipts.
- **Decision & Trade-off:** Stop new work, reconcile completed effects and roll forward when old code cannot read the new state. Replay only confirmed gaps.
- **Acceptance Test:** No duplicate external actions occur and the recovery report accounts for every pending ID.
