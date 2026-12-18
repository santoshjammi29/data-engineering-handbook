# Structure v2: status

Done (phase 0-3 partial): baseline audit tool; 52 duplicate governance/taxonomy/archive/blueprint files consolidated to root `docs/`; links rewritten.

Also done: data-system-design, dataops-cicd, databricks (architectures and runbooks under reference/). Pilot done on `sql` and `pyspark` (numbered modules to `labs/`, architectures and runbooks to `reference/`; 15 tests pass, Spark-runtime tests not run): `exercises` moved to `labs/exercises`, `architectures` and `runbooks` to `reference/`, tests pass (9/9). `python-fullstack-engineering/skills` moved to `agent-skills/python-fullstack`. Tool: `tools/move.py OLD=NEW` (git mv plus link rewrite). dbt stays at `sql/dbt` because CI and many absolute URLs use it. Next: apply the same skeleton to other tracks with `tools/move.py`, add front-matter, generate manifests, trim README.
