# Cross-Track Projects & Verified Python 3 Labs

Return to [Curriculum 1200 Index](README.md).

## 12 Cross-Track Projects

| ID | Title | Modules (in order) |
| :--- | :--- | :--- |
| [`project-01`](#project-01) | Payment integrity | `sql-10`, `sql-14`, `sql-19`, `adf-13`, `spark-15`, `syn-20` |
| [`project-02`](#project-02) | Near-real-time fraud features | `sql-18`, `spark-16`, `spark-17`, `ai-04`, `ai-08`, `ai-18` |
| [`project-03`](#project-03) | Warehouse cost control | `adf-12`, `spark-12`, `syn-03`, `syn-13`, `syn-19`, `ops-19` |
| [`project-04`](#project-04) | Zero-downtime data release | `ops-04`, `ops-06`, `ops-18`, `sql-18`, `adf-20`, `syn-07` |
| [`project-05`](#project-05) | Tenant-safe knowledge search | `sql-17`, `spark-18`, `ai-11`, `ai-12`, `ai-14`, `ai-19` |
| [`project-06`](#project-06) | Backfill without duplicates | `adf-07`, `adf-16`, `adf-14`, `spark-17`, `spark-15`, `sql-12` |
| [`project-07`](#project-07) | Performance incident command | `ops-19`, `sql-15`, `syn-11`, `spark-11`, `adf-19` |
| [`project-08`](#project-08) | Regional recovery | `sql-16`, `syn-20`, `adf-02`, `ops-17`, `ops-20` |
| [`project-09`](#project-09) | Model deployment and rollback | `ai-07`, `ai-17`, `ops-07`, `ops-12`, `ai-18`, `ai-20` |
| [`project-10`](#project-10) | Data contract evolution | `ai-01`, `adf-11`, `spark-02`, `spark-04`, `syn-15`, `ops-08` |
| [`project-11`](#project-11) | Spark and SQL join design | `sql-07`, `spark-07`, `spark-09`, `syn-02`, `syn-09` |
| [`project-12`](#project-12) | Reliable document ingestion | `adf-15`, `spark-14`, `ai-09`, `ai-10`, `ai-13`, `ai-15` |

### project-01 — Payment integrity

- **Modules:** `sql-10`, `sql-14`, `sql-19`, `adf-13`, `spark-15`, `syn-20`
- **Scenario:** Reconcile a payment retry after a lost acknowledgement, an out-of-order delete and a delayed export.
- **Deliverable:** Produce a sequence diagram and a per-currency reconciliation table.
- **Acceptance Test:** Replay the same request twice. A single receipt exists, deleted records remain absent and journals balance.

### project-02 — Near-real-time fraud features

- **Modules:** `sql-18`, `spark-16`, `spark-17`, `ai-04`, `ai-08`, `ai-18`
- **Scenario:** Build a point-in-time feature stream from source changes without leaking later corrections.
- **Deliverable:** Publish a feature contract with event, availability and ingestion timestamps.
- **Acceptance Test:** Late corrections affect only eligible predictions. Online features never move backward.

### project-03 — Warehouse cost control

- **Modules:** `adf-12`, `spark-12`, `syn-03`, `syn-13`, `syn-19`, `ops-19`
- **Scenario:** Compare on-demand scans and a materialized warehouse for growing monthly report traffic.
- **Deliverable:** Build a cost and latency matrix with a crossover point.
- **Acceptance Test:** Include retries, load compute, storage, scan volume and peak user concurrency.

### project-04 — Zero-downtime data release

- **Modules:** `ops-04`, `ops-06`, `ops-18`, `sql-18`, `adf-20`, `syn-07`
- **Scenario:** Release a new currency precision while two application versions and reports remain active.
- **Deliverable:** Define compatibility stages, approval evidence, backfill and rollback boundaries.
- **Acceptance Test:** Exercise both versions before and after cutover. No amount is rounded silently.

### project-05 — Tenant-safe knowledge search

- **Modules:** `sql-17`, `spark-18`, `ai-11`, `ai-12`, `ai-14`, `ai-19`
- **Scenario:** Build retrieval for multiple tenants and revoke one user's access during a cached session.
- **Deliverable:** Submit an identity flow, cache policy and a denied-access test matrix.
- **Acceptance Test:** Cross-tenant citations and stale cached answers remain inaccessible.

### project-06 — Backfill without duplicates

- **Modules:** `adf-07`, `adf-16`, `adf-14`, `spark-17`, `spark-15`, `sql-12`
- **Scenario:** Backfill 30 days while the live feed keeps arriving.
- **Deliverable:** Deliver a manifest design, independent checkpoints and conflict handling.
- **Acceptance Test:** Reverse completion order, inject a crash and compare the rebuilt output with one ordered replay.

### project-07 — Performance incident command

- **Modules:** `ops-19`, `sql-15`, `syn-11`, `spark-11`, `adf-19`
- **Scenario:** Trace a 30-minute reporting delay through activity, job, SQL and deployment records.
- **Deliverable:** Build a UTC incident timeline with IDs and a ranked list of hypotheses.
- **Acceptance Test:** Separate queue delay from execution and show which measurement rules out each alternative.

### project-08 — Regional recovery

- **Modules:** `sql-16`, `syn-20`, `adf-02`, `ops-17`, `ops-20`
- **Scenario:** Restore a regional platform with private endpoints, asynchronous replication and external side effects.
- **Deliverable:** Write a recovery runbook with writer fencing and a timed verification procedure.
- **Acceptance Test:** Recover under a declared RTO, report lost IDs against RPO and reconcile uncertain requests.

### project-09 — Model deployment and rollback

- **Modules:** `ai-07`, `ai-17`, `ops-07`, `ops-12`, `ai-18`, `ai-20`
- **Scenario:** Promote a versioned fraud model together with its exact feature transforms.
- **Deliverable:** Create an immutable release manifest and a canary decision table.
- **Acceptance Test:** An incompatible feature signature blocks deployment. An induced latency breach restores the previous bundle.

### project-10 — Data contract evolution

- **Modules:** `ai-01`, `adf-11`, `spark-02`, `spark-04`, `syn-15`, `ops-08`
- **Scenario:** Process a vendor change from numeric IDs to padded strings without losing identity.
- **Deliverable:** Submit a versioned schema, acceptance fixtures and a quarantine policy.
- **Acceptance Test:** Keys 007 and 7 stay distinct, and all incoming records have a documented outcome.

### project-11 — Spark and SQL join design

- **Modules:** `sql-07`, `spark-07`, `spark-09`, `syn-02`, `syn-09`
- **Scenario:** Investigate a report that multiplies values after a new multi-valued dimension arrives.
- **Deliverable:** Compare logical grain, physical plans, row counts and bytes exchanged.
- **Acceptance Test:** Show why a faster join can still be wrong. Prove the repaired aggregate at the original grain.

### project-12 — Reliable document ingestion

- **Modules:** `adf-15`, `spark-14`, `ai-09`, `ai-10`, `ai-13`, `ai-15`
- **Scenario:** Ingest paged policy documents and index revisions with precise citations.
- **Deliverable:** Provide a versioned chunk map and retrieval results for boundary and identifier questions.
- **Acceptance Test:** A repeated token halts publication. A replaced document retires obsolete chunks without dropping unchanged sources.

## 12 Verified Python 3 Labs

Run all labs locally with:

```bash
python3 curriculum-1200/verify_labs.py
```

### lab-01 — Tied running balances

- **Module:** `sql-05`
- **Task:** Calculate a deterministic balance for two simultaneous events. Contrast RANGE on timestamp alone with ROWS on timestamp and ID.

```python
import sqlite3
db=sqlite3.connect(':memory:')
result=db.execute("""WITH t(id,ts,x) AS (VALUES(1,1,10),(2,1,20),(3,2,-5))
 SELECT id, sum(x) OVER (ORDER BY ts,id ROWS UNBOUNDED PRECEDING),
 sum(x) OVER (ORDER BY ts RANGE UNBOUNDED PRECEDING) FROM t ORDER BY id""").fetchall()
db.close()
```

- **Expected Result:** `[[1, 10, 30], [2, 30, 30], [3, 25, 25]]`
- **Explanation:** The first RANGE balance includes the second event because both share the ordering value.

### lab-02 — Guard the last item

- **Module:** `sql-10`
- **Task:** Attempt two reservations against one unit. Return the affected row counts and remaining quantity.

```python
import sqlite3
db=sqlite3.connect(':memory:')
db.executescript('CREATE TABLE stock(q INTEGER); INSERT INTO stock VALUES(1);')
result=[db.execute('UPDATE stock SET q=q-1 WHERE q>=1').rowcount for _ in range(2)]
result.append(db.execute('SELECT q FROM stock').fetchone()[0])
db.close()
```

- **Expected Result:** `[1, 0, 0]`
- **Explanation:** The condition is evaluated inside each update. This sequential test checks the invariant, not real concurrent isolation.

### lab-03 — Merge partial averages

- **Module:** `spark-06`
- **Task:** Combine two groups with uneven counts and report naive and correct means.

```python
groups=[[100],[10]*9]
parts=[(sum(g),len(g)) for g in groups]
result=[sum(s/n for s,n in parts)/len(parts),sum(s for s,n in parts)/sum(n for s,n in parts)]
```

- **Expected Result:** `[55.0, 19.0]`
- **Explanation:** A mean is not additive. Preserve both total and count across shuffle boundaries.

### lab-04 — Retain delete versions

- **Module:** `spark-15`
- **Task:** Replay an older update after a tombstone. Then allow a newer update.

```python
version,value=0,None
result=[]
for v,x in [(8,None),(7,50),(9,40)]:
    if v>version:
        version,value=v,x
    result.append(value)
```

- **Expected Result:** `[null, null, 40]`
- **Explanation:** Deleting the stored revision with the row would let an older event resurrect it. Retain versions for the replay horizon.

### lab-05 — Measure distribution skew

- **Module:** `syn-03`
- **Task:** Compare maximum worker load to the mean for concentrated and balanced samples.

```python
from statistics import mean
result=[max(load)/mean(load) for load in ([85,5,5,5],[25]*4)]
```

- **Expected Result:** `[3.4, 1.0]`
- **Explanation:** This four-bucket illustration measures skew. Dedicated SQL pool uses 60 distributions, and routing is engine-specific.

### lab-06 — Detect duplicates missed by totals

- **Module:** `syn-20`
- **Task:** Find excess and missing key-amount pairs even when the total and count match.

```python
from collections import Counter
expected=Counter([(1,10),(2,10)])
actual=Counter([(1,10),(1,10)])
result=[list((actual-expected).elements()),list((expected-actual).elements())]
```

- **Expected Result:** `[[[1, 10]], [[2, 10]]]`
- **Explanation:** A control total alone cannot reveal that a repeated row replaced a different row of equal value.

### lab-07 — Commit order trap

- **Module:** `adf-13`
- **Task:** Compare an ID watermark with a commit sequence when ID 10 commits after ID 11.

```python
events=[(11,1),(10,2)]
first=[i for i,c in events if c<=1]
result=[first+[i for i,c in events if i>max(first)],first+[i for i,c in events if c>1]]
```

- **Expected Result:** `[[11], [11, 10]]`
- **Explanation:** A monotonically allocated identifier can arrive out of order. A retained commit sequence exposes both changes.

### lab-08 — Continuation cycle

- **Module:** `adf-15`
- **Task:** Detect a repeating token and stop without fetching a page twice.

```python
next_page={'a':'b','b':'c','c':'b'}
seen=[]
token='a'
while token and token not in seen:
    seen.append(token)
    token=next_page[token]
result=[seen,'cycle' if token else 'complete']
```

- **Expected Result:** `[["a", "b", "c"], "cycle"]`
- **Explanation:** Keep token fingerprints in diagnostics. A cycle is a failed export and must not advance the completion marker.

### lab-09 — Release identity gate

- **Module:** `ops-06`
- **Task:** Allow only reviewed artifacts for the approved environment.

```python
approved=('build-abc','prod')
result=[pair==approved for pair in [('build-abc','prod'),('build-xyz','prod'),('build-abc','dev')]]
```

- **Expected Result:** `[true, false, false]`
- **Explanation:** Compare immutable identity and destination together. A production system must also authenticate the approval source.

### lab-10 — Weighted error budget

- **Module:** `ops-19`
- **Task:** Compute observed error fraction and burn rate against 99.9 percent request success.

```python
windows=[(10,1000),(10,9000)]
rate=sum(f for f,n in windows)/sum(n for f,n in windows)
result=[rate,round(rate/(1-.999),4)]
```

- **Expected Result:** `[0.002, 2.0]`
- **Explanation:** Sum failures and requests before dividing. A mean of percentages overweights low-traffic periods.

### lab-11 — Availability-time cutoff

- **Module:** `ai-04`
- **Task:** Choose the latest known version for a backdated observation at time 10.

```python
rows=[(7,8,70),(8,12,90)]
result=[max(r for r in rows if r[0]<=10)[2],max(r for r in rows if r[0]<=10 and r[1]<=10)[2]]
```

- **Expected Result:** `[90, 70]`
- **Explanation:** Filtering only event time leaks the correction first available at time 12. Filter availability before selecting the latest eligible revision.

### lab-12 — Relevant versus permitted

- **Module:** `ai-15`
- **Task:** Compare top two before and after applying an access scope inside retrieval.

```python
ranked=['b','a','c']
allowed={'a','c'}
result=[[x for x in ranked[:2] if x in allowed],[x for x in ranked if x in allowed][:2]]
```

- **Expected Result:** `[["a"], ["a", "c"]]`
- **Explanation:** Post-filtering can discard valid neighbors outside the initial shortlist. Both paths must exclude unauthorized results.
