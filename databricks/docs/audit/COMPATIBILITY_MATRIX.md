# Compatibility matrix

| Runtime | Scope | Result |
| --- | --- | --- |
| Python 3.11 | Generation, AST, bundle schema and unit tests | Executed |
| Spark 3.5.10 and OSS Delta 3.2.1 | 46 T2 recipes, shared Delta lab and a negative verification test | Local suite |
| Databricks Runtime and Unity Catalog | T3 and managed behaviors from T0/T1 designs | No workspace execution |
| Lakeflow, Photon, SQL Warehouses and Model Serving | Managed integration | Requires explicit workspace evidence |

See [generated tier eligibility](../verification.md). T0 covers reference material, T1 simulation or Python examples, T2 local execution eligibility, and T3 workspace execution eligibility.
