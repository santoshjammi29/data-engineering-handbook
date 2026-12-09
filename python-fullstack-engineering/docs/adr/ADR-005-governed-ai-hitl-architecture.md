# ADR-005: Governed AI & Human-in-the-Loop (HITL) Architecture

- **Status:** Accepted
- **Date:** 2026-04-01
- **Deciders:** Principal Data Platform Architect, Chief Information Security Officer (CISO), Model Risk Management (MRM) Lead
- **Related:** [ADR-004](ADR-004-readonly-duckdb-analytics-sandbox.md)

## Context

Banking teams want LLM-assisted workflows for reconciliation break triage, SQL explanation, policy lookup, and incident summarization. However, unguarded LLM integrations in financial services introduce severe risks:
- **PII / PCI Leakage:** Sending customer names, PANs, IBANs, or account balances to external inference endpoints.
- **Prompt Injection & Tool Hijacking:** Malicious instructions embedded in transaction memos or external documents causing unauthorized tool calls.
- **Hallucinated Financial Advice / Fabricated Numbers:** LLMs inventing balances, regulatory citations, or root causes without verifiable evidence.
- **Model Risk Management (SR 11-7 / EU AI Act / DORA):** Lack of reproducibility, version tracking, and human accountability.

## Decision

Adopt a **Governed AI & Human-in-the-Loop (HITL)** architecture for all AI-assisted capabilities in the platform:

1. **Deterministic PII Redaction Gateway (Pre-Inference):** Every prompt and retrieved context passes through a deterministic regex + schema-based scrubber that masks PANs, IBANs, emails, phone numbers, and customer identifiers before any model call.
2. **Grounded Retrieval with Mandatory Citations:** AI assistants operate strictly over curated, access-controlled internal knowledge slices (runbooks, data contracts, policy docs, anonymized schemas). Responses must conform to a strict Pydantic output schema (`summary`, `citations[]`, `confidence`, `recommended_actions[]`) and fail closed if grounding evidence is absent.
3. **Prompt-Injection Defense & Read-Only Tooling:** System prompts are separated from untrusted data payloads; AI agents have **zero write/mutation permissions** against ledgers, payments, IAM, or production databases.
4. **Mandatory Human-in-the-Loop (HITL) Approval:** Any proposed remediation (e.g., posting a journal adjustment, approving a fraud hold release, or running a backfill) is emitted as a **draft action ticket** requiring explicit maker-checker human approval before execution.
5. **Full Telemetry & Model Auditability:** Log `model_id`, `prompt_template_version`, `retrieval_doc_ids`, `redaction_count`, `latency_ms`, `token_usage`, and `human_decision` (`approved` / `rejected` / `edited`) for MRM review.

## Consequences

- **Positive:** Satisfies banking security, GDPR/PCI minimization, and SR 11-7 model governance while still cutting analyst triage time by 50–70%.
- **Negative:** Prevents fully autonomous "zero-touch" AI ledger mutations — by design.
- **Mitigation:** Deterministic rule engines and tested Python workflows handle automated low-risk straight-through processing; LLMs remain advisory copilots bounded by HITL controls.
