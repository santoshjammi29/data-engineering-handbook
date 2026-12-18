# 09.04 — Governed AI, RAG, Bounded Agentic Systems & Model Risk Management (MRM)

> **Navigation:** [Level 09](../README.md) · [← Governance & ADRs](../03_governance_modernization_adrs/README.md) · [Track Home](../../README.md)

## Objectives
- Build **governed RAG** pipelines that enforce document-level **RBAC ACLs before retrieval** and require verifiable source citations.
- Constrain **agentic AI systems** with strict **bounded tool allowlists**, read-only defaults, and **Human-in-the-Loop (HITL)** approval gates for state-mutating actions.
- Apply **Model Risk Management (SR 11-7 / EU AI Act)** controls: model cards, deterministic eval thresholds, drift monitoring, and immutable audit logs.
- Defend against **direct and indirect prompt injection** in untrusted banking documents and customer notes.

## Runnable Examples

```bash
uv run python curriculum/09_staff_principal_architecture/04_governed_ai_rag_and_mrm/governed_ai_rag_and_mrm.py
```

Functions in [`governed_ai_rag_and_mrm.py`](governed_ai_rag_and_mrm.py):
1. `example_governed_rag_acl_retrieval` — Filters vector/document chunks by caller RBAC role *prior* to LLM context assembly and attaches citations.
2. `example_bounded_tool_agent_sandbox` — Enforces an explicit tool allowlist and blocks unauthorized destructive tool calls.
3. `example_mrm_model_card_validation_gate` — Validates a Model Risk Management (MRM) card for owner, tier, eval accuracy, and hallucination ceiling.
4. `example_hitl_approval_queue_gate` — Routes high-impact agent actions (`wire_transfer`, `grant_iam_role`) to a mandatory human approver queue.
5. `example_prompt_injection_defense_sanitizer` — Detects and blocks indirect prompt-injection patterns embedded in untrusted external text.
