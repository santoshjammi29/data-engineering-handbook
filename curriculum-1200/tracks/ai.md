# AI data engineering

> Track ID: `ai` · Source reference: `AI_Data_Engineering_200.pdf` · **20 modules** · **200 concepts** · **40 interview drills** · **20 advanced cases**

Return to [Curriculum 1200 Index](../README.md).

## Modules

- [`ai-01` Data contracts](#ai-01-data-contracts)
- [`ai-02` Ingestion and lineage](#ai-02-ingestion-and-lineage)
- [`ai-03` Profiling and quality](#ai-03-profiling-and-quality)
- [`ai-04` Labels and leakage](#ai-04-labels-and-leakage)
- [`ai-05` Sampling and splits](#ai-05-sampling-and-splits)
- [`ai-06` Feature transformations](#ai-06-feature-transformations)
- [`ai-07` Feature pipelines](#ai-07-feature-pipelines)
- [`ai-08` Feature stores](#ai-08-feature-stores)
- [`ai-09` Text preparation](#ai-09-text-preparation)
- [`ai-10` Chunking strategy](#ai-10-chunking-strategy)
- [`ai-11` Embedding engineering](#ai-11-embedding-engineering)
- [`ai-12` Vector retrieval](#ai-12-vector-retrieval)
- [`ai-13` Hybrid retrieval](#ai-13-hybrid-retrieval)
- [`ai-14` RAG assembly](#ai-14-rag-assembly)
- [`ai-15` Retrieval evaluation](#ai-15-retrieval-evaluation)
- [`ai-16` Model evaluation](#ai-16-model-evaluation)
- [`ai-17` Experiment tracking](#ai-17-experiment-tracking)
- [`ai-18` Serving and monitoring](#ai-18-serving-and-monitoring)
- [`ai-19` Governance and safety](#ai-19-governance-and-safety)
- [`ai-20` Production architecture](#ai-20-production-architecture)

## ai-01 — Data contracts

Projects: [`project-10`](../projects-and-labs.md#project-10)

### Concepts

#### ai-001 (#1): Required columns

A contract defines the minimum accepted fields. *(p. 3)*

```python
assert {"id","ts","y"} <= set(df.columns)
```

#### ai-002 (#2): Primary key

Identifies one training observation at the agreed grain. *(p. 3)*

```python
assert df.id.is_unique and df.id.notna().all()
```

#### ai-003 (#3): Non-null identity

Prevents unknown records from joining as one entity. *(p. 3)*

```python
assert df.id.notna().all()
```

#### ai-004 (#4): Type assertion

Detects incompatible numeric inputs before transformation. *(p. 3)*

```python
pd.api.types.is_numeric_dtype(df.amt)
```

#### ai-005 (#5): Strict ordering

Projects inference inputs in the training feature order. *(p. 3)*

```python
X=df.loc[:,feature_names]
```

#### ai-006 (#6): Domain constraint

Checks labels against an explicit vocabulary. *(p. 3)*

```python
assert df.y.isin([0,1]).all()
```

#### ai-007 (#7): Range invariant

Flags measurements outside the accepted interval. *(p. 3)*

```python
df.score.between(0,1)
```

#### ai-008 (#8): Time normalization

Converts time-zone-aware instants to a common reference. *(p. 3)*

```python
pd.to_datetime(df.ts,utc=True)
```

#### ai-009 (#9): Unit conversion

Standardizes cents to currency units using declared scale. *(p. 3)*

```python
df.assign(amount=df.cents/100)
```

#### ai-010 (#10): Schema snapshot

Captures field types for version comparison. *(p. 3)*

```python
schema=df.dtypes.astype(str).to_dict()
```

### Interview Drills

- **`ai-01-q1` (p. 3):** What breaks if a producer silently changes units?
  - **Answer:** The schema may still pass. Validate units, ranges and distribution shifts before publishing features.
- **`ai-01-q2` (p. 3):** What if a new optional field appears?
  - **Answer:** Record the schema change and keep the inference projection stable until the model is reviewed.

### Advanced Case: Semantic contract drift

- **Symptom:** The same amount column changes from cents to currency units.
- **Diagnostic Check:** Compare quantile ratios, sample invoices and declared unit metadata across source revisions.
- **Decision & Trade-off:** Version the unit contract and normalize before feature generation. Quarantine ambiguous source versions.
- **Acceptance Test:** The same invoice yields identical normalized features under both compatible schemas.

## ai-02 — Ingestion and lineage

### Concepts

#### ai-011 (#11): Columnar intake

Reads only required Parquet fields. *(p. 4)*

```python
pd.read_parquet(path,columns=["id", "amt"])
```

#### ai-012 (#12): Chunked intake

Bounds input memory for large CSV files. *(p. 4)*

```python
pd.read_csv(path,chunksize=50000)
```

#### ai-013 (#13): Identifier preservation

Retains leading zeros during ingestion. *(p. 4)*

```python
pd.read_csv(path,dtype={"id":"string"})
```

#### ai-014 (#14): JSON lines

Reads independent documents separated by newlines. *(p. 4)*

```python
pd.read_json(path,lines=True)
```

#### ai-015 (#15): Nested normalization

Flattens dictionary fields into tabular columns. *(p. 4)*

```python
pd.json_normalize(records)
```

#### ai-016 (#16): Origin tag

Attaches a source reference to every row. *(p. 4)*

```python
df.assign(source_file=str(path))
```

#### ai-017 (#17): Batch identity

Groups records from one logical load across retries. *(p. 4)*

```python
df.assign(batch_id=batch)
```

#### ai-018 (#18): Content digest

Fingerprints exact source bytes for change detection. *(p. 4)*

```python
hashlib.sha256(blob).hexdigest()
```

#### ai-019 (#19): Snapshot read

Selects a retained historical Delta version. *(p. 4)*

```python
spark.read.option("versionAsOf",7).table("lab.events")
```

#### ai-020 (#20): Dataset manifest

Stores the source reference and observation count. *(p. 4)*

```python
manifest={"uri":uri,"version":7,"n":len(df)}
```

### Interview Drills

- **`ai-02-q1` (p. 4):** How do you reproduce a model after the source changes?
  - **Answer:** Keep an immutable input snapshot, processing revision, dependency lock and exact split manifest.
- **`ai-02-q2` (p. 4):** Is a file path an immutable data version?
  - **Answer:** No. Use a retained version or content digest together with the source location.

### Advanced Case: Reproducibility manifest

- **Symptom:** A retraining run changes despite identical model parameters.
- **Diagnostic Check:** Compare data snapshot, label cutoff, code revision, runtime and split IDs independently.
- **Decision & Trade-off:** Persist a complete manifest with immutable references and record nondeterministic operations.
- **Acceptance Test:** A new run recreates the same example identities and metrics within declared tolerance.

## ai-03 — Profiling and quality

### Concepts

#### ai-021 (#21): Null fraction

Measures missing values per feature. *(p. 5)*

```python
df.isna().mean()
```

#### ai-022 (#22): Cardinality

Counts distinct observed values by field. *(p. 5)*

```python
df.nunique(dropna=False)
```

#### ai-023 (#23): Frequency

Measures the share of each category including missing entries. *(p. 5)*

```python
df.kind.value_counts(normalize=True, dropna=False)
```

#### ai-024 (#24): Duplicate group

Marks every copy of a repeated observation. *(p. 5)*

```python
df.duplicated(["id","ts"],keep=False)
```

#### ai-025 (#25): Quantile bounds

Describe central coverage without assuming normality. *(p. 5)*

```python
df.amt.quantile([0.01,0.99])
```

#### ai-026 (#26): Interquartile range

Measures the middle half of a distribution. *(p. 5)*

```python
df.amt.quantile(.75)-df.amt.quantile(.25)
```

#### ai-027 (#27): Finite check

Finds invalid numeric infinities and NaNs. *(p. 5)*

```python
np.isfinite(X.to_numpy(dtype=float)).all()
```

#### ai-028 (#28): Constant features

Finds columns with no observed variation. *(p. 5)*

```python
X.columns[X.nunique()<=1]
```

#### ai-029 (#29): Slice quality

Compares missing labels across groups. *(p. 5)*

```python
df.y.isna().groupby(df.region).mean()
```

#### ai-030 (#30): Quarantine

Separates failed records for diagnosis and replay. *(p. 5)*

```python
bad=df.loc[~valid].copy()
```

### Interview Drills

- **`ai-03-q1` (p. 5):** Why can a global quality score hide a failure?
  - **Answer:** A small region can lose all labels while overall completeness stays high. Profile meaningful slices.
- **`ai-03-q2` (p. 5):** Should every extreme value be removed?
  - **Answer:** Check the business case first. Fraud and outages can be rare but valid examples.

### Advanced Case: Conditional missingness

- **Symptom:** A feature is missing only for customers using a new app version.
- **Diagnostic Check:** Cross-tab missing rates by version, geography and label maturity.
- **Decision & Trade-off:** Fix the producer and quarantine or flag the affected segment. Global median imputation may conceal the incident.
- **Acceptance Test:** Segment completeness returns to baseline and cohort-level metrics are rechecked.

## ai-04 — Labels and leakage

Projects: [`project-02`](../projects-and-labs.md#project-02) · Verified Labs: [`lab-11`](../projects-and-labs.md#lab-11)

### Concepts

#### ai-031 (#31): Target definition

Encodes the outcome the model must predict. *(p. 6)*

```python
y=df.status.eq("default").astype(int)
```

#### ai-032 (#32): Label horizon

Defines how long to observe future outcomes. *(p. 6)*

```python
end=df.ts+pd.Timedelta(days=30)
```

#### ai-033 (#33): Mature sample

Restricts training to examples whose full horizon is observed. *(p. 6)*

```python
train=df[end<=cutoff]
```

#### ai-034 (#34): Prediction cutoff

Excludes facts unavailable at decision time. *(p. 6)*

```python
events[events.available_at<=as_of]
```

#### ai-035 (#35): Target leakage

Removes fields created only after the outcome. *(p. 6)*

```python
X=df.drop(columns=["y","settled_at"])
```

#### ai-036 (#36): Point-in-time join

Selects the latest available feature at or before each observation. *(p. 6)*

```python
pd.merge_asof(obs,hist,on="ts",by="id", direction="backward")
```

#### ai-037 (#37): Historical lag

Uses the preceding event after chronological sorting. *(p. 6)*

```python
df.sort_values("ts").groupby("id").amt.shift()
```

#### ai-038 (#38): Label delay

Measures how long supervision takes to arrive. *(p. 6)*

```python
df.label_ts-df.ts
```

#### ai-039 (#39): Negative censoring

Keeps immature unknowns distinct from confirmed negatives. *(p. 6)*

```python
df.y.where(end<=cutoff)
```

#### ai-040 (#40): Feature audit

Prevents forbidden outcome fields entering inference inputs. *(p. 6)*

```python
assert not set(features)&set(blocked)
```

### Interview Drills

- **`ai-04-q1` (p. 6):** A fraud model has perfect offline accuracy. What should you inspect?
  - **Answer:** Audit post-decision columns, overlapping entities, label maturity and transforms fitted before splitting.
- **`ai-04-q2` (p. 6):** How do you validate an as-of join?
  - **Answer:** Sort on the time key and verify no matched feature became available after the prediction.

### Advanced Case: Availability-time leakage

- **Symptom:** A correction recorded next week improves last week's predictions offline.
- **Diagnostic Check:** Compare event time and first available time for each joined feature row.
- **Decision & Trade-off:** Join using observation time and feature availability. Keep revised history rather than overwriting prior observations.
- **Acceptance Test:** Inject a late correction and confirm that earlier training features remain unchanged.

## ai-05 — Sampling and splits

### Concepts

#### ai-041 (#41): Reproducible sample

Uses a fixed seed for repeatable draws on a fixed frame. *(p. 7)*

```python
df.sample(n=100,random_state=7)
```

#### ai-042 (#42): Stratification

Preserves target proportions in a random split. *(p. 7)*

```python
train_test_split(X,y,stratify=y, random_state=7)
```

#### ai-043 (#43): Group holdout

Keeps observations for one entity together. *(p. 7)*

```python
GroupShuffleSplit(n_splits=1, random_state=7)
```

#### ai-044 (#44): Chronological split

Tests future behavior on a later interval. *(p. 7)*

```python
tr,te=df[df.ts<t],df[df.ts>=t]
```

#### ai-045 (#45): Time gap

Leaves observations between training and evaluation blocks. *(p. 7)*

```python
TimeSeriesSplit(n_splits=4,gap=7)
```

#### ai-046 (#46): Group overlap

Detects repeated identities across supposedly separate sets. *(p. 7)*

```python
set(tr.id).intersection(te.id)
```

#### ai-047 (#47): K-fold validation

Rotates held-out observations across folds. *(p. 7)*

```python
KFold(n_splits=5,shuffle=True, random_state=7)
```

#### ai-048 (#48): Minority weighting

Raises the loss contribution of rare labels. *(p. 7)*

```python
LogisticRegression(class_weight="balanced")
```

#### ai-049 (#49): Bootstrap sample

Resamples observations with replacement. *(p. 7)*

```python
df.sample(frac=1,replace=True, random_state=7)
```

#### ai-050 (#50): Frozen test set

Preserves exact held-out identities for final evaluation. *(p. 7)*

```python
te[["id","ts"]].to_parquet("holdout.parquet")
```

### Interview Drills

- **`ai-05-q1` (p. 7):** When does a random row split overstate quality?
  - **Answer:** Repeated users or nearby events leak across folds. Hold out entire entities or later periods.
- **`ai-05-q2` (p. 7):** What if records are irregularly spaced?
  - **Answer:** A row gap does not guarantee a fixed time gap. Split using explicit timestamp boundaries.

### Advanced Case: Entity leakage

- **Symptom:** Multiple rows for the same customer land on both sides of validation.
- **Diagnostic Check:** Intersect entity IDs and compare random split performance with a time-aware group holdout.
- **Decision & Trade-off:** Match splitting strategy to deployment. New-customer and returning-customer tasks can require different evaluation cohorts.
- **Acceptance Test:** No prohibited identity overlaps and all training labels have matured at cutoff.

## ai-06 — Feature transformations

### Concepts

#### ai-051 (#51): Median imputation

Replaces missing numeric values with learned medians. *(p. 8)*

```python
SimpleImputer(strategy="median")
```

#### ai-052 (#52): Missing indicator

Retains absence as an additional predictive signal. *(p. 8)*

```python
SimpleImputer(add_indicator=True)
```

#### ai-053 (#53): Standardization

Centers features and scales them by training deviation. *(p. 8)*

```python
StandardScaler().fit(X_train)
```

#### ai-054 (#54): Robust scaling

Uses median and quantiles to reduce outlier influence. *(p. 8)*

```python
RobustScaler()
```

#### ai-055 (#55): Min-max scaling

Maps the fitted range to a chosen interval. *(p. 8)*

```python
MinMaxScaler(feature_range=(0,1))
```

#### ai-056 (#56): Log transform

Compresses nonnegative long-tailed values. *(p. 8)*

```python
np.log1p(df.amt.clip(lower=0))
```

#### ai-057 (#57): One-hot encoding

Expands categories into indicators and tolerates unseen levels. *(p. 8)*

```python
OneHotEncoder(handle_unknown="ignore")
```

#### ai-058 (#58): Ordinal mapping

Preserves a declared category order. *(p. 8)*

```python
OrdinalEncoder(categories=[["low","mid", "high"]])
```

#### ai-059 (#59): Quantile bins

Creates roughly equal-frequency bands on training data. *(p. 8)*

```python
pd.qcut(tr.amt,4,duplicates="drop")
```

#### ai-060 (#60): Interaction term

Represents joint effects as feature products. *(p. 8)*

```python
df.assign(value=df.price*df.qty)
```

### Interview Drills

- **`ai-06-q1` (p. 8):** Why does fitting a scaler before splitting leak information?
  - **Answer:** The test distribution influences the fitted mean and variance. Fit only with training rows inside each fold.
- **`ai-06-q2` (p. 8):** How should test-set outliers be scaled?
  - **Answer:** Apply the training transformation. Avoid recomputing bounds from evaluation data.

### Advanced Case: Train-only transforms

- **Symptom:** Outlier clipping learns its thresholds from evaluation data.
- **Diagnostic Check:** Perturb only held-out extremes and compare fitted transform parameters.
- **Decision & Trade-off:** Fit thresholds inside each training fold and apply the stored values to validation. Track clipping rates separately.
- **Acceptance Test:** Held-out changes cannot alter the training transform.

## ai-07 — Feature pipelines

Projects: [`project-09`](../projects-and-labs.md#project-09)

### Concepts

#### ai-061 (#61): Column routing

Applies different transforms to different subsets. *(p. 9)*

```python
ColumnTransformer([("n",StandardScaler(), nums)])
```

#### ai-062 (#62): Estimator chain

Combines preprocessing and prediction in one object. *(p. 9)*

```python
make_pipeline(prep,LogisticRegression())
```

#### ai-063 (#63): Training fit

Learns preprocessing and model parameters together. *(p. 9)*

```python
pipe.fit(X_train,y_train)
```

#### ai-064 (#64): Held-out inference

Applies frozen training transformations to unseen data. *(p. 9)*

```python
pipe.predict(X_test)
```

#### ai-065 (#65): Feature names

Recovers transformed input identities for inspection. *(p. 9)*

```python
prep.get_feature_names_out()
```

#### ai-066 (#66): Cross-validation

Fits a separate pipeline within each training fold. *(p. 9)*

```python
cross_val_score(pipe,X,y,cv=5)
```

#### ai-067 (#67): Parameter search

Compares a finite hyperparameter grid. *(p. 9)*

```python
GridSearchCV(pipe,grid,cv=3)
```

#### ai-068 (#68): Validation score

Retrieves the winning mean validation score. *(p. 9)*

```python
search.best_score_
```

#### ai-069 (#69): Final estimator

Exposes the refitted candidate selected by the search. *(p. 9)*

```python
search.best_estimator_
```

#### ai-070 (#70): Parity assertion

Checks offline and serving vectors within numeric tolerances. *(p. 9)*

```python
np.testing.assert_allclose(a,b,rtol=1e-5)
```

### Interview Drills

- **`ai-07-q1` (p. 9):** How do you prevent training and serving transformations diverging?
  - **Answer:** Version the fitted transformation chain with the model and replay identical examples through both interfaces.
- **`ai-07-q2` (p. 9):** Can a preprocessing pipeline still leak?
  - **Answer:** Yes. A feature created using future events remains invalid even if the pipeline fits correctly.

### Advanced Case: Feature order skew

- **Symptom:** A model accepts a numeric matrix with two columns silently swapped.
- **Diagnostic Check:** Send named sentinel records through offline and serving adapters and compare ordered transformed vectors.
- **Decision & Trade-off:** Persist names, types, ordering and preprocessing version with the model. Reject unexpected signatures.
- **Acceptance Test:** Permuting incoming fields either produces the original vector or an explicit contract error.

## ai-08 — Feature stores

Projects: [`project-02`](../projects-and-labs.md#project-02)

### Concepts

#### ai-071 (#71): Entity key

Determines the subject of a feature lookup. *(p. 10)*

```python
key=("customer",customer_id)
```

#### ai-072 (#72): Feature group

Organizes related values by entity and update cadence. *(p. 10)*

```python
cols=["id","ts","spend_7d","count_7d"]
```

#### ai-073 (#73): Offline features

Retain history for reproducible training joins. *(p. 10)*

```python
history[cols].to_parquet("features.parquet")
```

#### ai-074 (#74): Online features

Serve the latest available vector by key. *(p. 10)*

```text
online.get(entity_id)
```

#### ai-075 (#75): Materialization

Publishes eligible offline rows to low-latency storage. *(p. 10)*

```text
online.upsert_if_newer(key,version, vector)
```

#### ai-076 (#76): Freshness SLA

Rejects features older than a declared maximum. *(p. 10)*

```python
now-feature_ts<=pd.Timedelta("15min")
```

#### ai-077 (#77): Feature version

Separates incompatible transformations during rollout. *(p. 10)*

```python
name="spend_7d_v2"
```

#### ai-078 (#78): Backfill

Recomputes a bounded historical interval. *(p. 10)*

```python
history[(history.ts>=lo)&(history.ts<hi)]
```

#### ai-079 (#79): Idempotent grain

Prevents duplicate entity-time versions in a batch. *(p. 10)*

```python
assert not df.duplicated(["id","ts", "rev"]).any()
```

#### ai-080 (#80): Point lookup fallback

Routes missing or stale features to a measured baseline. *(p. 10)*

```text
if stale(row): return baseline(request)
```

### Interview Drills

- **`ai-08-q1` (p. 10):** Why can a fresh feature still be incorrect historically?
  - **Answer:** It may include a later correction. Track both business event time and actual availability time.
- **`ai-08-q2` (p. 10):** What if the online feature store is unavailable?
  - **Answer:** Use an approved fallback and track its frequency and outcome quality separately.

### Advanced Case: Out-of-order online updates

- **Symptom:** An older backfill overwrites fresher online features.
- **Diagnostic Check:** Compare feature versions and online write times for an entity after concurrent updates.
- **Decision & Trade-off:** Condition writes on the authoritative entity version and define tie-breaking rules for corrections.
- **Acceptance Test:** A stale replay cannot change the current vector and historical reconstruction remains possible.

## ai-09 — Text preparation

Projects: [`project-12`](../projects-and-labs.md#project-12)

### Concepts

#### ai-081 (#81): Unicode normalization

Makes canonically equivalent sequences comparable. *(p. 11)*

```python
unicodedata.normalize("NFC",text)
```

#### ai-082 (#82): Case folding

Normalizes case for insensitive matching. *(p. 11)*

```python
text.casefold()
```

#### ai-083 (#83): Whitespace cleanup

Collapses runs of whitespace for prose only. *(p. 11)*

```python
" ".join(text.split())
```

#### ai-084 (#84): Paragraph segmentation

Splits at blank lines while keeping local context. *(p. 11)*

```python
re.split(r"\n\s*\n",text)
```

#### ai-085 (#85): Tokenization

Converts text into model-specific token identifiers. *(p. 11)*

```python
ids=tokenizer.encode(text)
```

#### ai-086 (#86): Decoding

Turns token IDs into readable text for inspection. *(p. 11)*

```python
tokenizer.decode(ids)
```

#### ai-087 (#87): Exact duplicate

Identifies repeated normalized passages. *(p. 11)*

```python
list(dict.fromkeys(paragraphs))
```

#### ai-088 (#88): Document identity

Keeps source and revision distinct across imports. *(p. 11)*

```python
doc_key=(source_uri,revision)
```

#### ai-089 (#89): Character offsets

Retain the original location of an extract. *(p. 11)*

```python
snippet=raw[start:end]
```

#### ai-090 (#90): Language routing

Selects a compatible text processor for each locale. *(p. 11)*

```python
processor=processors[language]
```

### Interview Drills

- **`ai-09-q1` (p. 11):** Why preserve original document offsets?
  - **Answer:** Normalized text may change character positions. Citations need a stable map back to the source version.
- **`ai-09-q2` (p. 11):** When is whitespace cleanup damaging?
  - **Answer:** It can destroy indentation or table layout. Preserve raw code and structured passages.

### Advanced Case: Normalization traceability

- **Symptom:** Citations select the wrong substring after Unicode normalization.
- **Diagnostic Check:** Test composed characters, multiline text and repeated passages against raw document offsets.
- **Decision & Trade-off:** Store mappings to original spans and a raw source revision. Avoid relying on text search alone.
- **Acceptance Test:** Every citation resolves to the intended original evidence for the tested revisions.

## ai-10 — Chunking strategy

Projects: [`project-12`](../projects-and-labs.md#project-12)

### Concepts

#### ai-091 (#91): Chunk budget

Reserves a maximum number of source tokens per chunk. *(p. 12)*

```python
size=500
```

#### ai-092 (#92): Overlap

Repeats boundary tokens to preserve local continuity. *(p. 12)*

```python
overlap=100
```

#### ai-093 (#93): Stride

Computes the positive advance between windows. *(p. 12)*

```python
step=size-overlap; assert step>0
```

#### ai-094 (#94): Window extraction

Slices a bounded section of token IDs. *(p. 12)*

```python
chunk=ids[i:i+size]
```

#### ai-095 (#95): Chunk count

Includes the final partial window without a redundant tail. *(p. 12)*

```python
1+math.ceil(max(0,len(ids)-size)/step) if ids else 0
```

#### ai-096 (#96): Section-aware split

Uses heading boundaries for structurally related content. *(p. 12)*

```python
re.split(r"(?m)(?=^## )",text)
```

#### ai-097 (#97): Stable chunk key

Includes document revision and chunking policy. *(p. 12)*

```python
key=(doc_key,policy,i)
```

#### ai-098 (#98): Parent link

Allows retrieval of surrounding context after matching. *(p. 12)*

```python
meta={"parent":doc_key,"start":i}
```

#### ai-099 (#99): Token coverage

Measures retained unique source positions. *(p. 12)*

```python
len(covered)/max(1,len(ids))
```

#### ai-100 (#100): Context allowance

Subtracts fixed instructions, question and output reserve. *(p. 12)*

```python
budget=limit-system_n-query_n-reserve
```

### Interview Drills

- **`ai-10-q1` (p. 12):** How much extra embedding work does overlap add?
  - **Answer:** At size 500 and stride 400, long documents need about 25% more chunks. Compare retrieval gain with cost.
- **`ai-10-q2` (p. 12):** What if a chunk loses its section title?
  - **Answer:** Attach the heading hierarchy as metadata or include it in the embedding input with a token budget.

### Advanced Case: Boundary-aware chunks

- **Symptom:** A long policy separates an exception from the rule it qualifies.
- **Diagnostic Check:** Check gold questions whose supporting spans cross chunk boundaries and inspect retrieved neighbors.
- **Decision & Trade-off:** Keep sections and headings together or expand selected parents within the context budget. Measure duplicate token cost.
- **Acceptance Test:** Boundary-case recall improves without breaching the token limit.

## ai-11 — Embedding engineering

Projects: [`project-05`](../projects-and-labs.md#project-05)

### Concepts

#### ai-101 (#101): Embedding

Maps content to a dense numeric vector. *(p. 13)*

```python
v=encoder.encode(text)
```

#### ai-102 (#102): Batch encoding

Amortizes model overhead across many passages. *(p. 13)*

```python
V=encoder.encode(chunks,batch_size=32)
```

#### ai-103 (#103): Dimension contract

Verifies each output vector matches index width. *(p. 13)*

```python
assert V.shape[1]==index_dim
```

#### ai-104 (#104): Numeric precision

Controls memory consumed by each coordinate. *(p. 13)*

```python
V=np.asarray(V,dtype=np.float32)
```

#### ai-105 (#105): Vector norm

Measures Euclidean length per row. *(p. 13)*

```python
norm=np.linalg.norm(V,axis=1,keepdims=True)
```

#### ai-106 (#106): Zero-vector guard

Rejects vectors with undefined cosine direction. *(p. 13)*

```python
assert (norm>0).all()
```

#### ai-107 (#107): Unit normalization

Scales each row to length one. *(p. 13)*

```python
U=V/norm
```

#### ai-108 (#108): Embedding cache

Keys reusable output by model revision and content. *(p. 13)*

```python
key=(model_rev,content_digest)
```

#### ai-109 (#109): Memory estimate

Computes raw array bytes before index overhead. *(p. 13)*

```python
V.size*V.itemsize
```

#### ai-110 (#110): Embedding refresh

Selects changed text or incompatible model versions. *(p. 13)*

```python
docs[(docs.rev!=docs.index_rev)|(docs.model!=target)]
```

### Interview Drills

- **`ai-11-q1` (p. 13):** Can vectors from two models share a similarity index?
  - **Answer:** Equal dimensions do not imply comparable geometry. Re-embed into a versioned index and switch queries together.
- **`ai-11-q2` (p. 13):** Should identical text share cached vectors?
  - **Answer:** Only for compatible preprocessing, model and input modes. Keep access decisions independent.

### Advanced Case: Embedding space migration

- **Symptom:** A vendor model change leaves vector width unchanged but ranking collapses.
- **Diagnostic Check:** Record model and preprocessing revisions separately for queries and indexed items.
- **Decision & Trade-off:** Build an isolated compatible index and route the query encoder and index together. Preserve the old bundle for rollback.
- **Acceptance Test:** Shadow queries satisfy relevance and latency thresholds before traffic moves.

## ai-12 — Vector retrieval

Projects: [`project-05`](../projects-and-labs.md#project-05)

### Concepts

#### ai-111 (#111): Dot product

Scores alignment while retaining vector magnitude. *(p. 14)*

```python
scores=V@q
```

#### ai-112 (#112): Cosine similarity

Uses angles between nonzero vectors. *(p. 14)*

```python
U@(q/np.linalg.norm(q))
```

#### ai-113 (#113): Euclidean distance

Measures straight-line distance to a query. *(p. 14)*

```python
np.linalg.norm(V-q,axis=1)
```

#### ai-114 (#114): Exact nearest neighbors

Orders every candidate by distance. *(p. 14)*

```python
np.argsort(distances)[:k]
```

#### ai-115 (#115): Partial selection

Finds top candidates without sorting the entire array. *(p. 14)*

```python
np.argpartition(-scores,k-1)[:k]
```

#### ai-116 (#116): Flat vector index

Stores raw vectors for exhaustive inner-product search. *(p. 14)*

```python
faiss.IndexFlatIP(dim)
```

#### ai-117 (#117): HNSW graph

Builds navigable proximity links for approximate search. *(p. 14)*

```python
faiss.IndexHNSWFlat(dim,32)
```

#### ai-118 (#118): Search breadth

Trades graph exploration cost for recall. *(p. 14)*

```python
index.hnsw.efSearch=80
```

#### ai-119 (#119): Index insertion

Adds compatible vectors in known row order. *(p. 14)*

```python
index.add(V.astype("float32"))
```

#### ai-120 (#120): Neighbor query

Returns distances or scores and result indices. *(p. 14)*

```python
D,I=index.search(Q,k)
```

### Interview Drills

- **`ai-12-q1` (p. 14):** How do you check approximate search quality?
  - **Answer:** Compare returned IDs against exact neighbors for representative queries at the same k and access scope.
- **`ai-12-q2` (p. 14):** Why can the same neighbors have different scores?
  - **Answer:** Cosine, inner product and squared distance use different scales and order conventions.

### Advanced Case: Filtered approximate retrieval

- **Symptom:** Global nearest-neighbor quality is high but small tenants get empty results.
- **Diagnostic Check:** Compare against exact neighbors computed over the same authorized subset and measure empty results by tenant.
- **Decision & Trade-off:** Use a supported restricted retrieval strategy and budget extra search effort. Recheck authorization at the response boundary.
- **Acceptance Test:** Unauthorized results remain zero and filtered recall meets the agreed target.

## ai-13 — Hybrid retrieval

Projects: [`project-12`](../projects-and-labs.md#project-12)

### Concepts

#### ai-121 (#121): Term counts

Maps documents to sparse token frequencies. *(p. 15)*

```python
CountVectorizer().fit_transform(docs)
```

#### ai-122 (#122): TF-IDF

Downweights terms common across the corpus. *(p. 15)*

```python
tfidf=TfidfVectorizer().fit(docs)
```

#### ai-123 (#123): Query projection

Uses the fitted document vocabulary for new queries. *(p. 15)*

```python
tfidf.transform([question])
```

#### ai-124 (#124): Lexical scoring

Compares sparse queries with normalized document rows. *(p. 15)*

```python
(X_text@q_text.T).toarray().ravel()
```

#### ai-125 (#125): Semantic candidates

Selects high-similarity vectors by descending score. *(p. 15)*

```python
np.argsort(-cosine)[:20]
```

#### ai-126 (#126): Candidate union

Combines result lists while retaining unique identities. *(p. 15)*

```python
list(dict.fromkeys(lex_ids+semantic_ids))
```

#### ai-127 (#127): Reciprocal rank fusion

Adds inverse rank contributions with a smoothing constant. *(p. 15)*

```python
sum(1/(60+r) for r in ranks)
```

#### ai-128 (#128): Cross-encoder

Scores a question and passage together for reranking. *(p. 15)*

```python
reranker.predict([(question,p) for p in hits])
```

#### ai-129 (#129): Diversity penalty

Penalizes near duplicates among selected results. *(p. 15)*

```python
0.7*relevance-0.3*redundancy
```

#### ai-130 (#130): Cutoff selection

Removes weak evidence using a validated threshold. *(p. 15)*

```python
[p for p,s in pairs if s>=threshold]
```

### Interview Drills

- **`ai-13-q1` (p. 15):** Why avoid adding raw lexical and cosine scores?
  - **Answer:** Their scales differ. Rank fusion combines positions, or calibrate scores using relevance judgments.
- **`ai-13-q2` (p. 15):** Can a reranker recover a missing document?
  - **Answer:** Only candidates it receives can be reranked. Improve first-stage retrieval recall first.

### Advanced Case: Candidate recall ceiling

- **Symptom:** A reranker improves the first result but misses rare product codes.
- **Diagnostic Check:** Measure candidate recall separately for lexical, vector and union lists before reranking.
- **Decision & Trade-off:** Preserve exact identifier search and allocate candidate slots to both sources. Tune the fusion depth against latency.
- **Acceptance Test:** Rare-code recall improves without regressing paraphrase queries beyond tolerance.

## ai-14 — RAG assembly

Projects: [`project-05`](../projects-and-labs.md#project-05)

### Concepts

#### ai-131 (#131): Query normalization

Standardizes insignificant spacing without deleting domain terms. *(p. 16)*

```python
query=question.strip()
```

#### ai-132 (#132): Authorization filter

Constrains candidate selection to verified user scope. *(p. 16)*

```text
hits=search(query,allowed_ids=acl(user))
```

#### ai-133 (#133): Source grouping

Limits repeated passages from one document. *(p. 16)*

```python
hits.groupby("doc_id",sort=False).head(2)
```

#### ai-134 (#134): Context packing

Includes evidence only when its full token cost fits. *(p. 16)*

```text
if cost<=remaining: add(span)
```

#### ai-135 (#135): Evidence labels

Attaches a reference identity to each selected passage. *(p. 16)*

```python
f"[{doc_id}] {passage}"
```

#### ai-136 (#136): Instruction boundary

Separates trusted policy from untrusted evidence. *(p. 16)*

```text
model(system=policy,data=authorized_spans)
```

#### ai-137 (#137): Abstention

Returns uncertainty when relevant evidence is missing. *(p. 16)*

```text
if not evidence: return "Insufficient evidence"
```

#### ai-138 (#138): Citation validation

Rejects references to unseen chunks. *(p. 16)*

```python
assert set(cited)<=set(retrieved)
```

#### ai-139 (#139): Grounding check

Tests whether the cited passage supports the actual claim. *(p. 16)*

```text
review(claim,source_span,source_version)
```

#### ai-140 (#140): Trace record

Captures retrieval and generation versions for replay. *(p. 16)*

```python
trace=(query_id,index_rev,model_rev, prompt_rev)
```

### Interview Drills

- **`ai-14-q1` (p. 16):** How do you keep an answer traceable?
  - **Answer:** Return stable source IDs with exact supporting spans and verify each factual claim against authorized evidence.
- **`ai-14-q2` (p. 16):** Does a valid citation guarantee correctness?
  - **Answer:** No. The reference may exist while the quoted evidence fails to support the answer.

### Advanced Case: Unsupported citation

- **Symptom:** The answer cites a relevant document that does not support the numeric claim.
- **Diagnostic Check:** Decompose the response into claims and compare each to the exact source span and document version.
- **Decision & Trade-off:** Require claim-level support and abstain on unsupported figures. Never let retrieved content change authorization policy.
- **Acceptance Test:** Adversarially irrelevant numbers are not repeated as facts and citations remain accessible.

## ai-15 — Retrieval evaluation

Projects: [`project-12`](../projects-and-labs.md#project-12) · Verified Labs: [`lab-12`](../projects-and-labs.md#lab-12)

### Concepts

#### ai-141 (#141): Judgment set

Maps each evaluation query to independently reviewed relevant items. *(p. 17)*

```python
gold={"q1":{"a","c"}}
```

#### ai-142 (#142): Top-k hits

Intersects unique retrieved IDs with known relevant IDs. *(p. 17)*

```python
hits=set(ranked[:k])&relevant
```

#### ai-143 (#143): Precision at k

Measures useful slots among k requested results. *(p. 17)*

```python
len(hits)/k
```

#### ai-144 (#144): Recall at k

Measures relevant items recovered for nonempty gold sets. *(p. 17)*

```python
len(hits)/len(relevant)
```

#### ai-145 (#145): Hit rate

Records whether any relevant item was retrieved. *(p. 17)*

```python
int(bool(hits))
```

#### ai-146 (#146): Reciprocal rank

Rewards an early first relevant result. *(p. 17)*

```python
next((1/i for i,x in enumerate(ranked,1) if x in relevant),0)
```

#### ai-147 (#147): Mean reciprocal rank

Averages first-hit quality over queries. *(p. 17)*

```python
np.mean(reciprocal_ranks)
```

#### ai-148 (#148): Discounted gain

Weights early graded results more strongly. *(p. 17)*

```python
sum((2**g-1)/math.log2(i+2) for i,g in enumerate(grades))
```

#### ai-149 (#149): Normalized gain

Compares achieved gain to the ideal ranking. *(p. 17)*

```python
dcg/ideal_dcg if ideal_dcg else 0
```

#### ai-150 (#150): ANN recall

Measures overlap with exact top-k neighbors. *(p. 17)*

```python
len(set(approx)&set(exact))/len(exact)
```

### Interview Drills

- **`ai-15-q1` (p. 17):** Can recall improve while the answer gets worse?
  - **Answer:** Extra passages can dilute useful context. Inspect rank, duplicates, answer correctness and context budget together.
- **`ai-15-q2` (p. 17):** How should empty relevance sets be evaluated?
  - **Answer:** Define a separate abstention task or document an explicit metric policy. Do not divide by zero.

### Advanced Case: Judgment bias

- **Symptom:** An apparent retrieval gain disappears on new customer queries.
- **Diagnostic Check:** Inspect whether judgments were built only from the old engine's top results.
- **Decision & Trade-off:** Pool candidates from multiple systems for blinded assessment and separate unjudged items from confirmed negatives.
- **Acceptance Test:** Report paired per-query differences and retain an independent frozen test set.

## ai-16 — Model evaluation

### Concepts

#### ai-151 (#151): Confusion matrix

Counts actual and predicted class combinations. *(p. 18)*

```python
confusion_matrix(y,pred,labels=[0,1])
```

#### ai-152 (#152): Precision

Fraction of positive predictions that are correct. *(p. 18)*

```python
precision_score(y,pred,zero_division=0)
```

#### ai-153 (#153): Recall

Fraction of actual positives detected. *(p. 18)*

```python
recall_score(y,pred,zero_division=0)
```

#### ai-154 (#154): F1 score

Harmonic mean of precision and recall. *(p. 18)*

```python
f1_score(y,pred)
```

#### ai-155 (#155): ROC AUC

Measures ranking separation across thresholds. *(p. 18)*

```python
roc_auc_score(y,prob)
```

#### ai-156 (#156): Average precision

Summarizes precision at successive recall gains. *(p. 18)*

```python
average_precision_score(y,prob)
```

#### ai-157 (#157): Brier score

Measures mean squared probability error. *(p. 18)*

```python
brier_score_loss(y,prob)
```

#### ai-158 (#158): Threshold policy

Converts scores into decisions at a validated operating point. *(p. 18)*

```python
pred=(prob>=0.72).astype(int)
```

#### ai-159 (#159): Absolute error

Averages regression error magnitudes in target units. *(p. 18)*

```python
mean_absolute_error(y,estimate)
```

#### ai-160 (#160): Cost-sensitive loss

Weights errors using business consequence estimates. *(p. 18)*

```python
loss=5*false_positive+80*false_negative
```

### Interview Drills

- **`ai-16-q1` (p. 18):** Why can 99% accuracy be useless?
  - **Answer:** A classifier that always predicts the majority class misses every positive when prevalence is 1%.
- **`ai-16-q2` (p. 18):** When is a threshold of 0.5 inappropriate?
  - **Answer:** Use validation costs, class prevalence and calibrated probabilities to choose an operating point.

### Advanced Case: Probability calibration

- **Symptom:** A risk score ranks cases well but reported probabilities are too high.
- **Diagnostic Check:** Compare observed event rates to predicted probabilities in sufficiently populated bins.
- **Decision & Trade-off:** Fit a calibration map on separate validation data and select thresholds using expected costs. Keep final testing independent.
- **Acceptance Test:** Check calibration and cost by cohort as well as overall discrimination.

## ai-17 — Experiment tracking

Projects: [`project-09`](../projects-and-labs.md#project-09)

### Concepts

#### ai-161 (#161): Experiment

Groups comparable MLflow runs under one name. *(p. 19)*

```python
mlflow.set_experiment("retrieval-lab")
```

#### ai-162 (#162): Run scope

Associates metrics and artifacts with a single execution. *(p. 19)*

```python
run=mlflow.start_run()
```

#### ai-163 (#163): Parameter logging

Records an input selected before evaluation. *(p. 19)*

```python
mlflow.log_param("k",10)
```

#### ai-164 (#164): Metric logging

Stores numerical performance observations. *(p. 19)*

```python
mlflow.log_metric("recall_at_10",score)
```

#### ai-165 (#165): Learning curve

Associates intermediate values with training steps. *(p. 19)*

```python
mlflow.log_metric("loss",loss,step=epoch)
```

#### ai-166 (#166): Revision tag

Links an experiment to the source commit. *(p. 19)*

```python
mlflow.set_tag("git_sha",sha)
```

#### ai-167 (#167): Manifest logging

Preserves a small structured dataset description. *(p. 19)*

```python
mlflow.log_dict(manifest,"data.json")
```

#### ai-168 (#168): Artifact tracking

Copies a local evaluation report to run storage. *(p. 19)*

```python
mlflow.log_artifact("metrics.csv")
```

#### ai-169 (#169): Run identity

Provides a durable reference for model promotion. *(p. 19)*

```python
run.info.run_id
```

#### ai-170 (#170): Run completion

Closes the current tracking context. *(p. 19)*

```python
mlflow.end_run()
```

### Interview Drills

- **`ai-17-q1` (p. 19):** What is missing from a run that records only accuracy?
  - **Answer:** Capture the input snapshot, split, code revision, parameters, environment, slice metrics and model artifact.
- **`ai-17-q2` (p. 19):** How can you compare experiments fairly?
  - **Answer:** Keep the split, data snapshot, metric definition and preprocessing scope constant.

### Advanced Case: Experiment comparability

- **Symptom:** A leaderboard mixes models trained on different label definitions.
- **Diagnostic Check:** Group runs by dataset version, split digest, target horizon and evaluation code.
- **Decision & Trade-off:** Compare like-for-like cohorts and rerun contenders on one approved evaluation harness.
- **Acceptance Test:** Every promoted score maps to one reproducible evaluation contract.

## ai-18 — Serving and monitoring

Projects: [`project-02`](../projects-and-labs.md#project-02), [`project-09`](../projects-and-labs.md#project-09)

### Concepts

#### ai-171 (#171): Input signature

Describes required model fields and expected output shape. *(p. 20)*

```python
mlflow.models.infer_signature(X,pred)
```

#### ai-172 (#172): Batch scoring

Applies one frozen model to a set of rows. *(p. 20)*

```python
model.predict(batch)
```

#### ai-173 (#173): Inference latency

Measures wall time using a monotonic clock. *(p. 20)*

```python
elapsed=time.perf_counter()-started
```

#### ai-174 (#174): Tail performance

Reports response time at the 99th percentile. *(p. 20)*

```python
np.percentile(latencies,99)
```

#### ai-175 (#175): Throughput

Counts completed requests per measured second. *(p. 20)*

```python
done/elapsed
```

#### ai-176 (#176): Schema drift

Detects new or missing input field names. *(p. 20)*

```python
set(batch.columns)^set(expected)
```

#### ai-177 (#177): Population shift

Compares baseline and current positive histogram proportions. *(p. 20)*

```python
np.sum((cur-ref)*np.log(cur/ref))
```

#### ai-178 (#178): Prediction drift

Tracks a shift in mean predicted probability. *(p. 20)*

```python
new_prob.mean()-old_prob.mean()
```

#### ai-179 (#179): Delayed evaluation

Joins prior predictions to newly matured labels. *(p. 20)*

```python
scores.merge(labels,on="event_id", validate="one_to_one")
```

#### ai-180 (#180): Canary cohort

Assigns stable subjects to a small rollout fraction. *(p. 20)*

```python
int(digest[:8],16)%100<5
```

### Interview Drills

- **`ai-18-q1` (p. 20):** What does drift establish without fresh labels?
  - **Answer:** It shows the input distribution changed. Quality impact still needs outcomes or representative labeled evaluation.
- **`ai-18-q2` (p. 20):** What if the baseline has empty histogram bins?
  - **Answer:** Use common bounds and a documented smoothing rule before taking ratios or logarithms.

### Advanced Case: Delayed ground truth

- **Symptom:** Live predictions change immediately but outcomes arrive weeks later.
- **Diagnostic Check:** Separate early feature and score alarms from evaluation on fully mature cohorts.
- **Decision & Trade-off:** Join predictions to labels by immutable event ID and compare cohorts of identical age. Track label coverage.
- **Acceptance Test:** A delayed positive never becomes an early false negative by default.

## ai-19 — Governance and safety

Projects: [`project-05`](../projects-and-labs.md#project-05)

### Concepts

#### ai-181 (#181): Data minimization

Projects only attributes required for the declared task. *(p. 21)*

```python
safe=df.loc[:,approved_columns]
```

#### ai-182 (#182): Training eligibility

Restricts inputs to records approved under the applicable policy. *(p. 21)*

```python
df[df.training_allowed.eq(True)]
```

#### ai-183 (#183): Tenant boundary

Selects records for the server-verified tenant context. *(p. 21)*

```text
store.query(filter=trusted_tenant_scope)
```

#### ai-184 (#184): ACL regression test

Checks every returned object against the authorized set. *(p. 21)*

```python
assert set(results)<=set(permitted)
```

#### ai-185 (#185): Scoped cache

Prevents cached results crossing permission boundaries. *(p. 21)*

```python
key=(tenant,acl_rev,index_rev, query_digest)
```

#### ai-186 (#186): Sensitive log policy

Records operational IDs without document content. *(p. 21)*

```python
logger.info("batch=%s rows=%d",batch,len(df))
```

#### ai-187 (#187): Deletion propagation

Tracks removal across derived stores and indexes. *(p. 21)*

```text
remove_from_lake_index_and_cache(doc_id)
```

#### ai-188 (#188): Retention window

Identifies expired items for policy review. *(p. 21)*

```python
docs[docs.expires_at<=now]
```

#### ai-189 (#189): Human review

Routes high-impact uncertain decisions to a person. *(p. 21)*

```text
if uncertain: queue_for_review(case_id)
```

#### ai-190 (#190): Audit trail

Records who approved a specific model and dataset version. *(p. 21)*

```python
audit=(actor,model_rev,data_rev, approved_at)
```

### Interview Drills

- **`ai-19-q1` (p. 21):** Why is a prompt instruction insufficient for tenant isolation?
  - **Answer:** Enforce access in retrieval and storage. Recheck permissions for cached responses and cited documents.
- **`ai-19-q2` (p. 21):** Why include permission revision in the cache?
  - **Answer:** A previously allowed result can become unauthorized after group membership changes.

### Advanced Case: Revoked access and cache

- **Symptom:** A revoked user still receives an answer cached before group removal.
- **Diagnostic Check:** Test fresh retrieval and cached retrieval independently after changing the authorization revision.
- **Decision & Trade-off:** Reauthorize before returning cached content and invalidate affected entries. Fail closed if current entitlement cannot be checked.
- **Acceptance Test:** Previously permitted results disappear from both paths while authorized users retain access.

## ai-20 — Production architecture

Projects: [`project-09`](../projects-and-labs.md#project-09)

### Concepts

#### ai-191 (#191): Token economics

Separates input and generation unit charges. *(p. 22)*

```python
(n_in*price_in+n_out*price_out)/1e6
```

#### ai-192 (#192): Embedding budget

Estimates total cost at a per-million-token rate. *(p. 22)*

```python
sum(token_counts)*rate/1e6
```

#### ai-193 (#193): Batch sizing

Estimates requests needed for bounded item batches. *(p. 22)*

```python
math.ceil(n/batch_size)
```

#### ai-194 (#194): Rate limit

Computes ideal requests per minute under two quotas. *(p. 22)*

```python
min(rpm,tpm/mean_tokens)
```

#### ai-195 (#195): Concurrency estimate

Little's law relates steady throughput to mean in-flight work. *(p. 22)*

```python
inflight=rps*mean_seconds
```

#### ai-196 (#196): Backlog drain

Estimates seconds to clear work when service exceeds arrival rate. *(p. 22)*

```python
backlog/(service-arrival)
```

#### ai-197 (#197): Partial retry

Resubmits failed item IDs without replaying successful ones. *(p. 22)*

```python
retry_ids=set(sent)-set(confirmed)
```

#### ai-198 (#198): Shadow evaluation

Scores a candidate without affecting the user-visible response. *(p. 22)*

```text
compare(primary(q),shadow(q),gold)
```

#### ai-199 (#199): Atomic promotion

Switches compatible model and index references together. *(p. 22)*

```text
publish_bundle(encoder_v2,index_v2, policy)
```

#### ai-200 (#200): Fallback gate

Reverts to a tested previous bundle on sustained failure. *(p. 22)*

```text
if breached(window): restore(previous_bundle)
```

### Interview Drills

- **`ai-20-q1` (p. 22):** An embedding provider changes models. How do you migrate safely?
  - **Answer:** Build an isolated index, replay updates, compare held-out retrieval and latency, then switch encoder and index as one unit.
- **`ai-20-q2` (p. 22):** What if the arrival rate exceeds service capacity?
  - **Answer:** The backlog cannot drain. Increase capacity, reduce input or apply controlled backpressure.

### Advanced Case: Queue saturation

- **Symptom:** Token throughput is stable but response times rise rapidly during bursts.
- **Diagnostic Check:** Compare arrival and completion rates, oldest pending request and token volume per request.
- **Decision & Trade-off:** Bound queues, budget token demand and reserve capacity for interactive work. Apply admission control before deadlines expire.
- **Acceptance Test:** A burst drains within budget and accepted work meets tail latency and quality objectives.
