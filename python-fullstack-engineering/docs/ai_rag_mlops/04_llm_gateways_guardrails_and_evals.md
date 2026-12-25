# 04 — LLM Gateways, Guardrails & Automated Evals

> **Rule of Production:** Never let application microservices call raw LLM provider SDKs directly without a central **LLM Gateway**, deterministic **Guardrails**, and CI-blocking **Evaluation Gates**.

## 1. LLM Gateway Architecture

An LLM Gateway (e.g., LiteLLM Proxy, Cloudflare AI Gateway, Portkey, or Envoy AI Gateway) sits between services and model providers (`OpenAI`, `Anthropic`, `Azure OpenAI`, `Bedrock`, `vLLM`):

```mermaid
flowchart LR
    APP["Application / Agent Service"] --> GW["LLM Gateway"]
    GW --> AUTH["Virtual API Keys & Per-Team Quotas"]
    AUTH --> CACHE{"Semantic Cache (Cosine >= 0.96)"}
    CACHE -->|"Cache Hit (Zero Token Cost)"| APP
    CACHE -->|"Cache Miss"| GUARD_IN["Input Guardrails (PII + Injection)"]
    GUARD_IN -->|"Blocked"| REJECT["403 Policy Rejection + Audit Log"]
    GUARD_IN -->|"Clean"| ROUTER["Complexity & Cost Router"]
    ROUTER -->|"Simple / Classify"| SMALL["Small Fast Model"]
    ROUTER -->|"Complex Synthesis"| LARGE["Frontier Model"]
    SMALL -->|"429 or 5xx Circuit Breaker"| FALLBACK["Fallback Region / Provider"]
    LARGE -->|"429 or 5xx Circuit Breaker"| FALLBACK
    SMALL --> GUARD_OUT["Output Guardrails (Schema + Grounding)"]
    LARGE --> GUARD_OUT
    FALLBACK --> GUARD_OUT
    GUARD_OUT --> APP
```

### Core Gateway Capabilities

1. **Model Routing by Complexity:** Route intent classification, SQL linting, and entity extraction to low-cost fast models; reserve frontier reasoning models for multi-hop synthesis. This commonly cuts total token spend by **40–70%**.
2. **Semantic Caching:** Embed incoming normalized prompts for deterministic FAQ/support endpoints; on cosine similarity `>= 0.96` (with strict tenant isolation), return cached completions in `< 20 ms`.
3. **Fallback & Circuit Breakers:** Track sliding-window `429 RateLimit` and `5xx` error rates per deployment; trip open for 30–60s and automatically fail over to a secondary region or provider with identical JSON schema enforcement.
4. **Chargeback & Rate Limits:** Issue virtual per-service keys enforcing RPM/TPM caps and daily USD soft/hard budgets.

## 2. Defense-in-Depth Guardrails

| Stage | Threat / Risk | Deterministic + Model Control |
| :--- | :--- | :--- |
| **Input Guardrail** | **Direct & Indirect Prompt Injection** (malicious instructions hidden inside retrieved docs/emails) | Strip control delimiters, treat retrieved context strictly as untrusted data, run lightweight classifier on user + retrieved text |
| **Input Guardrail** | **PII / Secret Leakage** (`SSN`, IBAN, API keys, `AKIA...`) | Regex + NER redaction (`Presidio`) replacing sensitive spans with reversible tokens (`<PERSON_1>`) before leaving VPC |
| **Tool Execution** | **Privilege Escalation** (agent calls `DROP TABLE` or reads another tenant's partition) | Inject `tenant_id` from verified JWT/session **outside** LLM tool parameters; enforce read-only SQL roles and allowlisted tools |
| **Output Guardrail** | **Schema Breakage / Hallucinated Facts / Toxicity** | Enforce `json_schema` / Pydantic validation, verify cited document IDs exist in retrieved set, and run policy checks before streaming final answer |

## 3. Automated Evals (Offline CI + Online Production)

Prompt engineering without regression evals is guessing. Split evaluation into **two continuous loops**:

### A. Offline CI Regression Gate (Runs on Every Prompt / Retriever PR)
Maintain a curated **Golden Dataset** (50–200 versioned `(query, expected_doc_ids, reference_answer, edge_case_tag)` records):
- **Deterministic Assertions (Zero LLM Cost, Fast):**
  - Valid JSON / Pydantic schema compliance (`100%` required).
  - Retrieval `Recall@K` (`>= 0.85`) and `MRR`.
  - Tool-call selection accuracy (`expected_tool == selected_tool`).
  - PII / forbidden-phrase regex negative checks.
- **LLM-as-a-Judge Metrics (Pairwise or Rubric Scored 1–5):**
  - **Context Precision / Relevance:** Were retrieved chunks actually useful?
  - **Faithfulness (Groundedness):** Is every claim in the answer supported by the retrieved context?
  - **Answer Completeness:** Did the answer address all parts of the user prompt?
- **CI Policy:** Fail the PR if faithfulness drops `> 2%`, `Recall@5` drops below threshold, or latency P95 regresses beyond SLA.

### B. Online Shadow & Production Evals
- Sample `5–10%` of live production traffic asynchronously to score faithfulness and detect ungrounded responses without adding user-facing latency.
- Feed low-scoring production traces directly back into the Golden Dataset every sprint.
