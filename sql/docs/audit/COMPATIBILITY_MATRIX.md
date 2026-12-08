# Compatibility matrix

| Runtime | Scope | Result |
| --- | --- | --- |
| SQLite 3.54.0 (host Python) | All 105 local fixtures | Passed. Three full contracts and 102 legacy row-count checks |
| DuckDB 1.4.3 with Python 3.11 | 001 and 038, including the DuckDB DATE-minus-INTEGER expression | Passed. 103 exercises lack a DuckDB variant |
| PostgreSQL, SQL Server, Spark SQL, Databricks SQL, Snowflake, BigQuery | Existing concepts and local analogues | Engine execution pending |
| dbt | Imported track | See its own CI job and requirements |

The runner distinguishes integral results from decimal results, retains duplicate rows, and honors ordering only when the contract specifies it. DuckDB fixed-point and SQLite floating-point representations are normalized for the two shared contracts.
