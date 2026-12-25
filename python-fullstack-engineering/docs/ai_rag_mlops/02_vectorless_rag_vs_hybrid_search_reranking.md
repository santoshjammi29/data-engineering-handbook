# 02 — Vectorless RAG vs. Hybrid Search & Reranking

> **Engineering Principle:** Embeddings are not mandatory for RAG. Start with **Vectorless RAG** when documents are structured, exact identifiers matter, or corpus size fits fast lexical/tree indexes; adopt **Hybrid Search (BM25 + Dense) + Reranking** when semantic paraphrasing and lexical precision must work together.

## 1. Vectorless RAG Patterns

Vectorless RAG retrieves context without generating or storing dense float embeddings:

1. **BM25 / BM25F Lexical Retrieval:** Tokenized inverted index with term-frequency saturation and inverse document frequency. Ideal for error codes (`OOM-137`), SKU IDs, SQL table names (`fact_settlement_events`), and acronyms (`DP-700`, `DEA-C01`). For example, `moderndataengineer.uk` ships a compact client-side MiniSearch BM25F index across 14,000+ records with zero vector DB infrastructure.
2. **Page-Tree / Section-Index Navigation:** For structured specs, financial filings, and handbooks, an LLM navigates a compact Table-of-Contents tree (`document -> section -> subsection summary`) via tool calls to load exact pages verbatim — avoiding chunk-boundary fragmentation.
3. **AST / Schema-Aware Retrieval:** For codebases and SQL warehouses, structural parsers (`ast`, `sqlglot`, `tree-sitter`) resolve exact symbol definitions and lineage graphs rather than nearest-neighbor text chunks.

## 2. Dense Vector Search vs. Hybrid Search

| Approach | Strengths | Weaknesses | Typical Latency |
| :--- | :--- | :--- | :--- |
| **Vectorless (BM25F / Tree)** | Zero embedding cost, exact keyword/ID recall, deterministic debugging | Misses synonyms/paraphrases ("slow shuffle" vs "disk spill") | 1–15 ms |
| **Dense Vector Only (HNSW)** | Captures semantic similarity and multilingual paraphrasing | Weak on rare IDs, exact error codes, numbers, negation | 10–40 ms |
| **Hybrid (BM25 + Dense + RRF)** | Best recall across exact tokens AND conceptual queries | Requires maintaining both lexical and vector indexes | 20–60 ms |
| **Hybrid + Cross-Encoder Rerank** | Highest top-5 precision; resolves subtle query-document interactions | Adds 80–250 ms GPU/API inference on top-K candidates | 100–300 ms |

## 3. Reciprocal Rank Fusion (RRF)

When combining BM25 scores (unbounded positive floats) and Cosine similarity (`[-1, 1]`), raw score normalization is brittle. **Reciprocal Rank Fusion (RRF)** fuses ranked lists using rank positions only:

$$\text{RRF}(d) = \sum_{i \in \{\text{bm25}, \text{dense}\}} \frac{w_i}{k + r_i(d)}$$

- Standard smoothing constant: $k = 60$ (prevents rank-1 outliers from dominating while rewarding documents ranked highly by *both* retrievers).
- Example: Document `A` ranked #1 in BM25 and #4 in Dense gets $\frac{1}{61} + \frac{1}{64} = 0.0320$, beating a document ranked #2 in Dense only ($\frac{1}{62} = 0.0161$).

```mermaid
flowchart LR
    Q["User Query"] --> BM25["Lexical Retriever (BM25 Top-50)"]
    Q --> DENSE["Dense HNSW Retriever (Cosine Top-50)"]
    BM25 -->|"Ranked IDs"| RRF["Reciprocal Rank Fusion (k = 60)"]
    DENSE -->|"Ranked IDs"| RRF
    RRF -->|"Top-20 Candidates"| CE["Cross-Encoder Reranker"]
    CE -->|"Top-5 High-Precision Chunks"| LLM["Generator LLM"]
```

## 4. Two-Stage Retrieval & Cross-Encoder Reranking

1. **Stage 1 — High-Recall Bi-Encoder + BM25:** Bi-encoders embed queries and documents independently, allowing pre-computed HNSW indexes. Retrieve $K_{\text{cand}} = 20\text{–}50$ candidates fast.
2. **Stage 2 — High-Precision Cross-Encoder:** A cross-encoder (`bge-reranker-v2-m3`, Cohere Rerank, or FlashRank) scores `(query, chunk)` pairs jointly with full cross-attention. Rerank only the top 20–50 candidates down to the final $K = 4\text{–}8$ chunks injected into the prompt.

## 5. Production Chunking Rules of Thumb

- **Chunk Size:** `300–600` tokens with `10–15%` overlap for prose; **preserve structural boundaries** (Markdown headings, SQL DDL blocks, Python functions) so code or tables are never sliced mid-row.
- **Contextual Headers:** Prepend `document_title > h1 > h2` to every stored chunk before embedding so isolated paragraphs retain entity context (e.g., knowing a rate limit applies to Snowflake rather than Databricks).
- **Parent-Child Retrieval:** Index small child chunks (`250` tokens) for sharp matching, then fetch the parent section (`1,000` tokens) to give the LLM complete reasoning context.

See [`rag_mlops_reference_engine.py`](rag_mlops_reference_engine.py) (`reciprocal_rank_fusion`) for a pure-stdlib RRF scorer verified in [`verify_ai_rag_mlops.py`](verify_ai_rag_mlops.py).
