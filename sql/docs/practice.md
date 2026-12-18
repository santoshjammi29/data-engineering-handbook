# Daily SQL practice

Start with SQL-001 for explicit query scopes, grouping and result reconciliation. Continue with SQL-031 to separate ranking ties from deterministic ordering, then SQL-038 for date arithmetic and window functions. These drills use synthetic fixtures with complete ordered result contracts. Budget 25, 20 and 30 minutes respectively.

```sh
python scripts/practice.py list --level L2
python scripts/practice.py search "query execution"
python scripts/practice.py list --api ROW_NUMBER
python scripts/practice.py start SQL-038
python scripts/practice.py hint SQL-038 --step 2
python scripts/practice.py expected SQL-038
python scripts/practice.py test SQL-038
python scripts/practice.py solution SQL-038 --dialect duckdb
```

`start` prints a path under `.practice/`. Write only your query in that file. The grader loads the fixture and checks column names, types, all rows and order. For DuckDB, install the pinned requirements and run `test SQL-038 --dialect duckdb`. The DuckDB solution uses date-minus-integer arithmetic. SQLite uses a date modifier.

Replay a missed exercise or schedule a bounded set of tasks:

```sh
python scripts/practice.py mark SQL-038
python scripts/practice.py review
python scripts/practice.py session --duration 60 --weak
python scripts/practice.py interview --duration 30
python scripts/practice.py progress
python scripts/practice.py reset SQL-038
```

Interview mode fits tasks into the requested time budget. Keep a timer beside your editor. Progress and backups stay in the Git-ignored practice directory. Reset saves the previous attempt under a distinct filename.

To broaden practice, browse the full catalog and use `python scripts/run_all_exercises.py --exercise SQL-038` to execute a reference. Catalog items labeled **reference** are available to study and execute against their fixture. They await full-result submission grading. See the [gap analysis](audit/GAP_ANALYSIS.md).

## Shared scenario

SQL-038 uses the [ACTIVITY-STREAKS-001 fixture](../fixtures/shared/activity-streaks.json). Compare the date-modifier solution with DuckDB's date-minus-integer variant, then run the [PySpark notebook-free implementation](https://github.com/santoshjammi29/data-engineering-handbook/blob/main/pyspark/docs/practice.md#activity-streaks-001) and the [Delta Lake lab](https://github.com/santoshjammi29/data-engineering-handbook/blob/main/databricks/projects/shared/README.md). The same-day event, leap day and short streak exercise identical business rules across all three.
