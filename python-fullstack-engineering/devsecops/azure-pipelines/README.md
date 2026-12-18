# Azure Pipelines CI/CD Blueprints

- [`ci-build-test.yml`](ci-build-test.yml): Runs `uv sync --frozen`, `ruff check`, `pytest`, and publishes JUnit test artifacts on every PR and push to `main`.
- [`cd-promote-environments.yml`](cd-promote-environments.yml): Promotes immutable signed artifacts through `bdeip-dev` -> `bdeip-staging` -> `bdeip-prod` using Azure DevOps Environment approvals (maker-checker) and canary increments (`10% -> 50% -> 100%`) with automated rollback on SLO failure.
