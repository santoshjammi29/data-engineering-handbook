# Beginner Tier Exercises (45 Hands-On Problems)

> **Navigation:** [Exercises Home](../README.md) · [Corresponding Solutions](../../solutions/beginner/README.md) · [Track Home](../../README.md)

Stub module: [`exercises_beginner.py`](exercises_beginner.py) · Solution module: [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py)

| # | Exercise | Summary | Solution |
| ---: | :--- | :--- | :--- |
| 1 | `ex_beg_001` | Parse a string amount into a 2-decimal-place Decimal using ROUND_HALF_EVEN. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 2 | `ex_beg_002` | Sum a list of string monetary amounts exactly using Decimal. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 3 | `ex_beg_003` | Convert integer minor units (cents/pence) to major unit Decimal. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 4 | `ex_beg_004` | Convert a Decimal amount to exact integer minor units (cents). | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 5 | `ex_beg_005` | Normalize an ISO-4217 currency code to uppercase 3-letter format. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 6 | `ex_beg_006` | Strip spaces and uppercase an IBAN string. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 7 | `ex_beg_007` | Mask the local part of an email address for safe logging. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 8 | `ex_beg_008` | Mask a synthetic card PAN leaving only the last 4 digits visible. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 9 | `ex_beg_009` | Verify whether total debits equal total credits (double-entry check). | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 10 | `ex_beg_010` | Compute available balance = ledger balance - holds + overdraft limit. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 11 | `ex_beg_011` | Convert monetary amount using an FX rate with ROUND_HALF_EVEN. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 12 | `ex_beg_012` | Calculate a basis-points fee (1 bps = 0.01% = 0.0001). | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 13 | `ex_beg_013` | Filter transactions keeping only positive Decimal amounts. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 14 | `ex_beg_014` | Aggregate total amount per currency across transactions. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 15 | `ex_beg_015` | Deduplicate transaction IDs while preserving first-seen order. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 16 | `ex_beg_016` | Return sorted list of duplicate IDs appearing more than once. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 17 | `ex_beg_017` | Compute non-null completeness ratio (0.0 to 1.0) for a given column. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 18 | `ex_beg_018` | Parse a CSV string into a list of row dicts using csv.DictReader. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 19 | `ex_beg_019` | Serialize a dict into deterministic canonical JSON and return its SHA-256 hex digest. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 20 | `ex_beg_020` | Parse an ISO-8601 timestamp string and normalize it to UTC timezone-aware datetime. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 21 | `ex_beg_021` | Add calendar days to a trade date. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 22 | `ex_beg_022` | Return True if date falls on a weekday (Monday-Friday). | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 23 | `ex_beg_023` | Advance a date by N business days (skipping Saturdays and Sundays). | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 24 | `ex_beg_024` | Split a list into fixed-size batches. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 25 | `ex_beg_025` | Return sorted list of missing required keys from a record. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 26 | `ex_beg_026` | Validate synthetic account ID format matching '^ACC-\d{4,8}$'. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 27 | `ex_beg_027` | Count transactions grouped by 'status'. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 28 | `ex_beg_028` | Compute simple ACT/365 interest rounded half-even to 2 decimal places. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 29 | `ex_beg_029` | Split a Decimal amount into N parts so the sum equals amount to the exact penny. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 30 | `ex_beg_030` | Convert sentinel null strings ('', 'NULL', 'N/A') into Python None. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 31 | `ex_beg_031` | Partition rows into (valid, quarantined) based on currency allowlist. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 32 | `ex_beg_032` | Return reconciliation variance (source_sum - target_sum) quantized to 0.01. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 33 | `ex_beg_033` | Enforce four-eyes check: maker and checker must be non-empty and distinct. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 34 | `ex_beg_034` | Map KYC risk score (0-100) to LOW (`<40`), MEDIUM (`40-74`), or HIGH (`>=75`). | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 35 | `ex_beg_035` | Build Hive-style partition path `` `<table>/year=YYYY/month=MM/day=DD` ``. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 36 | `ex_beg_036` | Return events strictly newer than the watermark timestamp. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 37 | `ex_beg_037` | Sort transactions by Decimal amount descending, then txn_id ascending. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 38 | `ex_beg_038` | Parse newline-delimited JSON (NDJSON) skipping blank lines. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 39 | `ex_beg_039` | Compute arithmetic mean of non-empty Decimal list quantized to 0.01. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 40 | `ex_beg_040` | Sanitize a report filename replacing unsafe characters with underscores. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 41 | `ex_beg_041` | Perform case-insensitive HTTP header lookup. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 42 | `ex_beg_042` | Check whether a role has the required permission in an RBAC matrix. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 43 | `ex_beg_043` | Redact sensitive keys from a structured log dictionary without mutating input. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 44 | `ex_beg_044` | Compute Liquidity Coverage Ratio (LCR %) = (hqla / net_outflows) * 100. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
| 45 | `ex_beg_045` | Compute net account balance from ('CREDIT'/'DEBIT', Decimal) tuples. | [`solutions_beginner.py`](../../solutions/beginner/solutions_beginner.py) |
