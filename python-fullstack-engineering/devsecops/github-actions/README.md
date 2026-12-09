# GitHub Actions CI Workflow

[`python-fullstack-ci.yml`](python-fullstack-ci.yml) enforces:

- **Minimal Token Permissions**: Top-level `permissions: { contents: read }` (least privilege).
- **SHA-Pinned Actions**: Every third-party action (`actions/checkout`, `astral-sh/setup-uv`) is pinned to a full 40-character commit SHA to prevent mutable tag supply-chain attacks.
- **Deterministic Builds**: Uses `uv sync --frozen` and verifies matrix regeneration, Ruff linting, and `pytest`.
