# PySpark practice

## PYSPARK-033 · Reporting parity · L3 · 35 minutes

Prerequisites are explicit schemas, window ordering, DataFrame joins and grouped aggregation. A reporting team keeps the latest valid non-cancelled order per customer and reports revenue by order tier for VIP customers. Given `orders` with `order_id STRING, customer_id STRING, raw_amount STRING, order_ts STRING, status STRING` and `vip` with `customer_id STRING`, implement this report.

1. Exclude cancelled orders and amounts that cannot be parsed as doubles. Parse timestamps in UTC. Use timestamp descending and order ID descending within each customer.
2. Retain ranked winners for customers present in VIP. Duplicate VIP keys represent the same membership.
3. Amounts of 500 or more are `HIGH`. Other valid amounts are `STANDARD`. Group by tier and apply the revenue threshold of 200 to the **unrounded** sum. Report revenue rounded to two decimal places.
4. Return `order_tier STRING, order_count BIGINT, total_revenue DOUBLE`. The grader compares all rows against an independent expectation and a Spark SQL implementation.

Use Python 3.11, JDK 17 and the pinned profile.

```sh
python -m pip install -r requirements.txt -r requirements-spark.txt
mkdir -p .practice
set -o noclobber
cat > .practice/033.py <<'PY'
from pyspark.sql import DataFrame

def summarize_latest_vip_orders(orders: DataFrame, vip: DataFrame) -> DataFrame:
    raise NotImplementedError("Implement the reporting pipeline")
PY
set +o noclobber
HANDBOOK_SPARK_ATTEMPT=.practice/033.py SPARK_LOCAL_IP=127.0.0.1 PYARROW_IGNORE_TIMEZONE=1 \
  python -m pytest -m spark tests/test_local_spark.py -k rosetta
```

The bounded test dataset includes a timestamp tie, a malformed amount, a cancelled order, a customer missing from VIP and a duplicate VIP key. The expected rows are `("HIGH", 1, 600.0)` and `("STANDARD", 1, 300.0)`. A stable order between these two output rows is optional.

<details>
<summary>Hint 1</summary>

Perform cleansing before ranking, so an invalid newer order cannot displace an older valid order.

</details>

<details>
<summary>Hint 2</summary>

Use a semi join for VIP membership. A regular inner join requires a unique dimension to protect fact row counts.

</details>

<details>
<summary>Hint 3</summary>

Apply the revenue threshold to the sum before rounding it for presentation. A window can shuffle and sort by customer, while the tier aggregation can introduce a separate shuffle.

</details>

Open the [reference implementation](../labs/01_foundations/033_sql_to_pyspark_rosetta_stone.py) after submitting. Inspect the formatted plans for the DataFrame and SQL expressions. The test suite also checks two valid orders with a combined revenue of 199.999. Try a follow-up with a null customer key and explain its join behavior.

See the [coverage matrix](audit/COVERAGE_MATRIX.json) and [compatibility matrix](audit/COMPATIBILITY_MATRIX.md) for other modules and their verification scope.

## ACTIVITY-STREAKS-001

Try a 30-minute drill after PYSPARK-033. Use `activity_streaks` in the [window module](../labs/01_foundations/029_sessionization_and_the_gaps_and_islands_problem_in_pyspark.py) after attempting the problem from the [shared fixture](../fixtures/shared/activity-streaks.json). Return each player's runs of three or more consecutive active dates with the total XP earned in each run. Multiple same-day events contribute XP and count as one date.

Run `python -m pytest -m spark tests/test_local_spark.py -k shared_activity`. Compare the keyed aggregation and window shuffle with the [single-process SQL solutions](https://github.com/santoshjammi29/data-engineering-handbook/blob/main/sql/docs/practice.md#shared-scenario) and the [Spark SQL over local Delta lab](https://github.com/santoshjammi29/data-engineering-handbook/blob/main/databricks/projects/shared/README.md).
