# 🤖 Architecture Blueprint: Enterprise GenAI & Hybrid RAG Platform

![Enterprise RAG & Vector Data Architecture](../../../assets/whiteboards/rag_vector_search_data_pipeline.webp)
> *Architectural Blueprint: [Enterprise RAG & Vector Data Architecture](../docs/whiteboard_diagrams/README.md#rag-vector-search-data-pipeline). View full multi-persona breakdown and engine mechanisms in the master index.*

![Governed Agentic AI & Enterprise Vector Search Pipeline with ACL Propagation](../../../assets/whiteboards/governed_agentic_rag_pipeline_architecture.webp)
> *Architectural Blueprint: [Governed Agentic AI & Enterprise Vector Search Pipeline with ACL Propagation](../docs/whiteboard_diagrams/README.md#governed-agentic-rag-pipeline). View full multi-persona breakdown and engine mechanisms in the master index.*

A production-tested reference architecture for enterprise **Retrieval-Augmented Generation (RAG)** leveraging **Azure OpenAI Service**, **Azure AI Search (Hybrid + Semantic Ranker)**, **Azure AI Document Intelligence**, and **API Management**.

---

## 📑 Table of Contents
1. [Architecture Overview & Enterprise Requirements](#1-architecture-overview--enterprise-requirements)
2. [Target Architecture Diagram](#2-target-architecture-diagram)
3. [Document Ingestion & Indexing Pipeline](#3-document-ingestion--indexing-pipeline)
4. [Hybrid Query Execution & Reranking Flow](#4-hybrid-query-execution--reranking-flow)
5. [Enterprise Security, Guardrails & FinOps](#5-enterprise-security-guardrails--finops)
6. [Production Triage & Incident Runbook](#6-production-triage--incident-runbook)

---

## 1. Architecture Overview & Enterprise Requirements

Enterprise generative AI solutions must satisfy four non-negotiable requirements:
1. **Zero Hallucination / Strict Grounding**: Models must cite exact internal document sources and page numbers.
2. **Sub-Second Latency**: Query embedding, hybrid retrieval, reranking, and initial token streaming under 1.5 seconds.
3. **Multi-Tenant Security & ACL Trimming**: Users must only retrieve information they have verified Entra ID security permissions to view.
4. **Resilience & Rate Limit Protection**: Defend against Azure OpenAI `HTTP 429 (Too Many Requests)` using gateway-level token buckets and multi-region failover.

---

## 2. Target Architecture Diagram

```mermaid
flowchart TD
    subgraph Ingestion_Pipeline["Offline Document<br/>Ingestion & Chunking"]
        Docs[Raw Documents: PDF, Word, HTML] --> DocIntel[Azure AI Document Intelligence: Markdown Extraction]
        DocIntel --> Chunker["Semantic Markdown Chunker (512<br/>tokens + 64 overlap)"]
        Chunker --> EmbedModel["text-embedding-3-large (3072 dims)"]
        EmbedModel --> VectorStore[("Azure AI Search: HNSW + BM25 +<br/>Security Filters")]
    end

    subgraph Runtime_Query_Gateway["Online Query & Inference Gateway"]
        User([Client Enterprise User]) --> APIM[Azure API Management: Rate Limiting & Auth]
        APIM --> ContentSafety[Azure AI Content Safety: Prompt Shield & Jailbreak Check]
        ContentSafety --> QueryEmbed[Generate Query Embedding]
        QueryEmbed --> VectorStore
        VectorStore --> HybridSearch["Hybrid Search: Dense Vector + BM25<br/>Lexical"]
        HybridSearch --> SemanticRanker["Semantic Ranker (Cross-Encoder<br/>Re-rank)"]
        SemanticRanker --> PromptAsm["Prompt Assembly + Context<br/>Citations"]
        PromptAsm --> GPT4o[Azure OpenAI GPT-4o: Grounded Completion]
        GPT4o --> APIM
        APIM --> User
    end
```

---

## 3. Document Ingestion & Indexing Pipeline

### Layout-Aware Semantic Extraction
Standard naive text extraction strips table borders and collapses multi-column text into gibberish. We use **Azure AI Document Intelligence** with Markdown output:

```python
from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.core.credentials import AzureKeyCredential

client = DocumentIntelligenceClient(endpoint=AZURE_ENDPOINT, credential=AzureKeyCredential(AZURE_KEY))

with open("annual_report.pdf", "rb") as f:
    poller = client.begin_analyze_document("prebuilt-layout", analyze_request=f, output_content_format="markdown")
    result = poller.result()
    markdown_content = result.content
```

### Integrated Chunking & Vectorization
- **Chunk Size**: 512 tokens with 64-token overlap, aligned to markdown headings (`#`, `##`).
- **Embedding Model**: `text-embedding-3-large` (3072 dimensions) with cosine similarity metric.
- **Index Payload**: Stores chunk text, document URI, page number, and Entra ID security ACL array (`tenant_id`, `department_acl`).

---

## 4. Hybrid Query Execution & Reranking Flow

Pure vector search struggles on exact product serial numbers, legal codes, and acronyms; pure keyword search fails on semantic intent. **Hybrid Retrieval + Semantic Ranker** delivers state-of-the-art accuracy:

```mermaid
%%{init: {'sequence': {'actorMargin': 20, 'width': 120}}}%%
sequenceDiagram
    autonumber
    participant Client as User<br/>Application
    participant APIM as API Management<br/>Gateway
    participant Search as Azure AI<br/>Search
    participant LLM as Azure OpenAI<br/>(GPT-4o)

    Client->>APIM: 1. Send query("What are<br/>termination clauses in<br/>Section 14.2?")
    APIM->>Search: 2. Submit Hybrid Search<br/>(Vector +<br/>BM25) with tenant filter
    Search->>Search: 3. Compute HNSW dense vector<br/>distance & BM25 score
    Search->>Search: 4. Reciprocal Rank Fusion<br/>(RRF)<br/>combines candidate chunks
    Search->>Search: 5. Semantic Ranker<br/>(Cross-Encoder)<br/>reranks Top 5 chunks
    Search-->>APIM: 6. Return Top 5 highly<br/>relevant<br/>grounded chunks
    APIM->>LLM: 7. Forward system prompt +<br/>context<br/>chunks + user question
    LLM-->>APIM: 8. Stream response tokens<br/>with<br/>verifiable citations
    APIM-->>Client: 9. Render grounded answer to<br/>user
```

---

## 5. Enterprise Security, Guardrails & FinOps

### 1. Zero Trust Ingress & Private Link
- Azure OpenAI and Azure AI Search public endpoints are **disabled**.
- Traffic travels strictly over Azure Private Endpoints inside dedicated spoke subnets.

### 2. Guardrails with Azure AI Content Safety
- **Prompt Shield**: Detects adversarial jailbreaks and indirect prompt injection attempts.
- **PII Redaction**: Strips Social Security Numbers, Credit Card numbers, and passwords prior to model submission.

### 3. API Management Throttling & Failover
- Token bucket rate limiting per subscription key prevents a single department from exhausting tenant quotas.
- Automatic circuit-breaker failover switches between primary region (`East US`) and secondary region (`North Central US`) when `HTTP 429` is detected.

---

## 6. Production Triage & Incident Runbook

### Incident 1: HTTP 429 Token Limit Exceeded (Rate Throttling)
- **Symptom**: Application experiences intermittent request drops and `RateLimitExceeded` error codes.
- **Root Cause**: Batch jobs or sudden user traffic spikes exceeded Provisioned Throughput Units (PTU) or TPM limits.
- **Remediation**:
  1. Route traffic through **Azure API Management** with round-robin load balancing across two Azure OpenAI regions.
  2. Implement exponential backoff with jitter on client applications using the official Azure SDK.
  3. Deploy Provisioned Throughput Units (PTU) for guaranteed latency and throughput SLAs.

### Incident 2: Retrieval Irrelevance / Model Hallucinations
- **Symptom**: LLM produces generalized responses without referencing internal enterprise documents.
- **Root Cause**: Low retrieval recall; relevant chunks were scored below threshold during vector search.
- **Remediation**:
  1. Verify **Semantic Ranker** is active in the AI Search query payload.
  2. Inspect chunk sizes: Reduce chunk size from 1500 tokens to 512 tokens to improve embedding granularity.
  3. Incorporate metadata field boosting (e.g. giving higher weight to `title` and `keywords` fields).

---

[← Back to Main Cheat Sheet](../README.md)

---

## 4. Azure AI Search Hybrid Retrieval & Enterprise Agent Evaluation

Production RAG architectures on Azure combine **Azure AI Search hybrid retrieval** (dense vector embeddings + sparse BM25 + cross-encoder semantic reranker) with automated **LLM-as-a-judge evaluation**.

```mermaid
flowchart TD
    subgraph QueryIngress["User Query"]
        Q["'How do I configure managed<br/>identity for ADF?'"]
    end

    subgraph HybridEngine["Azure AI Search Hybrid Retrieval"]
        Dense["Dense Vector Search<br/>(text-embedding-3-large, 3072-dim)"]
        Sparse["Sparse Lexical Keyword Search<br/>(BM25)"]
        RRF["Reciprocal Rank Fusion (RRF<br/>Algorithm)"]
        Reranker["Cross-Encoder Semantic Reranker<br/>(Top 5 Passages)"]
    end

    subgraph LLMGateway["Azure OpenAI Service<br/>(Private Endpoint)"]
        GPT4["GPT-4o Grounded Synthesis"]
        EvalJudge["Agent Evaluation: Groundedness &<br/>Hallucination Score"]
    end

    Q --> Dense & Sparse --> RRF --> Reranker --> GPT4 --> EvalJudge
```

### Production Implementation: Azure AI Search Hybrid Querying in Python
```python
from azure.search.documents import SearchClient
from azure.search.documents.models import VectorizedQuery
from azure.identity import DefaultAzureCredential

# Execute hybrid retrieval with semantic reranking
search_client = SearchClient(
    endpoint="https://ai-search-prod.search.windows.net",
    index_name="kb-docs-hybrid-index",
    credential=DefaultAzureCredential()
)

vector_query = VectorizedQuery(
    vector=[0.021, -0.014, ...], # 3072-dimensional embedding
    k_nearest_neighbors=50,
    fields="content_vector"
)

results = search_client.search(
    search_text="ADF Managed Identity ADLS Gen2",
    vector_queries=[vector_query],
    query_type="semantic",
    semantic_configuration_name="default-semantic-config",
    top=5
)
```

### Key RAG Security & Evaluation Invariants:
- **Zero Public Ingress**: Azure OpenAI and AI Search communicate strictly across Azure Private Link private endpoints.
- **Automated Groundedness Guardrails**: Answers must score $\ge 0.85$ on faithfulness before returning to enterprise consumers.
