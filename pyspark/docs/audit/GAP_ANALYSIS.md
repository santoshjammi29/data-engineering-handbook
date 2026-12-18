# Gap analysis

| Severity | Path | Issue | Reproduction | Correction | Verification | Status |
| --- | --- | --- | --- | --- | --- | --- |
| High | 01_foundations/033_sql_to_pyspark_rosetta_stone.py | Spark 4.0.1 raises AttributeError on functions.try_cast | Run module 033 under local Spark 4.0.1 with ANSI mode | Use the supported Column method and test SQL/DataFrame parity | Compare expected rows, ties, invalid values and duplicate VIP keys | Implemented and run |
| High | 02_production_patterns/012_pytest_and_assert_dataframe_equal_testing_patterns.py | Expected values were produced by repeating the transformation's casts | Compare both branches of the original test | Use independent Decimal and UTC datetime literals and explicit schema | Verify malformed data, overflows, empty input, single row and duplicates | Implemented and run |
| High | 02_production_patterns/044_csv_ingestion_edge_cases_multiline_escaped_quotes_and_custom_delimiters.py | Spark 4.0.1 has no functions.try_to_date | Check F.try_to_date in the pinned interpreter | Use formatted try_to_timestamp followed by DATE cast in the five affected modules | Check valid leap day, invalid date and null date | Implemented. Runtime evidence below identifies the exercised paths |
| High | .github/workflows/ci.yml | Parent CI only compiled, linted and ran integrity tests | Inspect the original tests job | Add an explicit Java 17 and Spark 4.0.1 functional gate | Run the order tests and local Spark suite | Implemented |
| Medium | experiments/docs/images/dynamic_partition_pruning.png | Imported assets and historical Parquet increase clone size | Run git ls-tree -rl HEAD and git rev-list --objects --all | Use generators for future large fixtures and retain history | Compare current tree bytes and historical pack size | Measured. History preserved |

The [coverage matrix](COVERAGE_MATRIX.json) records catalog membership and the evidence level for each item. This is a targeted stabilization audit. It does not characterize the semantic correctness of every lesson, platform integration or imported project.
