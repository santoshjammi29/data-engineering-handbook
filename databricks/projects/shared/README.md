# ACTIVITY-STREAKS-001

**Level L3 · 35 minutes · T2 local Spark and Delta**

A gaming team rewards runs of at least three consecutive activity dates. Starting from the [synthetic event fixture](../../fixtures/shared/activity-streaks.json), compute eligibility and publish a Delta snapshot to an exercise-owned path.

Each input row contains a unique event ID, player ID, calendar date and earned XP. Multiple events on the same date add XP without increasing the streak length. Return the player, start date, end date, day count, XP total and reward status. Order by decreasing duration, increasing start date and player ID. The fixture covers the leap day, a broken streak and multiple events on one date.

Prerequisites are a local Spark and OSS Delta runtime, SQL grouping, windows, and Delta snapshot reads. The data flow is `events → daily XP → island grouping → eligibility → Delta snapshot`. Use the local smoke environment from the [development guide](../../docs/development.md).

## Try it

Create `.practice/activity_streaks.py` and implement the starter below. The test loads your submission and compares the complete ordered result to the shared fixture.

```python
from pyspark.sql import DataFrame

def activity_streaks(events: DataFrame) -> DataFrame:
    raise NotImplementedError("Compute qualifying activity streaks")
```

```sh
uv sync --locked --extra dev --extra spark
HANDBOOK_STREAKS_ATTEMPT=.practice/activity_streaks.py SPARK_LOCAL_IP=127.0.0.1 \
  uv run pytest -m spark -k shared_activity
```

1. Aggregate events to one row per player and date.
2. Subtract the within-player row number from each date. The difference is constant over consecutive dates.
3. Group by player and anchor, apply the minimum length and order the resulting rows.

Inspect the [reference](streaks.py) after attempting the exercise. The test also writes the reference snapshot twice into a pytest temporary directory, then reads it back and checks that all rows match the original report. When experimenting with larger data, inspect shuffle stages and the impact of a hot player key. Assert row ordering explicitly when reading Delta.

Compare the [SQLite and DuckDB variants](https://github.com/santoshjammi29/data-engineering-handbook/blob/main/sql/docs/practice.md#shared-scenario) and the [Spark DataFrame variant](https://github.com/santoshjammi29/data-engineering-handbook/blob/main/pyspark/docs/practice.md#activity-streaks-001). Workspace-managed features require their own verification.
