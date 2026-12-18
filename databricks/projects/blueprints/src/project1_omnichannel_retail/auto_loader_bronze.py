"""
Project 1: Omnichannel Retail Lakehouse — Production Ingestion & Atomic SCD2
=============================================================================
Covers:
  1. Auto Loader (`cloudFiles`) incremental JSON/CSV ingestion with explicit
     `schemaHints`, `maxFilesPerTrigger`, `_metadata` audit columns,
     `_rescued_data` quarantine routing, and mandatory `.awaitTermination()`
     for `availableNow=True` batch triggers (preventing downstream Silver races).
  2. Native Spark Excel ingestion (`spark.read.excel`) with dynamic sheet
     discovery (`operation="listSheets"`), `dataAddress`, and `_metadata.file_name`.
  3. Atomic single-statement SCD Type 2 `MERGE` using null-safe `<=>` comparisons
     and explicit column updates (preserving `insert_timestamp` and eliminating
     the two-statement non-atomic gap that can leave zero current rows).
"""

from __future__ import annotations

from collections.abc import Iterable

from pyspark.sql import DataFrame, SparkSession, Window
from pyspark.sql import functions as F


def run_auto_loader_bronze(
    spark: SparkSession,
    landing_path: str,
    schema_location: str,
    checkpoint_location: str,
    target_table: str,
    *,
    file_format: str = "json",
    schema_hints: str | None = "unit_price DECIMAL(18,2), gross_amount DECIMAL(18,2), discount_amount DECIMAL(18,2)",
    max_files_per_trigger: int = 1000,
    await_termination: bool = True,
):
    """Run idempotent Auto Loader ingestion into a Bronze Delta table.

    Production guardrails:
      - Enforces `DECIMAL(18,2)` via `cloudFiles.schemaHints` so monetary fields
        never silently infer as `INT` or `DOUBLE`.
      - Captures `_rescued_data` and file-level lineage (`_metadata.file_path`,
        `_metadata.file_name`, `_metadata.file_modification_time`).
      - Calls `query.awaitTermination()` by default for `availableNow=True`
        so downstream Silver tasks never race against an unfinished Bronze write.
    """
    reader = (
        spark.readStream.format("cloudFiles")
        .option("cloudFiles.format", file_format)
        .option("cloudFiles.schemaLocation", schema_location)
        .option("cloudFiles.inferColumnTypes", "true")
        .option("cloudFiles.schemaEvolutionMode", "addNewColumns")
        .option("cloudFiles.useNotifications", "true")
        .option("cloudFiles.maxFilesPerTrigger", str(max_files_per_trigger))
        .option("rescuedDataColumn", "_rescued_data")
    )
    if schema_hints:
        reader = reader.option("cloudFiles.schemaHints", schema_hints)

    bronze_stream = reader.load(landing_path).select(
        "*",
        F.col("_metadata.file_name").alias("_source_file_name"),
        F.col("_metadata.file_path").alias("_source_file"),
        F.col("_metadata.file_modification_time").alias("_file_mod_ts"),
        F.current_timestamp().alias("_ingested_at"),
    )

    query = (
        bronze_stream.writeStream.format("delta")
        .option("checkpointLocation", checkpoint_location)
        .option("mergeSchema", "true")
        .trigger(availableNow=True)
        .toTable(target_table)
    )
    if await_termination:
        query.awaitTermination()
    return query


def read_supplier_excel_with_discovery(
    spark: SparkSession,
    volume_path: str,
    data_address: str = "transactions!A1",
    header_rows: int = 1,
) -> tuple[DataFrame, DataFrame]:
    """Ingest structured Excel workbooks natively via `spark.read.excel`.

    Returns `(sheets_df, data_df)` where `sheets_df` lists discovered sheet names
    (`operation="listSheets"`) and `data_df` attaches `_metadata.file_name` for
    end-to-end file provenance.
    """
    sheets_df = spark.read.excel(volume_path).option("operation", "listSheets").load()
    data_df = (
        spark.read.excel(volume_path)
        .option("headerRows", header_rows)
        .option("dataAddress", data_address)
        .load()
        .withColumn("_source_file_name", F.col("_metadata.file_name"))
        .withColumn("_ingested_at", F.current_timestamp())
    )
    return sheets_df, data_df


def route_rescued_records(
    bronze_df: DataFrame,
) -> tuple[DataFrame, DataFrame]:
    """Split Bronze records into `(valid_df, quarantine_df)` using `_rescued_data`."""
    has_rescued = F.col("_rescued_data").isNotNull() & (F.length(F.trim(F.col("_rescued_data"))) > 0)
    quarantine_df = bronze_df.filter(has_rescued).withColumn("_quarantined_at", F.current_timestamp())
    valid_df = bronze_df.filter(~has_rescued)
    return valid_df, quarantine_df


def deduplicate_cdc_batch(
    raw_df: DataFrame,
    business_keys: list[str],
    order_column: str = "updated_at",
) -> DataFrame:
    """Deduplicate an incoming CDC batch before MERGE to prevent
    `DELTA_MULTIPLE_SOURCE_ROW_MATCHING_TARGET_ROW_IN_MERGE`.
    """
    window_spec = Window.partitionBy(*business_keys).orderBy(F.col(order_column).desc_nulls_last())
    return (
        raw_df.withColumn("_rn", F.row_number().over(window_spec))
        .filter(F.col("_rn") == 1)
        .drop("_rn")
    )


def build_atomic_scd2_merge_sql(
    target_table: str,
    staging_view: str,
    business_key: str,
    tracked_columns: Iterable[str],
) -> str:
    """Generate a single-statement atomic SCD Type 2 `MERGE INTO` SQL script.

    Production guardrails:
      - Uses null-safe equality (`NOT (t.col <=> s.col)`) so `NULL -> value` and
        `value -> NULL` transitions are accurately detected (standard `!=` misses NULLs).
      - Uses the staged `UNION ALL` pattern (`merge_key` = business_key for closing
        existing active rows; `NULL` for inserting the replacement active version)
        so expire + insert execute in **one atomic Delta ACID commit**.
      - Preserves original `insert_timestamp` on closed records instead of using
        `whenMatchedUpdateAll()`.
    """
    tracked = list(tracked_columns)
    change_predicates = " OR ".join(f"NOT (t.{col} <=> s.{col})" for col in tracked)
    col_list = ", ".join([business_key, *tracked])
    src_cols = ", ".join([f"s.{business_key}", *(f"s.{col}" for col in tracked)])

    return f"""
WITH staged_updates AS (
    -- Row 1: Match existing active row to expire it when any tracked attribute changed
    SELECT
        s.{business_key} AS _merge_key,
        {src_cols},
        s.effective_ts
    FROM {staging_view} s
    UNION ALL
    -- Row 2: Unmatched NULL _merge_key inserts the new active version for changed rows
    SELECT
        CAST(NULL AS STRING) AS _merge_key,
        {src_cols},
        s.effective_ts
    FROM {staging_view} s
    JOIN {target_table} t
      ON t.{business_key} = s.{business_key}
     AND t.is_current = true
    WHERE ({change_predicates})
)
MERGE INTO {target_table} AS t
USING staged_updates AS s
ON t.{business_key} = s._merge_key AND t.is_current = true
WHEN MATCHED AND ({change_predicates}) THEN
    UPDATE SET
        t.is_current = false,
        t.effective_end_ts = s.effective_ts,
        t.updated_timestamp = current_timestamp()
WHEN NOT MATCHED THEN
    INSERT ({col_list}, is_current, effective_start_ts, effective_end_ts, insert_timestamp, updated_timestamp)
    VALUES ({src_cols}, true, s.effective_ts, NULL, current_timestamp(), current_timestamp());
""".strip()
