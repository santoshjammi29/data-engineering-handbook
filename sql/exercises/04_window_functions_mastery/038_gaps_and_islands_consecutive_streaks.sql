-- ============================================================================
-- EXERCISE: 038_gaps_and_islands_consecutive_streaks.sql
-- MODULE:   04_window_functions_mastery
-- LEVEL:    🔴<br>Advanced
-- ENGINES:  SQLite; DuckDB (dedicated solution variant)
-- ROLE:     Lead Product Data Architect & Gamification Engineer
-- ----------------------------------------------------------------------------
-- ARCHITECTURAL CONTEXT & SYSTEM TOPOLOGY:
--   SaaS & Gaming Daily Active User (DAU) Engagement Streak Engine.
--   Rewarding players who maintain consecutive daily activity streaks of 3 or more days.
--
-- SHARED SCENARIO: ACTIVITY-STREAKS-001
-- BUSINESS CONTEXT:
--   The classic "Gaps and Islands" problem:
--   When subtracting a monotonic ROW_NUMBER() from a consecutive date sequence,
--   consecutive dates increment at the exact same rate as the row number (1 day per row).
--   Therefore: (date - row_number days) yields an identical, constant anchor date for all
--   consecutive days in an island! Any gap in dates shifts the anchor, creating a new island.
--
-- PROBLEM STATEMENT:
--   Find each player's streaks of at least three consecutive days and total their XP.
--   Event rows -> one row per player/day -> date-minus-position -> qualifying streaks.
--   Multiple legitimate events on the same day add XP and count as one active day.
-- ============================================================================

DROP TABLE IF EXISTS player_activity_log;

CREATE TABLE player_activity_log (
    activity_id INT PRIMARY KEY,
    player_id VARCHAR(32) NOT NULL,
    activity_date TEXT NOT NULL, -- YYYY-MM-DD
    xp_earned INT NOT NULL
);

INSERT INTO player_activity_log VALUES
-- Player 1: Streak of 3 days (May 1-3), Gap on May 4, Streak of 2 days (May 5-6)
(1, 'P-01', '2024-05-01', 150),
(2, 'P-01', '2024-05-02', 200),
(3, 'P-01', '2024-05-03', 250), -- Streak 1 (3 days)
(4, 'P-01', '2024-05-05', 180),
(5, 'P-01', '2024-05-06', 220), -- Streak 2 (2 days)
-- Player 2: Streak of 4 days (May 1-4)
(6, 'P-02', '2024-05-01', 300),
(7, 'P-02', '2024-05-02', 320),
(8, 'P-02', '2024-05-03', 310),
(9, 'P-02', '2024-05-04', 400), -- Streak 3 (4 days)
-- P-01 earned additional XP on an already active date.
(10, 'P-01', '2024-05-03', 50),
-- P-03 crosses February 29 and lands in March. The isolated day is excluded.
(11, 'P-03', '2024-02-28', 20),
(12, 'P-03', '2024-02-29', 30),
(13, 'P-03', '2024-03-01', 40),
(14, 'P-03', '2024-03-03', 100);

-- --- [SOLUTION QUERY] ---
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
        DATE(activity_date, '-' || ROW_NUMBER() OVER (PARTITION BY player_id ORDER BY activity_date ASC) || ' days') AS island_group_anchor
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

-- --- [VERIFICATION / ASSERTION] ---
-- ASSERT: RESULT = {"columns":["player_id","streak_start_date","streak_end_date","streak_duration_days","total_streak_xp","reward_status"],"rows":[["P-02","2024-05-01","2024-05-04",4,1330,"TIER_1_STREAK_BONUS_ELIGIBLE"],["P-03","2024-02-28","2024-03-01",3,90,"TIER_1_STREAK_BONUS_ELIGIBLE"],["P-01","2024-05-01","2024-05-03",3,650,"TIER_1_STREAK_BONUS_ELIGIBLE"]],"ordered":true}
