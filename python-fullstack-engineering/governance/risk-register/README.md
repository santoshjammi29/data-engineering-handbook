# Platform Risk Register

| Risk ID | Risk Description | Likelihood | Impact | Controls | Residual Risk | Owner |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| RISK-01 | Floating-point rounding drift in ledger or regulatory totals | Medium | High | `CTRL-08`, `CTRL-10` | Low | Core Banking Eng |
| RISK-02 | PII/PAN leakage into application logs or AI prompts | Medium | Critical | `CTRL-07`, `CTRL-16`, `CTRL-24` | Low | Data Privacy |
| RISK-03 | Supply-chain compromise via mutable CI actions or unpinned packages | Medium | Critical | `CTRL-17`, `CTRL-26`, `CTRL-31` | Low | DevSecOps |
| RISK-04 | Unauthorized single-actor production change or transfer approval | Low | Critical | `CTRL-02`, `CTRL-04`, `CTRL-30` | Low | Change Management |
| RISK-05 | Public exposure of ADLS Gen2 lakehouse or Azure Key Vault | Low | Critical | `CTRL-06`, `CTRL-20`, `CTRL-29` | Low | Cloud Networking |
| RISK-06 | Silent ETL schema drift breaking downstream BCBS 239 reporting | High | High | `CTRL-09`, `CTRL-12`, `CTRL-23` | Low | Data Engineering |
| RISK-07 | Upstream partner outage cascading into API thread exhaustion | Medium | High | `CTRL-15`, `CTRL-18`, `CTRL-25` | Low | SRE |
