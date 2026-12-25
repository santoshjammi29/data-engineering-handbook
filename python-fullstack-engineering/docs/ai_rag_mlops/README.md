# Production AI, Agentic Workflows, RAG & MLOps Reference

> **Purpose:** Bridge the gap between toy notebook demos and production-grade Agentic AI, Retrieval-Augmented Generation (RAG), LLM Gateways, and full-lifecycle MLOps (`MLflow` + `DVC` + drift monitoring).

## Architecture Overview

```mermaid
flowchart LR
    U["User or API Request"] --> GW["LLM Gateway & Guardrails"]
    GW -->|"Route (Policy & PII Check)"| ORCH["LangGraph StateGraph Orchestrator"]
    ORCH -->|"Checkpoints (HITL)"| PG[("Postgres Checkpointer")]
    ORCH -->|"Hybrid Query (BM25 + Dense)"| RET["Hybrid Retriever + Cross-Encoder Reranker"]
    RET --> VDB[("pgvector / Qdrant / Chroma")]
    ORCH -->|"Telemetry & Evals"| LS["LangSmith Observability"]
    DATA[("DVC Versioned Corpus")] -->|"Track Metrics & Artifacts"| MLF["MLflow Model Registry"]
    MLF -->|"Promote @champion"| ORCH
    LS -->|"PSI & Latency Drift"| MON["Drift & Quality Alerts"]
```

## Module Index

| File | Topic | Key Takeaways |
| :--- | :--- | :--- |
| [`01_langchain_langgraph_deep_agents.md`](01_langchain_langgraph_deep_agents.md) | LangChain, LangGraph & Deep Agents | Runnable composition vs stateful cyclic `StateGraph`, Postgres checkpointing, `interrupt_before` HITL, planner-executor-critic subgraphs |
| [`02_vectorless_rag_vs_hybrid_search_reranking.md`](02_vectorless_rag_vs_hybrid_search_reranking.md) | Vectorless RAG vs Hybrid Search | BM25 / AST / page-tree vectorless retrieval vs HNSW dense vectors, Reciprocal Rank Fusion (`RRF`), Cross-Encoder reranking |
| [`03_langsmith_observability_and_vector_db_cost_math.md`](03_langsmith_observability_and_vector_db_cost_math.md) | LangSmith & Vector DB Cost Math | Trace span attribution, Recall@K/faithfulness evals, `pgvector` vs `Chroma` vs `Qdrant` RAM & quantization (`fp32`/`int8`/`binary`) math |
| [`04_llm_gateways_guardrails_and_evals.md`](04_llm_gateways_guardrails_and_evals.md) | LLM Gateways, Guardrails & Evals | Complexity routing, semantic caching, circuit breakers, prompt-injection/PII defense, golden CI regression gates |
| [`05_mlops_mlflow_dvc_drift_monitoring.md`](05_mlops_mlflow_dvc_drift_monitoring.md) | MLOps: MLflow, DVC & Drift | Content-addressed `DVC` pipelines, `MLflow` `@challenger`/`@champion` aliases, `PSI` & KS drift thresholds |
| [`rag_mlops_reference_engine.py`](rag_mlops_reference_engine.py) | Pure-Stdlib Reference Engine | Runnable RRF hybrid scorer, vector DB RAM/cost estimator, PSI drift calculator, deterministic `StateGraph` checkpointer |
| [`verify_ai_rag_mlops.py`](verify_ai_rag_mlops.py) | Verification Suite | Deterministic assertions covering all engine calculations and stateful HITL transitions |

## Quick Verification

Run the standalone pure-stdlib verification suite from the repository root:

```bash
python3 python-fullstack-engineering/docs/ai_rag_mlops/verify_ai_rag_mlops.py
```

## Cross-Links

- [Python Full-Stack Track Home](../../README.md)
- [Architecture Docs & Case Studies](../README.md)
- [Governed AI HITL ADR](../adr/README.md)
