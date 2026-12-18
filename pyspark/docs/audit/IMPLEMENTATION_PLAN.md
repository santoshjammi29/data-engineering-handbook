# Implementation plan

## Stabilization batch

Replace unsupported cast and formatted-date APIs, add full-result and schema checks, and run a pinned local Spark gate alongside the original static CI. Add a submission grader for PYSPARK-033 and a DataFrame implementation of ACTIVITY-STREAKS-001.

## Next batches

Expand tests around actual source, Delta, and streaming operations next. Extend versioned API coverage and starter-based grading, and add measured Spark plans and project integration only as the supporting runtime fixtures land.

1. Establish L0–L5 prerequisites, example authoring format and tractable native test profiles.
2. Expand practice coverage and the coursework. Require deterministic input and expected rows for new exercises.
3. Add shared scenario IDs, deterministic small/medium/large fixture generation and implementation parity.
4. Add the 30-, 60- and 90-day schedules as verified practice inventory grows. Integrate end-to-end projects and extended CI in separate batches.
5. Verify generated catalogs, runtime outcomes, benchmark evidence and repository settings before merging.

The 350 SQL, 400 PySpark, 250 Databricks, 50 shared scenarios and six projects per repository targets remain open.
