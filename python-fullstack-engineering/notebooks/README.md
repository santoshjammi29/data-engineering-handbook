# Clean Executable Banking Engineering Notebooks

All notebooks in this directory are committed **output-cleared** (`outputs: []`, `execution_count: null`) for clean Git diffs and zero accidental data leakage.

| Notebook | Focus | Controls Demonstrated |
| :--- | :--- | :--- |
| [`01_python_decimal_and_collections.ipynb`](01_python_decimal_and_collections.ipynb) | Exact `Decimal` currency math, `ROUND_HALF_EVEN`, `Counter`, `defaultdict`, `frozenset` | `CTRL-08` |
| [`02_polars_duckdb_banking_analytics.ipynb`](02_polars_duckdb_banking_analytics.ipynb) | Polars LazyFrame transformations, DuckDB SQL aggregations, zero-copy Arrow exchange | `CTRL-12`, `CTRL-22` |
| [`03_reconciliation_and_data_quality.ipynb`](03_reconciliation_and_data_quality.ipynb) | Automated DQ quarantine routing, debit/credit zero-variance reconciliation, SHA-256 audit digest | `CTRL-09`, `CTRL-10`, `CTRL-13` |
