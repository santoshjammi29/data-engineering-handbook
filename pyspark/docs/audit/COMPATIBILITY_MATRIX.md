# Compatibility matrix

| Runtime | Scope | Result |
| --- | --- | --- |
| Python 3.11 on Apple Silicon | Static checks and focused local Spark tests | Executed |
| Apache Spark 4.0.1 / Java 17 / pandas 2.2.3 / Arrow 23.0.1 / NumPy 2.2.6 | Local ANSI profile for modules 012, 033 and 044 plus safe-cast checks | Executed |
| Apache Spark 3.x | `Column.try_cast` call sites | Spark 4.0 introduced this method. Use the SQL expression in a version-specific implementation |
| Ubuntu 24.04 | GitHub Actions functional job | Configured with a separate static gate |
| Spark Connect, Delta integrations and platform adapters | Platform-specific modules | Outside the focused runtime test run |

References [Spark 4.0.1 Column.try_cast](https://spark.apache.org/docs/4.0.1/api/python/reference/pyspark.sql/api/pyspark.sql.Column.try_cast.html) and [formatted try_to_timestamp](https://spark.apache.org/docs/4.0.1/api/python/reference/pyspark.sql/api/pyspark.sql.functions.try_to_timestamp.html).
