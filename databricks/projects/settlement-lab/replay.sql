-- Databricks SQL. Use a disposable schema with CREATE TABLE permission.
-- The first statement intentionally fails if this lab table already exists.
CREATE TABLE settlement_lab_state (
  payment_id BIGINT NOT NULL, seq BIGINT NOT NULL,
  cents BIGINT NOT NULL, deleted BOOLEAN NOT NULL
) USING DELTA;

CREATE OR REPLACE TEMP VIEW settlement_lab_batch AS
SELECT * FROM VALUES
  (1,1,100,false), (1,2,125,false), (1,2,125,false),
  (2,1,200,false), (2,2,0,true)
AS b(payment_id,seq,cents,deleted);

-- Run this block twice, then again after substituting the stale batch below.
-- Stop on assertion failure. Assume immutable input and a single target writer.
SELECT assert_true(count(*) = 0, 'Conflicting events at one sequence')
FROM (
  SELECT payment_id, seq FROM (
    SELECT * FROM settlement_lab_batch
    UNION ALL SELECT * FROM settlement_lab_state
  ) u GROUP BY payment_id, seq
  HAVING count(DISTINCT named_struct('c', cents, 'd', deleted)) > 1
) conflicts;

MERGE INTO settlement_lab_state AS t
USING (
  SELECT payment_id, seq, cents, deleted FROM settlement_lab_batch
  QUALIFY row_number() OVER (PARTITION BY payment_id ORDER BY seq DESC) = 1
) AS s ON t.payment_id = s.payment_id
WHEN MATCHED AND s.seq > t.seq THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

SELECT assert_true(count(*) = 2 AND
  count_if(payment_id = 1 AND seq = 2 AND cents = 125 AND NOT deleted) = 1 AND
  count_if(payment_id = 2 AND seq = 2 AND cents = 0 AND deleted) = 1,
  'Replay changed the expected state')
FROM settlement_lab_state;
DESCRIBE HISTORY settlement_lab_state;
-- End repeatable block.

-- Stale event. Rerun the block above after this statement.
CREATE OR REPLACE TEMP VIEW settlement_lab_batch AS
SELECT * FROM VALUES (2,1,200,false) AS b(payment_id,seq,cents,deleted);

-- Negative test: substitute (1,2,999,false) and expect the first check to fail.
-- After inspection, clean up only the table created by this lab.
-- DROP TABLE settlement_lab_state;
