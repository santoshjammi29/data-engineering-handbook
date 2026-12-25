# 05 — MLOps Lifecycle: MLflow, DVC & Production Drift Monitoring

> **Reproducibility Contract:** Code lives in **Git**, large datasets/features/embeddings live in **DVC** (content-addressed object storage), and training metrics, environments, and promoted model artifacts live in **MLflow**.

## 1. End-to-End MLOps Architecture

```mermaid
flowchart LR
    GIT["Git Repo (Code + dvc.yaml + .dvc Pointers)"] --> CI["CI/CD Runner"]
    DVC[("DVC Remote (S3 / ADLS / GCS)")] -->|"dvc pull (Exact Hash)"| TRAIN["Training / Embedding Pipeline"]
    GIT -->|"Code Commit SHA"| TRAIN
    TRAIN -->|"Log Params, Metrics, Model"| MLF["MLflow Tracking & Registry"]
    MLF -->|"Eval Gate Passed"| CHAL["Alias: @challenger"]
    CHAL -->|"Shadow / Canary OK"| CHAMP["Alias: @champion"]
    CHAMP --> SERVE["Production Inference / RAG API"]
    SERVE -->|"Feature & Prediction Logs"| DRIFT["Drift Monitor (PSI / KS / Freshness)"]
    DRIFT -->|"PSI >= 0.20 Alert"| RETRAIN["Trigger Retrain or Re-Index Pipeline"]
```

## 2. DVC (Data Version Control) vs. Git

Never commit multi-megabyte `.parquet`, `.jsonl`, or model weight files into Git. Instead:

1. Track raw and curated feature/RAG datasets with `dvc add data/silver/features.parquet`, which generates a tiny human-readable `features.parquet.dvc` pointer file containing the MD5/SHA256 hash.
2. Define deterministic multi-stage pipelines in `dvc.yaml` (`prepare -> featurize -> train -> evaluate`). `dvc repro` hashes inputs and commands so unchanged stages are skipped automatically.
3. Combine Git commit SHA + `.dvc` pointer hash to guarantee **bit-exact dataset lineage** for any historical model or RAG index build.

## 3. MLflow Experiment Tracking & Model Registry Aliases

Modern MLflow (`2.9+` / Unity Catalog Models) replaces rigid legacy `Staging`/`Production` stage names with flexible **Model Aliases** and **Model Tags**:

| Artifact / Concept | Production Standard |
| :--- | :--- |
| **Run Lineage** | Log `git_commit`, `dvc_data_hash`, hyperparameters, validation dataset metrics, and `mlflow.models.infer_signature` |
| **Alias `@champion`** | Currently serving production traffic; rollback is a single alias pointer move to previous version |
| **Alias `@challenger`** | Candidate model receiving shadow or 5% canary traffic before promotion |
| **PyFunc Wrapper** | Bundle preprocessing + model/retriever + postprocessing together so training-serving skew is impossible |

## 4. Production Drift Monitoring (Data, Concept & Retrieval Drift)

Models and RAG pipelines silently degrade when live traffic diverges from training/evaluation distributions:

| Drift Type | What Changed | Statistical Detector |
| :--- | :--- | :--- |
| **Data (Covariate) Drift** | Input feature or query topic distribution shifted ($P(X)$ changed) | **PSI** (Population Stability Index), **KS Test** (continuous), Chi-Squared (categorical) |
| **Concept Drift** | Relationship between features and label shifted ($P(Y \mid X)$ changed) | Ground-truth delayed accuracy/AUC/calibration slope drop |
| **Retrieval / RAG Drift** | Corpus staleness or query intent shift lowers retrieval similarity | Mean top-1 cosine drop, zero-result BM25 rate spike, citation rate drop |
| **Pipeline / Freshness Drift** | Upstream ETL delayed or schema null rate spiked | Row count z-score, null % assertion, `event_time` watermark lag |

### Population Stability Index (PSI) Formula & Thresholds

Split a continuous feature (or prediction score) into $B$ quantile bins derived from the baseline training set, then compare baseline fraction $E_i$ against production fraction $A_i$:

$$\text{PSI} = \sum_{i=1}^{B} (A_i - E_i) \cdot \ln\left(\frac{A_i}{E_i}\right)$$

*(Floor $A_i, E_i$ with a tiny epsilon such as `1e-6` to prevent division by zero.)*

| PSI Value | Interpretation | Automated Action |
| :--- | :--- | :--- |
| `PSI < 0.10` | **Stable** — no meaningful shift | Continue normal serving |
| `0.10 <= PSI < 0.20` | **Moderate Shift** — monitor closely | Emit warning metric; inspect per-bin contribution |
| `PSI >= 0.20` | **Significant Drift** — baseline invalid | Page on-call / trigger automated shadow evaluation & retrain pipeline |

See [`rag_mlops_reference_engine.py`](rag_mlops_reference_engine.py) (`compute_psi`) and [`verify_ai_rag_mlops.py`](verify_ai_rag_mlops.py) for a runnable PSI drift detector.
