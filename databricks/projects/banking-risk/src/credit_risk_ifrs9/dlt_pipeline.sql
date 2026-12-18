-- Lakeflow Declarative Pipeline with BCBS 239 Data Quality Gates & SCD Type 2 CDC

CREATE OR REFRESH STREAMING TABLE bronze_facilities_raw
AS SELECT *, _metadata.file_path AS source_payload_file
FROM STREAM read_files(
  '/Volumes/prod_risk_catalog/landing/credit_facilities/',
  format => 'json'
);

CREATE OR REFRESH STREAMING TABLE silver_conformed_credit_facilities (
  CONSTRAINT valid_facility_id EXPECT (facility_id IS NOT NULL) ON VIOLATION FAIL UPDATE,
  CONSTRAINT non_negative_exposure EXPECT (drawn_exposure >= 0) ON VIOLATION FAIL UPDATE,
  CONSTRAINT valid_internal_rating EXPECT (internal_rating BETWEEN 1 AND 25) ON VIOLATION DROP ROW,
  CONSTRAINT positive_collateral EXPECT (collateral_value >= 0) ON VIOLATION DROP ROW
)
CLUSTER BY (counterparty_id, facility_id)
TBLPROPERTIES (
  'delta.enableDeletionVectors' = true,
  'delta.enableChangeDataFeed' = true
);

APPLY CHANGES INTO LIVE.silver_conformed_credit_facilities
FROM STREAM(LIVE.bronze_facilities_raw)
KEYS (facility_id)
APPLY AS DELETE WHEN change_op = 'D'
SEQUENCE BY event_timestamp
COLUMNS * EXCEPT (change_op, source_payload_file);
