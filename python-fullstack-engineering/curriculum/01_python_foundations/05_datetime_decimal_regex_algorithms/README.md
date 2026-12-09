# Module 01.05 — Datetime (UTC), Decimal, Regex & Core Algorithms

> **Navigation:** [← Module 04](../04_files_csv_json_xml_pathlib/README.md) · [Level 01 Home](../README.md) · [Next: Level 02 Intermediate Python →](../../02_intermediate_python/README.md)

## Mental Model

Four pillars underpin reliable financial data pipelines:
1. **Timezone-Aware UTC `datetime`**: Store `processed_at` in UTC (`datetime.now(UTC)`) and keep `business_date: date` strictly separate from wall-clock timestamps.
2. **`Decimal` with `ROUND_HALF_EVEN`**: Quantize FX conversions, interest, and fees explicitly.
3. **Compiled Regular Expressions (`re.compile`)**: Validate synthetic identifiers and mask PII before logging.
4. **Core Algorithms**: `O(N)` duplicate detection via idempotency keys and running-balance statement generation.

```mermaid
flowchart TB
    A["Raw Event Stream"] -->|"UTC + business_date"| B["Temporal Normalization"]
    B -->|"Regex + PII Mask"| C["Validated Payload"]
    C -->|"O(N) Idempotency Set"| D["Deduplicated Ledger"]
    D -->|"Decimal<br/>ROUND_HALF_EVEN"| E["Account Statement"]
```

## Progressive Concepts

1. **UTC Timestamps vs `business_date`**: Converting localized timestamps to UTC while preserving accounting cut-off dates.
2. **FX Conversion with `ROUND_HALF_EVEN`**: Applying multi-currency rates and verifying zero rounding bias.
3. **Regex Validation & PII Masking**: Validating synthetic SWIFT/account formats and redacting email/PAN-like tokens.
4. **`O(N)` Idempotency Duplicate Detection**: Catching replayed payment events with a seen-key set in linear time.
5. **Running-Balance Statement Generation**: Producing ordered account statements with opening, running, and closing balances.
6. **Two-Pointer / Window Anomaly Detection**: Detecting rapid consecutive transfers inside a sliding time window.

## Run Locally

```bash
uv run python curriculum/01_python_foundations/05_datetime_decimal_regex_algorithms/datetime_decimal_regex_algorithms.py
```
