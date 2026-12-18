"""ACTIVITY-STREAKS-001 as a local Spark SQL and Delta snapshot lab."""

from pathlib import Path

from pyspark.sql import DataFrame


def activity_streaks(events: DataFrame) -> DataFrame:
    """Compute ordered reward-eligible streaks from typed, daily-addressable events."""
    # Spark resolves the DataFrame reference inside SQL. The first aggregation
    # keeps every event's XP and gives the window one row per player and date.
    return events.sparkSession.sql(
        """
        WITH daily AS (
            SELECT player_id, activity_date, SUM(xp_earned) AS daily_xp
            FROM {events}
            GROUP BY player_id, activity_date
        ), anchored AS (
            SELECT player_id, activity_date, daily_xp,
                   DATE_SUB(activity_date, ROW_NUMBER() OVER (
                       PARTITION BY player_id ORDER BY activity_date
                   )) AS island
            FROM daily
        )
        SELECT player_id, MIN(activity_date) AS streak_start_date,
               MAX(activity_date) AS streak_end_date, COUNT(*) AS streak_duration_days,
               SUM(daily_xp) AS total_streak_xp,
               'TIER_1_STREAK_BONUS_ELIGIBLE' AS reward_status
        FROM anchored
        GROUP BY player_id, island
        HAVING COUNT(*) >= 3
        ORDER BY streak_duration_days DESC, streak_start_date, player_id
        """,
        events=events,
    )


def publish_streaks(events: DataFrame, lab_output_path: Path) -> None:
    """Replace the complete result snapshot at the exercise-owned Delta path."""
    # A full refresh avoids duplicate rows on replay. Delta publishes the
    # new snapshot transactionally. Readers must apply their own ORDER BY.
    activity_streaks(events).write.format("delta").mode("overwrite").save(str(lab_output_path))
