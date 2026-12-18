# Project 19: Governed AI Engineering Assistant

## Business Requirements
Redact customer PII, block prompt-injection attempts, and enforce a mandatory human-in-the-loop (HITL) review flag on all AI responses.

## Architecture

```mermaid
flowchart TB
    PROMPT["User Prompt"] --> PII["PII Redactor (Email /<br/>PAN)"] --> INJ{"Prompt Injection?"}
    INJ -->|"Yes"| BLK["Block + Audit"]
    INJ -->|"No"| ANS["Read-Only Guidance +<br/>HITL Flag"]
```

## Prerequisites
- Python `>=3.11` managed via `uv`
- Dependencies installed from `python-fullstack-engineering/pyproject.toml` (`uv sync --extra dev`)
- Synthetic datasets available under `datasets/synthetic/`

## Installation & Run Command

```bash
cd python-fullstack-engineering
uv run python projects/19_governed_ai_engineering_assistant/governed_ai_engineering_assistant.py
```

## Security Controls
- Regex PII scrubbing before retrieval, prompt-injection pattern blocking, and `requires_human_review=True`.
- Uses deterministic synthetic data only (zero real PII, PANs, IBANs, or production credentials).

## Limitations
- Uses deterministic pattern matching and static guidance rather than an external LLM API.

## Troubleshooting
- Test both benign prompts with synthetic emails and adversarial override prompts.

## Extension Exercises
- Add semantic retrieval over local markdown docs with citation grounding and audit logging.

## Interview Defense Questions
1. Why must PII redaction happen before a prompt is sent to any LLM or retrieval index?
2. Why is human-in-the-loop mandatory for AI-assisted changes in regulated banking environments?
