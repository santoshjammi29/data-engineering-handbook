# STRIDE Threat Models

Threat modeling across all four architectural surfaces of the Banking Data Engineering & Intelligence Platform:

## 1. Backend API (FastAPI + PostgreSQL)

| STRIDE | Threat | Mitigation & Control |
| :--- | :--- | :--- |
| **Spoofing** | Forged JWT or stolen service credentials | OIDC signature/`iss`/`aud`/`exp` verification (`CTRL-01`), Managed Identity |
| **Tampering** | Mutating settled ledger rows or replaying payments | Append-only ledger + idempotency keys (`CTRL-11`) + hash chain (`CTRL-13`) |
| **Repudiation** | Disputing who approved a high-value transfer | Maker-checker enforcement (`CTRL-04`) + immutable audit log (`CTRL-13`) |
| **Information Disclosure** | Over-fetching PII via mass assignment or SQL injection | Pydantic `response_model` (`CTRL-05`), parameterized SQLAlchemy, PII redaction (`CTRL-07`) |
| **Denial of Service** | Unbounded pagination or API flood | `Query(le=200)` + rate limiting (`CTRL-15`) + HPA |
| **Elevation of Privilege** | Analyst invoking approver endpoints (BOLA/BFLA) | Server-side RBAC dependencies (`CTRL-02`) |

## 2. Lakehouse ETL (Polars / DuckDB / PySpark / ADLS Gen2)

| STRIDE | Threat | Mitigation & Control |
| :--- | :--- | :--- |
| **Spoofing** | Unauthorized pipeline writing to Gold tables | Service Principal `run_as` (`databricks.yml`), Unity Catalog RBAC |
| **Tampering** | Corrupt or duplicate partner CSV/JSON drops | Schema contracts (`CTRL-23`), DQ quarantine (`CTRL-09`), zero-variance recon (`CTRL-10`) |
| **Information Disclosure** | Public blob container or leaked shared key | `public_network_access_enabled = false`, `shared_access_key_enabled = false` (`CTRL-20`) |
| **Denial of Service** | Malicious giant file causing OOMKill | Streaming/lazy scans (`CTRL-22`), container memory limits |

## 3. AI Assistant (RAG & Tool-Calling Agents)

| STRIDE | Threat | Mitigation & Control |
| :--- | :--- | :--- |
| **Spoofing / Elevation** | Indirect prompt injection executing privileged tools | Prompt-injection classifier (`CTRL-16`), read-only tool allow-list, human maker-checker for mutations |
| **Information Disclosure** | Cross-tenant RAG retrieval or PII leakage to LLM | Document-level ACL filtering before retrieval, Presidio/regex PII redaction (`CTRL-07`) |
| **Tampering** | Hallucinated financial figures presented as facts | Strict Pydantic grounded citations + deterministic SQL/DuckDB tool execution |

## 4. Analyst Frontend (Streamlit / Next.js)

| STRIDE | Threat | Mitigation & Control |
| :--- | :--- | :--- |
| **Tampering / XSS** | Script injection via untrusted transaction memos | CSP, `X-Content-Type-Options: nosniff`, framework auto-escaping (`CTRL-27`) |
| **Information Disclosure** | Sensitive tables cached in shared browser storage | `Cache-Control: no-store`, masked PAN/IBAN display (`CTRL-07`) |
