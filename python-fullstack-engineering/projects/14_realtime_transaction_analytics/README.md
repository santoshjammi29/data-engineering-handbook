# Project 14: Real-Time Transaction Analytics

## Business Requirements
Detect account velocity spikes over sliding time windows and flag high-value transactions in real time.

## Architecture

```mermaid
flowchart TB
    STR["Transaction Event Stream"] --> WIN["Sliding Time Window<br/>(60s)"] --> RULES["Velocity + High-Value<br/>Rules"] --> ALERTS["Fraud / Ops Alerts"]
```

## Prerequisites
- Python `>=3.11` managed via `uv`
- Dependencies installed from `python-fullstack-engineering/pyproject.toml` (`uv sync --extra dev`)
- Synthetic datasets available under `datasets/synthetic/`

## Installation & Run Command

```bash
cd python-fullstack-engineering
uv run python projects/14_realtime_transaction_analytics/realtime_transaction_analytics.py
```

## Security Controls
- Deterministic event-time ordering and exact `Decimal` high-value threshold comparisons.
- Uses deterministic synthetic data only (zero real PII, PANs, IBANs, or production credentials).

## Limitations
- Processes a bounded list of synthetic stream events rather than a live Kafka broker.

## Troubleshooting
- Ensure events carry monotonic or event-time `epoch_second` values.

## Extension Exercises
- Connect to Kafka (`confluent-kafka`) with watermarked late-arrival handling.

## Interview Defense Questions
1. What is the difference between event time and processing time in streaming fraud detection?
2. How do watermarks prevent unbounded state growth in sliding window aggregations?
