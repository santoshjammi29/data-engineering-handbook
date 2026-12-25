# 03 — LangSmith Observability & Vector DB Cost Math

> **Production Reality:** Most RAG failures are retrieval failures, not LLM failures — and most vector DB budget shocks come from keeping unquantized `fp32` HNSW graphs resident in RAM.

## 1. LangSmith Observability & Trace Attribution

Instrument every agent and RAG pipeline with structured trace trees so you can isolate latency, token spend, and retrieval defects per step:

```mermaid
flowchart TD
    ROOT["Trace: rag_chat_turn (1,420 ms, \$0.0048)"] --> RET["Span: hybrid_retrieve (42 ms)"]
    ROOT --> RR["Span: cross_encoder_rerank (118 ms)"]
    ROOT --> GEN["Span: llm_generate (1,240 ms, 1,850 in / 310 out tokens)"]
    RET --> EVAL1["Online Eval: Context Recall@5"]
    GEN --> EVAL2["Online Eval: Faithfulness / Groundedness"]
```

### Key Metrics to Track Per Trace

| Layer | Metric | Target / Alert Threshold | Debug Action When Breached |
| :--- | :--- | :--- | :--- |
| **Retriever** | `Recall@10` / `MRR` | `>= 0.85` on golden eval set | Inspect chunking boundaries, add BM25 hybrid or metadata pre-filters |
| **Reranker** | Top-5 hit rate & P95 latency | `< 200 ms` P95 | Reduce Stage-1 candidate pool from 100 to 25 |
| **Generator** | Faithfulness (grounded in context) | `>= 0.92` | Tighten system prompt ("cite chunk IDs or say unknown") |
| **FinOps** | Cost per 1,000 queries | Track input vs cached vs output tokens | Route simple classification/extraction to smaller models |

## 2. Vector DB Memory & Storage Math

For $N$ vectors of dimension $D$ stored in `fp32` (4 bytes per float):

$$\text{Raw Vector Bytes} = N \times D \times 4$$

With an in-memory **HNSW** graph (`M = 16`–`32` bidirectional links per node + metadata/page overhead), total RAM is typically **$1.5\times$ to $2.0\times$** raw vector size:

$$\text{HNSW RAM (fp32)} \approx N \times D \times 4 \times 1.5 \text{ bytes}$$

### Concrete Sizing Example: 10 Million Chunks (`N = 10,000,000`)

| Embedding Model / Dims | Quantization | Bytes / Dim | Raw Vector Size | Est. HNSW RAM (`1.5x` factor) | Practical Hosting Reality |
| :--- | :--- | ---: | ---: | ---: | :--- |
| **384 dims** (e.g., MiniLM / BGE-small) | `fp32` | 4.0 B | 14.31 GiB | **21.46 GiB** | Single 32 GiB RAM node |
| **1,536 dims** (e.g., `text-embedding-3-small`) | `fp32` | 4.0 B | 57.22 GiB | **85.83 GiB** | Requires 128 GiB RAM tier (expensive in managed Postgres) |
| **1,536 dims** | `int8` scalar (`4x`) | 1.0 B | 14.31 GiB | **21.46 GiB** | Fits 32 GiB RAM with `< 1%` recall loss (rescore top-K with `fp32` on disk) |
| **1,536 dims** | `binary` (`32x`) | 0.125 B | 1.79 GiB | **2.68 GiB** | Fits 4–8 GiB RAM; oversample `3x–4x` and rescore with disk vectors |
| **3,072 dims** (`text-embedding-3-large`) | `fp32` | 4.0 B | 114.44 GiB | **171.66 GiB** | Avoid `fp32` 3,072d unless Matryoshka-truncated to `512`–`1,024` dims |

## 3. `pgvector` vs. `Chroma` vs. `Qdrant` Architectural Comparison

| Engine | Best Fit | Index & Quantization | Operational & Cost Trade-Off |
| :--- | :--- | :--- | :--- |
| **`pgvector` (`PostgreSQL`)** | Teams already on Postgres needing ACID joins with RBAC/tenant tables (`< 10M` vectors) | HNSW, IVFFlat, `halfvec` (`fp16` 2x), `bit` binary quantization | Zero extra infra, strong transactional consistency; high managed-RDS RAM cost at 10M+ `fp32` vectors |
| **`Chroma`** | Local dev, prototyping, small-to-medium embedded collections (`< 2M` vectors) | HNSW (`hnswlib`), SQLite/Parquet local or client-server | Fast onboarding; lacks mature multi-tenant sharding, advanced RBAC, and built-in scalar/binary quantization tuning at massive scale |
| **`Qdrant`** | High-throughput production search (`10M–1B+` vectors), strict payload filtering, tight RAM budgets | Filterable HNSW, scalar (`int8` 4x) & binary (`32x`) quantization, mmap on-disk vectors | Best RAM-to-recall efficiency via quantization + disk rescoring; adds a separate stateful service to operate |

### Cost-Optimization Rules Before Upgrading Hardware

1. **Matryoshka Dimension Truncation:** Modern embeddings trained with Matryoshka Representation Learning retain ~97–99% retrieval quality when truncated from `3,072` -> `1,024` or `1,536` -> `512` dims, cutting RAM by **3x immediately**.
2. **Oversample + Disk Rescore:** Keep `binary` or `int8` quantized vectors in RAM for HNSW traversal, fetch top `4 * K` candidate IDs, and rescore with exact `fp32` vectors read sequentially from NVMe SSD.
3. **Tenant Partitioning:** In `pgvector`, partition by `tenant_id` (or partial HNSW indexes) so per-tenant queries scan small warm indexes rather than evicting a monolithic global graph.

See [`rag_mlops_reference_engine.py`](rag_mlops_reference_engine.py) (`estimate_vector_db_footprint`) for exact RAM & monthly cost calculations.
