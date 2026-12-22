# Azure Data Factory

> Track ID: `adf` · Source reference: `Azure_Data_Factory_200.pdf` · **20 modules** · **200 concepts** · **40 interview drills** · **20 advanced cases**

Return to [Curriculum 1200 Index](../README.md).

## Modules

- [`adf-01` Factory components](#adf-01-factory-components)
- [`adf-02` Runtime and connectivity](#adf-02-runtime-and-connectivity)
- [`adf-03` Parameters and state](#adf-03-parameters-and-state)
- [`adf-04` String expressions](#adf-04-string-expressions)
- [`adf-05` Types and collections](#adf-05-types-and-collections)
- [`adf-06` Branch logic](#adf-06-branch-logic)
- [`adf-07` Dates and windows](#adf-07-dates-and-windows)
- [`adf-08` Dependencies and control](#adf-08-dependencies-and-control)
- [`adf-09` Lookup and metadata](#adf-09-lookup-and-metadata)
- [`adf-10` Orchestration at scale](#adf-10-orchestration-at-scale)
- [`adf-11` Copy configuration](#adf-11-copy-configuration)
- [`adf-12` Copy performance](#adf-12-copy-performance)
- [`adf-13` Incremental SQL loads](#adf-13-incremental-sql-loads)
- [`adf-14` File contracts](#adf-14-file-contracts)
- [`adf-15` REST and notifications](#adf-15-rest-and-notifications)
- [`adf-16` Trigger design](#adf-16-trigger-design)
- [`adf-17` Mapping flow expressions](#adf-17-mapping-flow-expressions)
- [`adf-18` Mapping flow transformations](#adf-18-mapping-flow-transformations)
- [`adf-19` Operations and retries](#adf-19-operations-and-retries)
- [`adf-20` Security and releases](#adf-20-security-and-releases)

## adf-01 — Factory components

### Concepts

#### adf-001 (#1): Factory

Azure resource that contains integration artifacts. *(p. 3)*

```bash
az datafactory show -g rg -n lab
```

#### adf-002 (#2): Pipeline

Named workflow of activities and dependencies. *(p. 3)*

```json
"activities":[]
```

#### adf-003 (#3): Activity

One executable step with a unique name in its scope. *(p. 3)*

```json
"name":"CopySales","type":"Copy"
```

#### adf-004 (#4): Linked service

Represents a connection to compute or data storage. *(p. 3)*

```json
"type":"LinkedServiceReference"
```

#### adf-005 (#5): Dataset

Names the location and structure used by an activity. *(p. 3)*

```json
"type":"DatasetReference"
```

#### adf-006 (#6): Integration runtime

Provides the execution or connectivity infrastructure. *(p. 3)*

```json
"type":"IntegrationRuntimeReference"
```

#### adf-007 (#7): Pipeline reference

Points a parent workflow at a reusable child. *(p. 3)*

```json
"referenceName":"Child","type": "PipelineReference"
```

#### adf-008 (#8): Trigger

Starts a workflow from a schedule or event. *(p. 3)*

```json
"type":"ScheduleTrigger"
```

#### adf-009 (#9): Annotation

Adds searchable metadata to a factory artifact. *(p. 3)*

```json
"annotations":["finance"]
```

#### adf-010 (#10): Folder

Groups related artifacts for navigation. *(p. 3)*

```json
"folder":{"name":"Landing"}
```

### Interview Drills

- **`adf-01-q1` (p. 3):** What belongs in a linked service rather than a dataset?
  - **Answer:** Keep endpoint and authentication in the service. Parameterize the table or path in the dataset.
- **`adf-01-q2` (p. 3):** Can two datasets reuse one linked service?
  - **Answer:** Yes. Keep endpoint credentials common and pass different authorized object paths to each dataset.

### Advanced Case: Connection reuse boundaries

- **Symptom:** A single factory has hundreds of near-identical connections.
- **Diagnostic Check:** Group artifacts by endpoint, authentication scope and tenant boundary.
- **Decision & Trade-off:** Parameterize paths and tables inside trusted boundaries. Keep distinct identities where policy requires isolation.
- **Acceptance Test:** A new table needs metadata only and cannot select another tenant's endpoint.

## adf-02 — Runtime and connectivity

Projects: [`project-08`](../projects-and-labs.md#project-08)

### Concepts

#### adf-011 (#11): Azure IR

Managed infrastructure for cloud data movement. *(p. 4)*

```json
"type":"Managed"
```

#### adf-012 (#12): Self-hosted IR

Customer-managed runtime for private connectivity. *(p. 4)*

```json
"type":"SelfHosted"
```

#### adf-013 (#13): Runtime binding

Routes a linked service through a named runtime. *(p. 4)*

```json
"connectVia":{"referenceName": "PrivateIR","type":"IntegrationRuntimeReference"}
```

#### adf-014 (#14): Managed network

Associates managed compute with a factory virtual network. *(p. 4)*

```json
"managedVirtualNetwork":{"referenceName": "default","type":"ManagedVirtualNetworkReference"}
```

#### adf-015 (#15): Location

Places managed compute near the data path. *(p. 4)*

```json
"location":"East US"
```

#### adf-016 (#16): SQL endpoint

Identifies the target database service. *(p. 4)*

```json
"server":"lab.database.windows.net"
```

#### adf-017 (#17): Database choice

Selects a database within the endpoint. *(p. 4)*

```json
"database":"sales"
```

#### adf-018 (#18): Storage endpoint

Identifies an ADLS Gen2 account. *(p. 4)*

```json
"url":"https://store.dfs.core.windows.net"
```

#### adf-019 (#19): DNS test

Checks name resolution on a self-hosted worker. *(p. 4)*

```bash
Resolve-DnsName lab.database.windows.net
```

#### adf-020 (#20): Reachability

Tests a network route without validating database credentials. *(p. 4)*

```bash
Test-NetConnection lab.database.windows.net -Port 1433
```

### Interview Drills

- **`adf-02-q1` (p. 4):** Which runtime reaches an on-premises database?
  - **Answer:** Deploy self-hosted nodes with a route to the source and outbound connectivity to required service endpoints.
- **`adf-02-q2` (p. 4):** How do you protect against worker loss?
  - **Answer:** Add tested self-hosted nodes where supported and validate failover with a real copy.

### Advanced Case: Worker failover

- **Symptom:** Loss of one self-hosted runtime node halts private transfers.
- **Diagnostic Check:** Run a test copy through each authorized node and compare drivers, DNS and certificates.
- **Decision & Trade-off:** Maintain matching dependencies and capacity on redundant nodes. Preserve resumable sink behavior.
- **Acceptance Test:** Take a lab node offline and confirm the workflow finishes without missing or duplicate rows.

## adf-03 — Parameters and state

### Concepts

#### adf-021 (#21): String parameter

Defines an input constant for one invocation. *(p. 5)*

```json
"table":{"type":"String","defaultValue": "pay"}
```

#### adf-022 (#22): Input reference

Reads a caller-provided value. *(p. 5)*

```text
@pipeline().parameters.table
```

#### adf-023 (#23): Global setting

Reads a factory-level constant. *(p. 5)*

```text
@pipeline().globalParameters.environment
```

#### adf-024 (#24): Dataset parameter

Resolves the value passed to a dataset. *(p. 5)*

```text
@dataset().folder
```

#### adf-025 (#25): Service parameter

Resolves a parameter inside a linked service. *(p. 5)*

```text
@linkedService().serverName
```

#### adf-026 (#26): Variable declaration

Creates mutable pipeline-scoped state. *(p. 5)*

```json
"files":{"type":"Array","defaultValue": []}
```

#### adf-027 (#27): Variable read

Retrieves the current pipeline variable. *(p. 5)*

```text
@variables('files')
```

#### adf-028 (#28): Set Variable

Replaces a value during execution. *(p. 5)*

```json
"variableName":"status","value":"ready"
```

#### adf-029 (#29): Append Variable

Adds one element to an array variable. *(p. 5)*

```json
"type":"AppendVariable"
```

#### adf-030 (#30): Child argument

Passes a resolved value into a child pipeline. *(p. 5)*

```json
"parameters":{"table":"sales"}
```

### Interview Drills

- **`adf-03-q1` (p. 5):** Why does a loop sometimes copy the wrong file?
  - **Answer:** Parallel iterations share pipeline variables. Pass the current item as an immutable child parameter.
- **`adf-03-q2` (p. 5):** How do you increment a pipeline variable?
  - **Answer:** Compute into a temporary variable first. Avoid concurrent updates to shared state.

### Advanced Case: Shared loop state

- **Symptom:** Several files land under another iteration's name.
- **Diagnostic Check:** Record item path and resolved sink path per iteration during parallel execution.
- **Decision & Trade-off:** Use immutable child parameters instead of shared variables. Serialize only truly ordered tasks.
- **Acceptance Test:** Random iteration delays never change file-to-target mapping.

## adf-04 — String expressions

### Concepts

#### adf-031 (#31): Concatenation

Combines path fragments without implicit separators. *(p. 6)*

```text
@concat('raw/','pay','.csv')
```

#### adf-032 (#32): Interpolation

Embeds a dynamic expression inside text. *(p. 6)*

```text
raw/@{pipeline().parameters.table}.csv
```

#### adf-033 (#33): Literal at sign

Escapes an expression marker at the beginning of text. *(p. 6)*

```text
@@example
```

#### adf-034 (#34): Replacement

Substitutes matching substrings. *(p. 6)*

```text
@replace('a-b','-','_')
```

#### adf-035 (#35): Substring

Extracts a zero-based slice of known length. *(p. 6)*

```text
@substring('20250131',0,4)
```

#### adf-036 (#36): Split

Separates text into an array. *(p. 6)*

```text
@split('a,b',',')
```

#### adf-037 (#37): Trim

Removes surrounding whitespace. *(p. 6)*

```text
@trim('     sales   ')
```

#### adf-038 (#38): Lowercase

Normalizes case for comparisons. *(p. 6)*

```text
@toLower('PAY')
```

#### adf-039 (#39): Prefix match

Tests whether a name begins with a prefix. *(p. 6)*

```text
@startsWith('pay_01','pay')
```

#### adf-040 (#40): Suffix match

Filters filenames by ending. *(p. 6)*

```text
@endsWith(item().name,'.csv')
```

### Interview Drills

- **`adf-04-q1` (p. 6):** When does interpolation change the output type?
  - **Answer:** An interpolated string is text. Use a whole expression when the target expects an integer or array.
- **`adf-04-q2` (p. 6):** Why did a numeric setting become text?
  - **Answer:** Check whether interpolation coerced it. Use a full expression returning int.

### Advanced Case: Path construction

- **Symptom:** A partition value creates an unexpected destination path.
- **Diagnostic Check:** Test empty values, separators, whitespace and different cases against a controlled vocabulary.
- **Decision & Trade-off:** Map accepted identifiers to approved paths. Reject unknown names before calling connectors.
- **Acceptance Test:** Every accepted value resolves inside the intended dataset and invalid values fail early.

## adf-05 — Types and collections

### Concepts

#### adf-041 (#41): Integer parsing

Converts numeric text to a whole number. *(p. 7)*

```text
@int('42')
```

#### adf-042 (#42): String conversion

Serializes a value to text. *(p. 7)*

```text
@string(42)
```

#### adf-043 (#43): Boolean conversion

Converts a supported value to a boolean. *(p. 7)*

```text
@bool(1)
```

#### adf-044 (#44): JSON decoding

Parses a JSON string into a native value. *(p. 7)*

```text
@json('[1,2]')
```

#### adf-045 (#45): Array creation

Collects separate inputs into one array. *(p. 7)*

```text
@createArray('A','B')
```

#### adf-046 (#46): Range

Creates consecutive integers from a start and count. *(p. 7)*

```text
@range(1,3)
```

#### adf-047 (#47): Cardinality

Counts array elements or string characters. *(p. 7)*

```text
@length(range(0,4))
```

#### adf-048 (#48): First item

Returns the opening element of a nonempty collection. *(p. 7)*

```text
@first(split('a,b',','))
```

#### adf-049 (#49): Unique union

Merges collections without duplicate values. *(p. 7)*

```text
@union(range(1,3),range(2,3))
```

#### adf-050 (#50): Array intersection

Returns values common to both collections. *(p. 7)*

```text
@intersection(range(1,3),range(2,3))
```

### Interview Drills

- **`adf-05-q1` (p. 7):** Why does coalesce return a blank value?
  - **Answer:** It skips null only. Use empty or trim if empty strings are also invalid.
- **`adf-05-q2` (p. 7):** When is first unsafe?
  - **Answer:** Guard empty collections before accessing the first element.

### Advanced Case: Typed payloads

- **Symptom:** An API receives an array encoded as a string.
- **Diagnostic Check:** Compare the activity's evaluated JSON type against the receiving contract using synthetic inputs.
- **Decision & Trade-off:** Return a native array expression and serialize only at the final interface that requires text.
- **Acceptance Test:** The endpoint receives an array of two elements, not one string containing brackets.

## adf-06 — Branch logic

### Concepts

#### adf-051 (#51): Conditional selection

Chooses a value based on a boolean expression. *(p. 8)*

```text
@if(equals(1,1),'yes','no')
```

#### adf-052 (#52): Equality

Compares two typed values. *(p. 8)*

```text
@equals(item().type,'File')
```

#### adf-053 (#53): Conjunction

Requires both conditions to hold. *(p. 8)*

```text
@and(greater(3,2),less(3,4))
```

#### adf-054 (#54): Disjunction

Accepts either condition. *(p. 8)*

```text
@or(equals(1,2),equals(2,2))
```

#### adf-055 (#55): Negation

Reverses a boolean result. *(p. 8)*

```text
@not(empty(variables('files')))
```

#### adf-056 (#56): Presence

Tests for a collection item or object key. *(p. 8)*

```text
@contains(activity('Meta').output,'size')
```

#### adf-057 (#57): Empty check

Tests whether a collection has no elements. *(p. 8)*

```text
@empty(json('[]'))
```

#### adf-058 (#58): Null fallback

Chooses the first non-null argument. *(p. 8)*

```text
@coalesce(pipeline().parameters.region, 'IN')
```

#### adf-059 (#59): Inclusive threshold

Tests a value against a minimum. *(p. 8)*

```text
@greaterOrEquals(int('12'),10)
```

#### adf-060 (#60): Remainder

Assigns integer keys to repeating buckets. *(p. 8)*

```text
@mod(17,4)
```

### Interview Drills

- **`adf-06-q1` (p. 8):** A missing property causes failure before fallback. Why?
  - **Answer:** A missing field access can fail evaluation. Check the object for that property before reading it.
- **`adf-06-q2` (p. 8):** What if no branch matches a Switch?
  - **Answer:** Define a default branch that records the input and fails unsupported values.

### Advanced Case: Three-state branches

- **Symptom:** A missing field, explicit null and zero all trigger one fallback.
- **Diagnostic Check:** Test three distinct payloads plus an empty string and inspect branch selection.
- **Decision & Trade-off:** Check property presence before dereferencing and keep valid zero values separate from missing data.
- **Acceptance Test:** Each fixture follows the documented branch.

## adf-07 — Dates and windows

Projects: [`project-06`](../projects-and-labs.md#project-06)

### Concepts

#### adf-061 (#61): Execution clock

Returns the current UTC timestamp. *(p. 9)*

```text
@utcNow()
```

#### adf-062 (#62): Trigger time

Identifies the run trigger timestamp. *(p. 9)*

```text
@pipeline().TriggerTime
```

#### adf-063 (#63): Date partition

Formats a timestamp as a directory path. *(p. 9)*

```text
@formatDateTime(utcNow(),'yyyy/MM/dd')
```

#### adf-064 (#64): Prior day

Offsets a date by a signed day count. *(p. 9)*

```text
@addDays('2025-01-02',-1)
```

#### adf-065 (#65): Hour offset

Shifts a timestamp by a fixed number of hours. *(p. 9)*

```text
@addHours(utcNow(),-2)
```

#### adf-066 (#66): Month boundary

Finds the start of the containing month. *(p. 9)*

```text
@startOfMonth(utcNow())
```

#### adf-067 (#67): Business zone

Converts UTC to a Windows time zone. *(p. 9)*

```text
@convertFromUtc(utcNow(),'India Standard Time')
```

#### adf-068 (#68): UTC normalization

Converts a local time to UTC. *(p. 9)*

```text
@convertToUtc('2025-01-01T09:00:00', 'India Standard Time')
```

#### adf-069 (#69): Elapsed ticks

Subtracts two instants in 100-nanosecond units. *(p. 9)*

```text
@sub(ticks(utcNow()),ticks(pipeline().TriggerTime))
```

#### adf-070 (#70): Day of week

Returns a weekday number starting with Sunday as zero. *(p. 9)*

```text
@dayOfWeek('2025-01-05')
```

### Interview Drills

- **`adf-07-q1` (p. 9):** Why should replay avoid utcNow for a source boundary?
  - **Answer:** The clock changes on retry. Reuse the recorded window so the input range remains reproducible.
- **`adf-07-q2` (p. 9):** What does a UTC day miss?
  - **Answer:** A local business day can start on the prior UTC date. Convert both boundaries explicitly.

### Advanced Case: Replay-safe windows

- **Symptom:** A rerun on Monday extracts data for the wrong business day.
- **Diagnostic Check:** Compare original logical bounds to the rerun's evaluated source query.
- **Decision & Trade-off:** Pass immutable UTC bounds mapped from the business calendar. Reserve current time for audit metadata.
- **Acceptance Test:** An identical logical window selects the same snapshot even on a later execution date.

## adf-08 — Dependencies and control

### Concepts

#### adf-071 (#71): Success edge

Runs a dependent action after successful completion. *(p. 10)*

```json
"dependencyConditions":["Succeeded"]
```

#### adf-072 (#72): Failure edge

Routes an error to a recovery action. *(p. 10)*

```json
"dependencyConditions":["Failed"]
```

#### adf-073 (#73): Completion edge

Runs cleanup after success or failure. *(p. 10)*

```json
"dependencyConditions":["Completed"]
```

#### adf-074 (#74): Skipped edge

Handles a predecessor skipped by dependency logic. *(p. 10)*

```json
"dependencyConditions":["Skipped"]
```

#### adf-075 (#75): If Condition

Selects one of two activity collections. *(p. 10)*

```json
"type":"IfCondition"
```

#### adf-076 (#76): Switch

Routes a value through named cases and a default path. *(p. 10)*

```json
"type":"Switch"
```

#### adf-077 (#77): Wait

Delays further work for a specified number of seconds. *(p. 10)*

```json
"waitTimeInSeconds":30
```

#### adf-078 (#78): Until

Repeats a body until its exit predicate becomes true. *(p. 10)*

```text
@equals(variables('state'),'Done')
```

#### adf-079 (#79): Explicit failure

Ends a branch with a controlled error message. *(p. 10)*

```json
"errorCode":"NO_ROWS","message":"Empty batch"
```

#### adf-080 (#80): Inactive step

Skips execution with a specified synthetic status. *(p. 10)*

```json
"state":"Inactive","onInactiveMarkAs": "Skipped"
```

### Interview Drills

- **`adf-08-q1` (p. 10):** Why did a pipeline succeed after its copy failed?
  - **Answer:** An error handler can become the successful terminal path. Add an explicit Fail when the run must remain failed.
- **`adf-08-q2` (p. 10):** How do you ensure cleanup runs?
  - **Answer:** Wire completion and any relevant skipped paths. Test failure as well as success.

### Advanced Case: Swallowed failures

- **Symptom:** An alert succeeds and the pipeline reports green after a failed copy.
- **Diagnostic Check:** Trace the terminal paths for success, failure and skipped predecessor states.
- **Decision & Trade-off:** After logging, add an explicit terminal failure if data was not published. Avoid a false failure when optional steps skip.
- **Acceptance Test:** Inject a copy error and confirm notification plus failed pipeline status.

## adf-09 — Lookup and metadata

### Concepts

#### adf-081 (#81): Single lookup

Requests only the first returned control record. *(p. 11)*

```json
"firstRowOnly":true
```

#### adf-082 (#82): Scalar output

Extracts one named value from the first row. *(p. 11)*

```text
@activity('Cfg').output.firstRow.path
```

#### adf-083 (#83): Multiple lookup

Returns an array for iteration. *(p. 11)*

```json
"firstRowOnly":false
```

#### adf-084 (#84): Lookup collection

Supplies all returned rows to a consumer. *(p. 11)*

```text
@activity('Cfg').output.value
```

#### adf-085 (#85): Metadata selection

Requests specified file attributes. *(p. 11)*

```json
"fieldList":["exists","size"]
```

#### adf-086 (#86): Existence check

Detects a missing input before copying it. *(p. 11)*

```text
@activity('Meta').output.exists
```

#### adf-087 (#87): File length

Reports size in bytes for a supported file. *(p. 11)*

```text
@activity('Meta').output.size
```

#### adf-088 (#88): Modification time

Returns the source update timestamp. *(p. 11)*

```text
@activity('Meta').output.lastModified
```

#### adf-089 (#89): Directory children

Lists immediate child names and object types. *(p. 11)*

```text
@activity('Meta').output.childItems
```

#### adf-090 (#90): Filtered output

Reads only items accepted by a Filter activity. *(p. 11)*

```text
@activity('Filter').output.value
```

### Interview Drills

- **`adf-09-q1` (p. 11):** When should you avoid returning the entire control table?
  - **Answer:** Lookup limits output to 5,000 rows and 4 MB. Page the control query or use smaller work queues.
- **`adf-09-q2` (p. 11):** Should you list a huge folder every minute?
  - **Answer:** Prefer narrower dated paths, an event or a manifest to reduce enumeration work.

### Advanced Case: Paged control work

- **Symptom:** A metadata lookup omits the tail of a large portfolio.
- **Diagnostic Check:** Compare returned task IDs with a frozen snapshot of eligible control rows.
- **Decision & Trade-off:** Use stable keyset pages or a claim-based work queue. Offset pagination can miss concurrent edits.
- **Acceptance Test:** Every expected key has one terminal outcome under concurrent inserts.

## adf-10 — Orchestration at scale

### Concepts

#### adf-091 (#91): ForEach

Executes an activity collection per input item. *(p. 12)*

```json
"type":"ForEach"
```

#### adf-092 (#92): Current element

Resolves one object within an iteration. *(p. 12)*

```text
@item().name
```

#### adf-093 (#93): Serial execution

Runs one iteration at a time when order matters. *(p. 12)*

```json
"isSequential":true
```

#### adf-094 (#94): Parallel ceiling

Bounds concurrent independent iterations. *(p. 12)*

```json
"batchCount":8
```

#### adf-095 (#95): Pipeline concurrency

Caps overlapping runs of one pipeline. *(p. 12)*

```json
"concurrency":2
```

#### adf-096 (#96): Child execution

Invokes a reusable nested workflow. *(p. 12)*

```json
"type":"ExecutePipeline"
```

#### adf-097 (#97): Parent wait

Keeps the parent active until child completion. *(p. 12)*

```json
"waitOnCompletion":true
```

#### adf-098 (#98): Return dictionary

Accesses a result set by a completed child. *(p. 12)*

```text
@activity('Child').output.pipelineReturnValue.count
```

#### adf-099 (#99): Run correlation

Identifies the unique pipeline execution. *(p. 12)*

```text
@pipeline().RunId
```

#### adf-100 (#100): Parent identity

Identifies the invoking parent run when present. *(p. 12)*

```text
@pipeline()?.TriggeredByPipelineRunId
```

### Interview Drills

- **`adf-10-q1` (p. 12):** Does batchCount guarantee the requested throughput?
  - **Answer:** It is a concurrency ceiling. Source quotas, sink capacity and runtime scheduling can limit actual parallelism.
- **`adf-10-q2` (p. 12):** How do you handle nested fan-out?
  - **Answer:** Call a child pipeline for the inner loop. Bound total concurrency across both levels.

### Advanced Case: Nested concurrency

- **Symptom:** Five parent runs each launch 20 copies against one database.
- **Diagnostic Check:** Measure active connections including per-copy parallelism across every parent.
- **Decision & Trade-off:** Use a global concurrency budget or centrally controlled work queue. Lowering one local loop limit may be insufficient.
- **Acceptance Test:** Peak sessions stay below the agreed database budget during overlapping backfills.

## adf-11 — Copy configuration

Projects: [`project-10`](../projects-and-labs.md#project-10)

### Concepts

#### adf-101 (#101): SQL source

Uses the Azure SQL connector for extraction. *(p. 13)*

```json
"source":{"type":"AzureSqlSource"}
```

#### adf-102 (#102): Query override

Restricts the columns and rows read from SQL. *(p. 13)*

```json
"sqlReaderQuery":"SELECT id,amt FROM pay"
```

#### adf-103 (#103): Parquet sink

Writes typed compressed columnar output. *(p. 13)*

```json
"sink":{"type":"ParquetSink"}
```

#### adf-104 (#104): Binary pass-through

Moves files without interpreting their record structure. *(p. 13)*

```json
"type":"BinarySource"
```

#### adf-105 (#105): Recursive scan

Includes descendants of a source folder. *(p. 13)*

```json
"recursive":true
```

#### adf-106 (#106): Filename wildcard

Matches selected files during source enumeration. *(p. 13)*

```json
"wildcardFileName":"pay_*.csv"
```

#### adf-107 (#107): Preserve hierarchy

Carries relative directories into file output. *(p. 13)*

```json
"copyBehavior":"PreserveHierarchy"
```

#### adf-108 (#108): Merge files

Combines multiple compatible inputs into one destination object. *(p. 13)*

```json
"copyBehavior":"MergeFiles"
```

#### adf-109 (#109): Explicit mapping

Maps a named field to a destination column. *(p. 13)*

```json
"source":{"name":"id"},"sink":{"name": "PayId"}
```

#### adf-110 (#110): Truncation policy

Rejects lossy conversion during supported type mapping. *(p. 13)*

```json
"allowDataTruncation":false
```

### Interview Drills

- **`adf-11-q1` (p. 13):** Why can an apparently successful copy lose records?
  - **Answer:** Inspect skipped rows, source filters and mappings. Require reconciliation before treating the copy as complete.
- **`adf-11-q2` (p. 13):** Does binary copy validate CSV types?
  - **Answer:** No. It transports bytes. Parse and validate in a separate structured step.

### Advanced Case: Schema mapping drift

- **Symptom:** A load begins truncating a widened upstream field.
- **Diagnostic Check:** Compare actual source length distributions and sink type constraints for changed columns.
- **Decision & Trade-off:** Make lossy mappings explicit, isolate incompatible rows and release schema expansion before promotion.
- **Acceptance Test:** Boundary strings survive a round trip without silent truncation.

## adf-12 — Copy performance

Projects: [`project-03`](../projects-and-labs.md#project-03)

### Concepts

#### adf-111 (#111): Data integration units

Configure Azure IR resources for supported copies. *(p. 14)*

```json
"dataIntegrationUnits":8
```

#### adf-112 (#112): Copy parallelism

Requests concurrent transfer threads in one copy. *(p. 14)*

```json
"parallelCopies":4
```

#### adf-113 (#113): Dynamic range

Splits a supported SQL read into parallel ranges. *(p. 14)*

```json
"partitionOption":"DynamicRange"
```

#### adf-114 (#114): Partition column

Defines the field used for range splitting. *(p. 14)*

```json
"partitionColumnName":"id"
```

#### adf-115 (#115): Range placeholder

Injects the connector range into a custom query. *(p. 14)*

```json
"sqlReaderQuery":"SELECT * FROM pay WHERE ?DfDynamicRangePartitionCondition"
```

#### adf-116 (#116): Sink batch

Sets rows per supported write batch. *(p. 14)*

```json
"writeBatchSize":10000
```

#### adf-117 (#117): Write timeout

Bounds one sink batch duration. *(p. 14)*

```json
"writeBatchTimeout":"00:10:00"
```

#### adf-118 (#118): Staged copy

Uses configured interim storage between endpoints. *(p. 14)*

```json
"enableStaging":true
```

#### adf-119 (#119): Connection ceiling

Limits simultaneous connector connections. *(p. 14)*

```json
"maxConcurrentConnections":4
```

#### adf-120 (#120): Measured speed

Reports copy throughput in KB per second. *(p. 14)*

```text
@activity('Copy').output.throughput
```

### Interview Drills

- **`adf-12-q1` (p. 14):** Doubling DIUs leaves throughput flat. What next?
  - **Answer:** Compare source read, transfer and sink write time. Check database log pressure and source partition availability.
- **`adf-12-q2` (p. 14):** What happens with a skewed range key?
  - **Answer:** A single worker can dominate load time. Compare key histograms and use balanced source ranges.

### Advanced Case: Source saturation

- **Symptom:** Higher copy parallelism makes OLTP response times worse.
- **Diagnostic Check:** Compare query latency and log pressure at one, two and four concurrent readers on the same snapshot.
- **Decision & Trade-off:** Cap concurrency, schedule heavy pulls or use an approved replica with a known freshness bound.
- **Acceptance Test:** Both the load SLA and application latency objective hold.

## adf-13 — Incremental SQL loads

Projects: [`project-01`](../projects-and-labs.md#project-01) · Verified Labs: [`lab-07`](../projects-and-labs.md#lab-07)

### Concepts

#### adf-121 (#121): Saved lower bound

Reads the previous successful position. *(p. 15)*

```text
@activity('Low').output.firstRow.last_id
```

#### adf-122 (#122): Captured ceiling

Freezes the upper position before extraction. *(p. 15)*

```sql
SELECT MAX(id) AS high_id FROM pay
```

#### adf-123 (#123): Bounded interval

Excludes processed keys and includes the current ceiling. *(p. 15)*

```sql
WHERE id>@low AND id<=@high
```

#### adf-124 (#124): Timestamp overlap

Re-reads recent updates to tolerate bounded lateness. *(p. 15)*

```sql
WHERE changed>=DATEADD(hour,-2,@last)
```

#### adf-125 (#125): Composite cursor

Breaks timestamp ties using a stable key. *(p. 15)*

```sql
WHERE ts>@ts OR (ts=@ts AND id>@id)
```

#### adf-126 (#126): SQL upsert

Updates known keys and inserts missing keys. *(p. 15)*

```json
"writeBehavior":"upsert"
```

#### adf-127 (#127): Match keys

Selects business identity for a sink upsert. *(p. 15)*

```json
"upsertSettings":{"keys":["tenant","id"]}
```

#### adf-128 (#128): Change version

Captures a SQL Change Tracking synchronization version. *(p. 15)*

```sql
SELECT CHANGE_TRACKING_CURRENT_VERSION()
```

#### adf-129 (#129): Delete marker

Identifies source deletes retained by Change Tracking. *(p. 15)*

```sql
SELECT id FROM CHANGETABLE(CHANGES dbo.pay,@v) c WHERE SYS_CHANGE_OPERATION='D'
```

#### adf-130 (#130): Conditional checkpoint

Advances state only when the expected previous value still matches. *(p. 15)*

```sql
UPDATE ctl SET last_id=@high WHERE name=@src AND last_id=@low
```

### Interview Drills

- **`adf-13-q1` (p. 15):** A transaction commits late with a lower ID. Can an ID watermark miss it?
  - **Answer:** Yes. Prefer a commit-ordered change feed or overlap and reconcile recent records.
- **`adf-13-q2` (p. 15):** How do you capture hard deletes?
  - **Answer:** Use a retained change feed or explicit tombstones. A modified timestamp alone cannot see deleted rows.

### Advanced Case: Commit-order hazard

- **Symptom:** A higher identity commits before an older pending transaction.
- **Diagnostic Check:** Simulate two writers, freeze a ceiling and commit the lower key after extraction.
- **Decision & Trade-off:** Use a retained commit-ordered feed or reconcile overlaps and deletes explicitly. Identity allocation does not guarantee commit order.
- **Acceptance Test:** The delayed lower key eventually arrives exactly once.

## adf-14 — File contracts

Projects: [`project-06`](../projects-and-labs.md#project-06)

### Concepts

#### adf-131 (#131): Delimited dataset

Parses structured text using a configured delimiter. *(p. 16)*

```json
"type":"DelimitedText"
```

#### adf-132 (#132): First row header

Treats the first line as column names. *(p. 16)*

```json
"firstRowAsHeader":true
```

#### adf-133 (#133): Column separator

Specifies a delimiter between values. *(p. 16)*

```json
"columnDelimiter":";"
```

#### adf-134 (#134): Encoding

Selects how bytes map to text. *(p. 16)*

```json
"encodingName":"UTF-8"
```

#### adf-135 (#135): Null representation

Interprets an agreed sentinel as missing data. *(p. 16)*

```json
"nullValue":"NULL"
```

#### adf-136 (#136): File compression

Specifies compression for delimited text. *(p. 16)*

```json
"compressionCodec":"gzip"
```

#### adf-137 (#137): Updated since

Restricts files by inclusive modification start time. *(p. 16)*

```json
"modifiedDatetimeStart":"2025-01-01T00:00:00Z"
```

#### adf-138 (#138): Updated before

Sets the exclusive modification end time. *(p. 16)*

```json
"modifiedDatetimeEnd":"2025-01-02T00:00:00Z"
```

#### adf-139 (#139): Manifest input

Supplies a list of relative source files. *(p. 16)*

```json
"fileListPath":"control/batch.txt"
```

#### adf-140 (#140): Validation wait

Polls a dataset until readiness or timeout. *(p. 16)*

```json
"minimumSize":1,"sleep":30
```

### Interview Drills

- **`adf-14-q1` (p. 16):** Why can a nonempty folder still be incomplete?
  - **Answer:** An upstream writer may still be uploading files. Wait for a manifest and match expected names and sizes.
- **`adf-14-q2` (p. 16):** Can two files share a name?
  - **Answer:** Yes, in different directories. Preserve their relative path or construct a collision-free sink key.

### Advanced Case: Manifest completeness

- **Symptom:** The pipeline reads the first file while later files are still arriving.
- **Diagnostic Check:** Compare expected names, lengths and content versions against a producer-issued manifest.
- **Decision & Trade-off:** Wait for an immutable completion marker written last and validate every listed object.
- **Acceptance Test:** Partial input never advances the watermark and a complete batch processes once.

## adf-15 — REST and notifications

Projects: [`project-12`](../projects-and-labs.md#project-12) · Verified Labs: [`lab-08`](../projects-and-labs.md#lab-08)

### Concepts

#### adf-141 (#141): REST source

Reads a REST API through the Copy connector. *(p. 17)*

```json
"type":"RestSource"
```

#### adf-142 (#142): Relative resource

Appends a path to the service root. *(p. 17)*

```json
"relativeUrl":"v1/payments"
```

#### adf-143 (#143): Read method

Requests data without creating a resource. *(p. 17)*

```json
"requestMethod":"GET"
```

#### adf-144 (#144): Next link

Extracts the absolute URL of the next page. *(p. 17)*

```json
"paginationRules":{"AbsoluteUrl":"$.next"}
```

#### adf-145 (#145): Page ceiling

Stops pagination after a bounded request count. *(p. 17)*

```json
"paginationRules":{"MaxRequestNumber": "100"}
```

#### adf-146 (#146): Request pacing

Delays consecutive REST source calls. *(p. 17)*

```json
"requestInterval":"00.00:00:01.000"
```

#### adf-147 (#147): Web activity

Calls an endpoint from the control flow. *(p. 17)*

```json
"type":"WebActivity"
```

#### adf-148 (#148): Managed token

Requests an identity token for the specified audience. *(p. 17)*

```json
"authentication":{"type":"MSI", "resource":"https://management.azure.com/"}
```

#### adf-149 (#149): URL encoding

Escapes special characters in a parameter. *(p. 17)*

```text
@uriComponent('East & West')
```

#### adf-150 (#150): Callback orchestration

Waits for an external service to invoke a supplied callback. *(p. 17)*

```json
"type":"WebHook"
```

### Interview Drills

- **`adf-15-q1` (p. 17):** How do you prevent infinite pagination?
  - **Answer:** Use a real terminal condition, cap requests and record repeated continuation tokens.
- **`adf-15-q2` (p. 17):** What status deserves a slower retry?
  - **Answer:** For throttling, honor server retry guidance and bound concurrency. Avoid retrying invalid input.

### Advanced Case: Repeated continuation token

- **Symptom:** A REST export loops over the last successful page.
- **Diagnostic Check:** Log token fingerprints, page counts and unique business IDs without storing sensitive token values.
- **Decision & Trade-off:** Stop on a repeated token and preserve the last committed cursor. Use bounded retries for throttling.
- **Acceptance Test:** A deliberately repeated token produces an actionable failure without duplicate writes.

## adf-16 — Trigger design

Projects: [`project-06`](../projects-and-labs.md#project-06)

### Concepts

#### adf-151 (#151): Schedule interval

Repeats at a configured frequency. *(p. 18)*

```json
"frequency":"Hour","interval":1
```

#### adf-152 (#152): Calendar schedule

Selects specific clock times. *(p. 18)*

```json
"schedule":{"hours":[6],"minutes":[30]}
```

#### adf-153 (#153): Schedule zone

Controls calendar interpretation for supported triggers. *(p. 18)*

```json
"timeZone":"India Standard Time"
```

#### adf-154 (#154): Tumbling window

Maintains a series of stateful processing ranges. *(p. 18)*

```json
"type":"TumblingWindowTrigger"
```

#### adf-155 (#155): Start argument

Passes the inclusive window start from the trigger. *(p. 18)*

```text
@trigger().outputs.windowStartTime
```

#### adf-156 (#156): End argument

Passes the next window boundary. *(p. 18)*

```text
@trigger().outputs.windowEndTime
```

#### adf-157 (#157): Window concurrency

Bounds overlapping historical and current windows. *(p. 18)*

```json
"maxConcurrency":2
```

#### adf-158 (#158): Delayed start

Allows upstream data to arrive after a window closes. *(p. 18)*

```json
"delay":"00:10:00"
```

#### adf-159 (#159): Blob arrival

Starts work on a matching storage event. *(p. 18)*

```json
"events":["Microsoft.Storage.BlobCreated"]
```

#### adf-160 (#160): Event filename

Extracts the created object name in the trigger mapping. *(p. 18)*

```text
@triggerBody().fileName
```

### Interview Drills

- **`adf-16-q1` (p. 18):** When is a tumbling window preferable to a schedule?
  - **Answer:** Choose stateful contiguous intervals when dependencies, retries and historical backfills matter.
- **`adf-16-q2` (p. 18):** How do you handle duplicate file events?
  - **Answer:** Deduplicate by object identity and version, recording completion atomically.

### Advanced Case: Overlapping triggers

- **Symptom:** A backfill and event trigger both process one object.
- **Diagnostic Check:** Compare object version plus dataset ID across run IDs.
- **Decision & Trade-off:** Claim a unique business batch identity in durable storage. A trigger run ID is unique per attempt only.
- **Acceptance Test:** Two simultaneous claims generate one published result.

## adf-17 — Mapping flow expressions

### Concepts

#### adf-161 (#161): Flow parameter

Reads a value supplied to the data flow. *(p. 19)*

```text
$cutoff
```

#### adf-162 (#162): Type conversion

Parses numeric text into decimal precision and scale. *(p. 19)*

```text
toDecimal(raw,18,2)
```

#### adf-163 (#163): Conditional mapping

Returns a value for each input row. *(p. 19)*

```text
iif(amt<0,'refund','sale')
```

#### adf-164 (#164): Null check

Tests a column for missing data. *(p. 19)*

```text
isNull(acct)
```

#### adf-165 (#165): First populated value

Chooses a fallback expression per record. *(p. 19)*

```text
coalesce(region,'unknown')
```

#### adf-166 (#166): Date parsing

Applies a specific pattern to a text date. *(p. 19)*

```text
toDate(rawDate,'yyyy-MM-dd')
```

#### adf-167 (#167): Key normalization

Removes outer whitespace and normalizes case. *(p. 19)*

```text
upper(trim(code))
```

#### adf-168 (#168): Column lookup

Accesses a drifted field by its incoming name. *(p. 19)*

```text
toString(byName('sku'))
```

#### adf-169 (#169): Row fingerprint

Summarizes fields for change detection using consistent input types. *(p. 19)*

```text
sha2(256,acct,amt)
```

#### adf-170 (#170): Data quality filter

Allows only populated IDs with nonnegative amounts. *(p. 19)*

```text
!isNull(id) && amt>=0
```

### Interview Drills

- **`adf-17-q1` (p. 19):** Why does a pipeline expression fail in Derived Column?
  - **Answer:** Mapping flows use a separate expression language. Use column references and dollar-prefixed flow parameters.
- **`adf-17-q2` (p. 19):** Why preserve a raw field after parsing?
  - **Answer:** A failed conversion may become null. Retain the source value for diagnosis and repair.

### Advanced Case: Precision loss

- **Symptom:** A financial amount changes after a data flow conversion.
- **Diagnostic Check:** Test large values, negatives, midpoint rounding and excessive fractional precision.
- **Decision & Trade-off:** Use declared decimal precision and an explicit rounding policy. Preserve unparseable originals.
- **Acceptance Test:** Control totals match expected rounded values per currency.

## adf-18 — Mapping flow transformations

### Concepts

#### adf-171 (#171): Schema drift

Permits late-bound columns at a source. *(p. 20)*

```text
allowSchemaDrift: true
```

#### adf-172 (#172): Derived field

Adds a computed column to each record. *(p. 20)*

```text
src derive(net = gross-tax) ~> priced
```

#### adf-173 (#173): Row filter

Retains rows satisfying a condition. *(p. 20)*

```text
src filter(amt > 0) ~> sales
```

#### adf-174 (#174): Aggregate

Reduces rows by a grouping key. *(p. 20)*

```text
src aggregate(groupBy(acct), total=sum(amt)) ~> totals
```

#### adf-175 (#175): Ranked window

Assigns an ordered number for deduplication. *(p. 20)*

```text
rowNumber()
```

#### adf-176 (#176): Existence test

Retains records with matching reference keys. *(p. 20)*

```text
src, dim exists(src@id == dim@id) ~> valid
```

#### adf-177 (#177): Join condition

Compares explicitly qualified stream columns. *(p. 20)*

```text
src@acct == dim@acct
```

#### adf-178 (#178): Alter row

Marks matching records for a supported sink upsert. *(p. 20)*

```text
src alterRow(upsertIf(true())) ~> changes
```

#### adf-179 (#179): Surrogate key

Assigns generated numeric keys in the flow. *(p. 20)*

```text
src keyGenerate(output(sk as long), startAt: 1L) ~> keyed
```

#### adf-180 (#180): Array flattening

Expands nested items into rows through a Flatten transformation. *(p. 20)*

```text
src foldDown(unroll(items), mapColumn(item = items)) ~> flat
```

### Interview Drills

- **`adf-18-q1` (p. 20):** Why does a lookup multiply the output?
  - **Answer:** Multiple-match settings or a nonunique dimension may return several rows. Define deterministic match rules.
- **`adf-18-q2` (p. 20):** Is a generated key stable on rerun?
  - **Answer:** Only if the mapping persists or is deterministically reconstructed. Use business keys for reconciliation.

### Advanced Case: Join explosion

- **Symptom:** A mapping flow doubles facts after a lookup changes.
- **Diagnostic Check:** Group the reference stream by join key and count duplicate active versions.
- **Decision & Trade-off:** Select one deterministic version before joining or quarantine ambiguous keys. Avoid arbitrary first-match rules.
- **Acceptance Test:** Matched plus unmatched facts equal the original input count.

## adf-19 — Operations and retries

Projects: [`project-07`](../projects-and-labs.md#project-07)

### Concepts

#### adf-181 (#181): Activity timeout

Bounds an activity attempt. *(p. 21)*

```json
"timeout":"0.00:30:00"
```

#### adf-182 (#182): Retry count

Sets additional attempts after a failure. *(p. 21)*

```json
"retry":3
```

#### adf-183 (#183): Retry delay

Sets the wait between attempts in seconds. *(p. 21)*

```json
"retryIntervalInSeconds":60
```

#### adf-184 (#184): Failure message

Extracts diagnostic text for controlled logging. *(p. 21)*

```text
@activity('Copy').error.message
```

#### adf-185 (#185): Rows read

Counts input records on supported connectors. *(p. 21)*

```text
@activity('Copy').output.rowsRead
```

#### adf-186 (#186): Rows copied

Counts successfully transferred records. *(p. 21)*

```text
@activity('Copy').output.rowsCopied
```

#### adf-187 (#187): Skipped rows

Reports records rejected by configured fault tolerance. *(p. 21)*

```text
@activity('Copy').output.rowsSkipped
```

#### adf-188 (#188): Data volume

Reports input bytes for a copy. *(p. 21)*

```text
@activity('Copy').output.dataRead
```

#### adf-189 (#189): Execution duration

Reports copy time in seconds. *(p. 21)*

```text
@activity('Copy').output.copyDuration
```

#### adf-190 (#190): Runtime attribution

Identifies the runtime used by the copy. *(p. 21)*

```text
@activity('Copy').output.effectiveIntegrationRuntime
```

### Interview Drills

- **`adf-19-q1` (p. 21):** When is retrying a write dangerous?
  - **Answer:** The sink may have committed before the response was lost. Check the batch ledger or use a stable upsert key.
- **`adf-19-q2` (p. 21):** When can a run be green but incomplete?
  - **Answer:** A tolerated skip or empty upstream result can still succeed. Gate on expected counts.

### Advanced Case: Retry amplification

- **Symptom:** A throttled API sees more traffic when its error rate rises.
- **Diagnostic Check:** Compare attempts per logical request across pipeline, connector and downstream retry layers.
- **Decision & Trade-off:** Assign a retry owner, impose a total deadline and reduce fan-out during throttling.
- **Acceptance Test:** Request volume falls during a simulated outage and recovers without a retry burst.

## adf-20 — Security and releases

Projects: [`project-04`](../projects-and-labs.md#project-04)

### Concepts

#### adf-191 (#191): Input masking

Suppresses sensitive activity inputs from monitoring output. *(p. 22)*

```json
"secureInput":true
```

#### adf-192 (#192): Output masking

Hides sensitive activity results in monitoring. *(p. 22)*

```json
"secureOutput":true
```

#### adf-193 (#193): Vault secret

Resolves credentials through a linked Key Vault. *(p. 22)*

```json
"type":"AzureKeyVaultSecret", "secretName":"db"
```

#### adf-194 (#194): Service identity

Uses managed identity for a supported connector. *(p. 22)*

```json
"authenticationType": "SystemAssignedManagedIdentity"
```

#### adf-195 (#195): Environment lookup

Identifies the executing factory. *(p. 22)*

```text
@pipeline().DataFactory
```

#### adf-196 (#196): Artifact validation

Checks factory definitions with the installed ADF utilities build script. *(p. 22)*

```bash
npm run build validate ./factory "$FACTORY_ID"
```

#### adf-197 (#197): ARM export

Generates deployment artifacts for a verified factory. *(p. 22)*

```bash
npm run build export ./factory "$FACTORY_ID" out
```

#### adf-198 (#198): Change preview

Shows resource differences before ARM deployment. *(p. 22)*

```bash
az deployment group what-if -g rg -f template.json
```

#### adf-199 (#199): Smoke run

Starts an isolated pipeline through Azure CLI. *(p. 22)*

```bash
az datafactory pipeline create-run -g rg --factory-name lab -n Smoke
```

#### adf-200 (#200): Run inspection

Queries a known run for acceptance testing. *(p. 22)*

```bash
az datafactory pipeline-run show -g rg --factory-name lab --run-id "$RUN"
```

### Interview Drills

- **`adf-20-q1` (p. 22):** A deployment succeeds but the production trigger fails. Why?
  - **Answer:** Test the production identity, runtime binding and parameter overrides before restarting schedules.
- **`adf-20-q2` (p. 22):** How do you test environment substitution?
  - **Answer:** Inspect the generated target resource names and run a synthetic copy to an isolated sink.

### Advanced Case: Trigger-safe release

- **Symptom:** Old triggers execute during linked-service replacement.
- **Diagnostic Check:** Inventory affected running triggers and live pipeline instances before release.
- **Decision & Trade-off:** Pause affected schedules, drain or reconcile in-flight work, validate new bindings and restore only previously active triggers.
- **Acceptance Test:** A controlled run writes to the intended sink and no scheduled window disappears.
