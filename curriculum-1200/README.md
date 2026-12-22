# Data Engineering and Platform Architecture (1,200 Concepts)

> Version `1.0.0` · Date `2026-12-21` · Interactive hub on [moderndataengineer.uk/curriculum-1200](https://moderndataengineer.uk/curriculum-1200)

| Metric | Count |
| :--- | ---: |
| Tracks | 6 |
| Modules | 120 |
| Concepts | 1200 |
| Interview Drills | 240 |
| Advanced Cases | 120 |
| Cross-Track Projects | 12 |
| Verified Python 3 Labs | 12 |

## Tracks

| Track | Title | Modules | Concepts | Reference Source |
| :--- | :--- | ---: | ---: | :--- |
| [`sql`](tracks/sql.md) | SQL Server and Azure SQL | 20 | 200 | `SQL_Server_Azure_SQL_200.pdf` |
| [`spark`](tracks/spark.md) | Databricks, Apache Spark, Spark SQL and PySpark | 20 | 200 | `Databricks_Spark_SQL_PySpark_200.pdf` |
| [`syn`](tracks/syn.md) | Azure Synapse Analytics | 20 | 200 | `Azure_Synapse_Analytics_200.pdf` |
| [`adf`](tracks/adf.md) | Azure Data Factory | 20 | 200 | `Azure_Data_Factory_200.pdf` |
| [`ops`](tracks/ops.md) | Azure DevOps and platform engineering | 20 | 200 | `Azure_DevOps_200.pdf` |
| [`ai`](tracks/ai.md) | AI data engineering | 20 | 200 | `AI_Data_Engineering_200.pdf` |

## Projects & Verification Labs

- [12 Cross-Track Projects & 12 Verified Python 3 Labs](projects-and-labs.md)
- Canonical cleaned dataset: [`data_engineering_1200.json`](data_engineering_1200.json)
- Local verification runner: [`verify_labs.py`](verify_labs.py) (`python3 curriculum-1200/verify_labs.py`)

## Fixes Applied Over Source Export

- `ops-022`: Corrected `example.language` from `T-SQL` to `Shell` for `"${ENV:?environment required}"`.
- `spark-092`: Removed stray PDF-wrap space in `"yyyy-MM-dd HH:mm: ss"` → `"yyyy-MM-dd HH:mm:ss"`.

## Scope & Execution Notes

- **Structure:** tracks > modules > concepts. Module IDs use track-NN. Concept IDs use track-NNN and retain the handbook number. Drill IDs use module ID plus a question suffix. Source pages are one-based.
- **Study Flow:** Read the definition, inspect the example, attempt the two interview questions, then explain the advanced case using its evidence and acceptance test. Projects combine modules in the listed order.
- **Scope:** Handbook entries are normalized from PDF text. Example fragments may need surrounding context, packages, permissions and synthetic data. Case studies, paths and verification labs are new instructional material.
- **Execution:** Only the 12 verification labs were executed locally. Their Python 3 code sets result. The two SQL simulations use SQLite. No live cloud resources or production services were used. Review code before running it in a disposable environment.
