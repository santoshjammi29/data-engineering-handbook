-- Run through scripts/run_all_exercises.py to load the shared fixture.
-- DuckDB supports DATE minus INTEGER in days.
-- Gaps & Islands: Date - RowNumber clustering
WITH daily_activity AS (
    -- Aggregate events to the grain required by ROW_NUMBER before detecting gaps.
    SELECT player_id, activity_date, SUM(xp_earned) AS xp_earned
    FROM player_activity_log
    GROUP BY player_id, activity_date
),
ranked_activity AS (
    SELECT
        player_id,
        activity_date,
        xp_earned,
        -- Subtracting row_number days produces a stable invariant date anchor
        CAST(activity_date AS DATE)
        - CAST(ROW_NUMBER() OVER (PARTITION BY player_id ORDER BY activity_date) AS INTEGER) AS island_group_anchor
    FROM daily_activity
),
streak_aggregates AS (
    SELECT
        player_id,
        island_group_anchor,
        MIN(activity_date) AS streak_start_date,
        MAX(activity_date) AS streak_end_date,
        COUNT(*) AS streak_duration_days,
        SUM(xp_earned) AS total_streak_xp
    FROM ranked_activity
    GROUP BY player_id, island_group_anchor
)
SELECT
    player_id,
    streak_start_date,
    streak_end_date,
    streak_duration_days,
    total_streak_xp,
    CASE
        WHEN streak_duration_days >= 3 THEN 'TIER_1_STREAK_BONUS_ELIGIBLE'
        ELSE 'STANDARD_ACTIVITY'
    END AS reward_status
FROM streak_aggregates
WHERE streak_duration_days >= 3
ORDER BY streak_duration_days DESC, streak_start_date ASC, player_id;
