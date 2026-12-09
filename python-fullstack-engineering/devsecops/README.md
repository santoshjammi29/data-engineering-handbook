# DevSecOps, CI/CD & Regulated Change Management

Enterprise delivery pipelines, supply-chain security gates, progressive deployment strategies, and banking change governance:

| Directory | Contents | Primary Controls |
| :--- | :--- | :--- |
| [`azure-pipelines/`](azure-pipelines/README.md) | `ci-build-test.yml`, `cd-promote-environments.yml` | `CTRL-17`, `CTRL-26`, `CTRL-30` |
| [`github-actions/`](github-actions/README.md) | `python-fullstack-ci.yml` (minimal permissions, SHA-pinned actions) | `CTRL-17`, `CTRL-26`, `CTRL-31` |
| [`security-scanning/`](security-scanning/README.md) | SAST/SCA (`bandit`, `ruff`, `pip-audit`) & SBOM + Cosign signing | `CTRL-17`, `CTRL-26`, `CTRL-31` |
| [`deployment-patterns/`](deployment-patterns/README.md) | Blue-green, canary, and automated rollback runbooks | `CTRL-28`, `CTRL-30` |
| [`change-management/`](change-management/README.md) | ServiceNow / SM9 change ticket & maker-checker approval gates | `CTRL-04`, `CTRL-30` |
