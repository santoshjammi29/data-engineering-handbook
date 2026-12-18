# Contribute a system design

[Reader guide](README.md) · [Topic catalog](manifest.json)

| What you are writing | Where it belongs | Worked example |
| --- | --- | --- |
| A lesson with prerequisites and a sequence to follow | [Curriculum modules](modules/) | [Lakehouse and medallion architecture](modules/01_lakehouse_and_medallion_architecture/README.md) |
| A decision between competing designs | [Architecture guides](reference/architectures/) | [Delta, Iceberg and Hudi trade-offs](reference/architectures/01_storage_format_tradeoff_matrix_delta_iceberg_hudi.md) |
| Recovery steps for an operator | [Incident runbooks](reference/runbooks/) | [Cross-region split-brain recovery](reference/runbooks/01_cross_region_split_brain_conflict_resolution.md) |

## Make the decision reproducible

Describe the workload and the constraint that changes the decision. Show the write path, the failure condition, and what the operator can observe. For a trade-off, explain when each option wins. For a runbook, name the signal that permits normal operation to resume. Link the relevant [diagram and its description](docs/whiteboard_diagrams/README.md).

## Check your change

From the repository root, use Python 3 to browse the modules, read a design and check the handbook structure.

```sh
python3 scripts/interactive_shell.py --modules
python3 scripts/interactive_shell.py --view architectures/03_global_active_active_lakehouse_replication.md
python3 scripts/run_tests.py
```

For a new catalog entry, update its path and classification in [manifest.json](manifest.json) using the [taxonomy](../docs/shared/TAXONOMY.md). Run `bash scripts/install-hooks.sh` once after cloning to install the local `gitleaks` and large-file pre-commit hook. In the PR, link the design, its operational consequence, and any primary specification behind the decision.
