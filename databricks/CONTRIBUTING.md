# Contribute a Databricks recipe

[Curriculum](docs/curriculum/index.md) · [Development guide](docs/development.md) · [Verification tiers](docs/verification.md)

## Find the editable source

| Change | Edit here | Verify with |
| --- | --- | --- |
| Notebook recipe | [Module generators](src/handbook/generators/) using the [recipe-to-generator map](docs/development.md) | `make build` then `make build-check` |
| Generated README module table | [README generator](src/handbook/readme/) and its underlying module data | `make docs` then `make readme-check` |
| Bundle target or resource | [Bundle configuration](databricks.yml) and [resource definitions](resources/) | Validate the intended target with the Databricks CLI and its required credentials. |
| Operational procedure | [Runbooks](reference/runbooks/) | Follow the steps in the stated runtime and record the recovery signal. |

## Verify a recipe locally

From the repository root with uv and make installed:

```sh
make install
make build
make build-check
make check
```

Review the generator and the regenerated notebook together. A drift failure means that a generated file differs from its source. Regenerate it and inspect the diff before committing.

Run `bash .githooks/install-hooks.sh` once after cloning to install the local `gitleaks` and large-file pre-commit hook.

## Report what ran

Use the [verification tiers](docs/verification.md) to distinguish source validation, simulated behavior, local Spark execution and workspace execution. For a workspace-only feature, include the runtime and permissions used or identify the check still pending. Keep production deployment separate from recipe validation. See [the developer guide](docs/development.md) for authoring conventions.
