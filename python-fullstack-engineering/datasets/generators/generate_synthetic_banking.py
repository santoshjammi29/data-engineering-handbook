"""Deterministic synthetic banking dataset generator.

Generates 17 interconnected banking entities with stable primary/foreign keys,
Decimal currency precision, separate business_date and UTC event_timestamp fields,
and configurable edge-case injection (duplicates, invalid rows, schema evolution,
late-arriving events, reversals, and deliberate reconciliation mismatches).

Zero real PII, real IBANs, or valid Luhn payment card numbers are ever generated.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
from datetime import UTC, date, datetime, timedelta
from decimal import ROUND_HALF_EVEN, Decimal
from pathlib import Path
from typing import Any

SCALE_PRESETS: dict[str, dict[str, int]] = {
    "small": {
        "customers": 40,
        "accounts": 60,
        "transactions": 250,
        "payments": 80,
        "cards": 45,
        "loans": 20,
        "repayments": 40,
        "branches": 8,
        "merchants": 25,
        "gl_entries": 120,
        "pipeline_events": 40,
        "audit_events": 60,
        "incidents": 12,
    },
    "medium": {
        "customers": 250,
        "accounts": 400,
        "transactions": 2500,
        "payments": 600,
        "cards": 300,
        "loans": 120,
        "repayments": 300,
        "branches": 20,
        "merchants": 100,
        "gl_entries": 1200,
        "pipeline_events": 150,
        "audit_events": 300,
        "incidents": 40,
    },
    "large": {
        "customers": 1500,
        "accounts": 2500,
        "transactions": 25000,
        "payments": 5000,
        "cards": 1800,
        "loans": 700,
        "repayments": 2000,
        "branches": 50,
        "merchants": 400,
        "gl_entries": 10000,
        "pipeline_events": 500,
        "audit_events": 1200,
        "incidents": 100,
    },
}

CURRENCIES = ("GBP", "EUR", "USD", "INR")
SEGMENTS = ("RETAIL", "PREMIER", "COMMERCIAL", "CORPORATE")
RISK_RATINGS = ("LOW", "MEDIUM", "HIGH", "ENHANCED_DUE_DILIGENCE")
ACCOUNT_TYPES = ("CURRENT", "SAVINGS", "ESCROW", "TREASURY")
TX_TYPES = ("DEBIT", "CREDIT", "FEE", "INTEREST", "REVERSAL")
MERCHANT_CATEGORIES = ("GROCERY", "UTILITIES", "TRAVEL", "SOFTWARE", "CLOUD", "PAYROLL")
BASE_DATE = date(2026, 1, 15)


def quantize_money(value: Decimal) -> Decimal:
    """Round monetary amount using banker's rounding (ROUND_HALF_EVEN) to 2dp."""
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)


def _money_str(rng: random.Random, low: int, high: int) -> str:
    cents = rng.randint(low * 100, high * 100)
    return str(quantize_money(Decimal(cents) / Decimal(100)))


def generate_all(seed: int = 42, scale: str = "small") -> dict[str, list[dict[str, Any]]]:
    """Generate all 17 synthetic banking entities deterministically in memory."""
    if scale not in SCALE_PRESETS:
        raise ValueError(f"Unsupported scale '{scale}'. Choose from {sorted(SCALE_PRESETS)}.")

    rng = random.Random(seed)
    counts = SCALE_PRESETS[scale]
    base_ts = datetime(2026, 1, 15, 8, 0, 0, tzinfo=UTC)

    branches: list[dict[str, Any]] = [
        {
            "branch_id": f"BR-{i:04d}",
            "branch_name": f"Synthetic Branch {i:02d}",
            "country_code": ("GB", "DE", "US", "IN")[i % 4],
            "region": ("EMEA", "EMEA", "AMER", "APAC")[i % 4],
            "is_active": True,
        }
        for i in range(1, counts["branches"] + 1)
    ]

    merchants: list[dict[str, Any]] = [
        {
            "merchant_id": f"MER-{i:05d}",
            "merchant_name": f"Example Merchant {i:03d} Ltd",
            "category": MERCHANT_CATEGORIES[i % len(MERCHANT_CATEGORIES)],
            "country_code": ("GB", "DE", "US", "IN")[i % 4],
            "risk_tier": ("LOW", "LOW", "MEDIUM", "HIGH")[i % 4],
        }
        for i in range(1, counts["merchants"] + 1)
    ]

    exchange_rates: list[dict[str, Any]] = [
        {
            "rate_id": f"FX-{idx:03d}",
            "base_currency": base,
            "quote_currency": quote,
            "rate": rate,
            "business_date": BASE_DATE.isoformat(),
            "effective_date": BASE_DATE.isoformat(),
        }
        for idx, (base, quote, rate) in enumerate(
            [
                ("GBP", "USD", "1.2750"),
                ("GBP", "EUR", "1.1820"),
                ("GBP", "INR", "106.4500"),
                ("EUR", "USD", "1.0785"),
                ("USD", "INR", "83.4900"),
                ("GBP", "GBP", "1.0000"),
                ("EUR", "EUR", "1.0000"),
                ("USD", "USD", "1.0000"),
                ("INR", "INR", "1.0000"),
            ],
            start=1,
        )
    ]

    customers: list[dict[str, Any]] = []
    risk_classifications: list[dict[str, Any]] = []
    for i in range(1, counts["customers"] + 1):
        cid = f"CUST-{i:06d}"
        branch = branches[(i - 1) % len(branches)]
        risk_tier = RISK_RATINGS[i % len(RISK_RATINGS)]
        customers.append(
            {
                "customer_id": cid,
                "full_name": f"Synthetic Customer {i:04d}",
                "email": f"customer{i:04d}@example.com",
                "segment": SEGMENTS[i % len(SEGMENTS)],
                "branch_id": branch["branch_id"],
                "kyc_status": "VERIFIED" if i % 11 != 0 else "PENDING_REVIEW",
                "data_classification": "CONFIDENTIAL",
                "effective_date": (BASE_DATE - timedelta(days=rng.randint(30, 900))).isoformat(),
                "created_at": (base_ts - timedelta(days=rng.randint(30, 900))).isoformat(),
            }
        )
        risk_classifications.append(
            {
                "risk_id": f"RISK-{i:06d}",
                "customer_id": cid,
                "risk_rating": risk_tier,
                "aml_score": rng.randint(5, 95),
                "pep_flag": i % 25 == 0,
                "effective_date": BASE_DATE.isoformat(),
                "review_due_date": (BASE_DATE + timedelta(days=180)).isoformat(),
            }
        )

    accounts: list[dict[str, Any]] = []
    account_balances: list[dict[str, Any]] = []
    for i in range(1, counts["accounts"] + 1):
        aid = f"ACC-{i:07d}"
        cust = customers[(i - 1) % len(customers)]
        currency = CURRENCIES[i % len(CURRENCIES)]
        opening = Decimal(_money_str(rng, 500, 50000))
        accounts.append(
            {
                "account_id": aid,
                "customer_id": cust["customer_id"],
                "branch_id": cust["branch_id"],
                "account_type": ACCOUNT_TYPES[i % len(ACCOUNT_TYPES)],
                "currency": currency,
                "status": "ACTIVE" if i % 19 != 0 else "FROZEN",
                "opened_date": (BASE_DATE - timedelta(days=rng.randint(15, 700))).isoformat(),
            }
        )
        account_balances.append(
            {
                "balance_id": f"BAL-{i:07d}",
                "account_id": aid,
                "currency": currency,
                "ledger_balance": str(opening),
                "available_balance": str(quantize_money(opening * Decimal("0.98"))),
                "business_date": BASE_DATE.isoformat(),
                "as_of_timestamp": base_ts.isoformat(),
            }
        )

    transactions: list[dict[str, Any]] = []
    for i in range(1, counts["transactions"] + 1):
        acc = accounts[rng.randrange(len(accounts))]
        merch = merchants[rng.randrange(len(merchants))]
        tx_type = TX_TYPES[i % len(TX_TYPES)]
        amount = _money_str(rng, 5, 2500)
        if tx_type == "REVERSAL":
            amount = f"-{amount}"
        event_offset = timedelta(minutes=rng.randint(0, 720))
        # Inject late-arriving and out-of-order timestamps deterministically
        if i % 23 == 0:
            event_ts = base_ts - timedelta(hours=36)
        else:
            event_ts = base_ts + event_offset
        processed_ts = base_ts + event_offset + timedelta(seconds=rng.randint(1, 120))
        tx: dict[str, Any] = {
            "transaction_id": f"TX-{i:08d}",
            "idempotency_key": f"IDEM-{seed}-{i:08d}",
            "account_id": acc["account_id"],
            "merchant_id": merch["merchant_id"],
            "tx_type": tx_type,
            "amount": amount,
            "currency": acc["currency"],
            "business_date": BASE_DATE.isoformat(),
            "event_timestamp": event_ts.isoformat(),
            "processed_at": processed_ts.isoformat(),
            "status": "POSTED",
            "schema_version": "1.1" if i % 17 == 0 else "1.0",
        }
        if i % 17 == 0:
            tx["channel"] = "OPEN_BANKING_API"  # Schema evolution field
        if i % 31 == 0:
            tx["amount"] = None  # Deliberate missing value for DQ testing
            tx["status"] = "QUARANTINE_CANDIDATE"
        if i % 43 == 0:
            tx["currency"] = "INVALID_CCY"  # Deliberate invalid record for DQ testing
            tx["status"] = "QUARANTINE_CANDIDATE"
        transactions.append(tx)

    # Inject deterministic duplicate records for deduplication / idempotency labs
    if len(transactions) >= 10:
        transactions.append(dict(transactions[2]))
        transactions.append(dict(transactions[7]))

    payments: list[dict[str, Any]] = []
    for i in range(1, counts["payments"] + 1):
        src = accounts[(i - 1) % len(accounts)]
        dst = accounts[i % len(accounts)]
        payments.append(
            {
                "payment_id": f"PAY-{i:08d}",
                "idempotency_key": f"PAY-IDEM-{seed}-{i:08d}",
                "source_account_id": src["account_id"],
                "target_account_id": dst["account_id"],
                "amount": _money_str(rng, 25, 10000),
                "currency": src["currency"],
                "rail": ("FPS", "SEPA", "ACH", "SWIFT_SIM")[i % 4],
                "business_date": BASE_DATE.isoformat(),
                "event_timestamp": (base_ts + timedelta(minutes=i * 3)).isoformat(),
                "status": "SETTLED" if i % 13 != 0 else "PENDING_APPROVAL",
            }
        )

    cards: list[dict[str, Any]] = [
        {
            "card_token": f"SYNTH-CARD-TOKEN-{i:06d}",
            "masked_pan": f"XXXX-XXXX-XXXX-{1000 + (i % 8999):04d}",
            "account_id": accounts[(i - 1) % len(accounts)]["account_id"],
            "card_type": ("DEBIT", "COMMERCIAL_DEBIT", "VIRTUAL")[i % 3],
            "status": "ACTIVE" if i % 10 != 0 else "BLOCKED",
            "effective_date": BASE_DATE.isoformat(),
        }
        for i in range(1, counts["cards"] + 1)
    ]

    loans: list[dict[str, Any]] = []
    for i in range(1, counts["loans"] + 1):
        cust = customers[(i - 1) % len(customers)]
        loans.append(
            {
                "loan_id": f"LOAN-{i:06d}",
                "customer_id": cust["customer_id"],
                "principal_amount": _money_str(rng, 5000, 250000),
                "interest_rate_apr": str(
                    quantize_money(Decimal(rng.randint(350, 950)) / Decimal(100))
                ),
                "currency": CURRENCIES[i % len(CURRENCIES)],
                "dpd": 0 if i % 5 != 0 else (35 if i % 10 != 0 else 95),
                "origination_date": (BASE_DATE - timedelta(days=rng.randint(60, 1000))).isoformat(),
                "status": "PERFORMING" if i % 5 != 0 else "WATCHLIST",
            }
        )

    repayments: list[dict[str, Any]] = [
        {
            "repayment_id": f"REP-{i:07d}",
            "loan_id": loans[(i - 1) % len(loans)]["loan_id"],
            "scheduled_amount": _money_str(rng, 250, 3500),
            "paid_amount": _money_str(rng, 250, 3500),
            "business_date": BASE_DATE.isoformat(),
            "event_timestamp": (base_ts + timedelta(hours=i % 24)).isoformat(),
        }
        for i in range(1, counts["repayments"] + 1)
    ]

    gl_entries: list[dict[str, Any]] = []
    for i in range(1, counts["gl_entries"] + 1):
        amt = _money_str(rng, 100, 15000)
        gl_entries.append(
            {
                "gl_entry_id": f"GL-{i:08d}",
                "journal_id": f"JRN-{(i + 1) // 2:06d}",
                "gl_account_code": "1010-CASH" if i % 2 == 1 else "2010-DEPOSITS",
                "direction": "DEBIT" if i % 2 == 1 else "CREDIT",
                "amount": amt,
                "currency": "GBP",
                "business_date": BASE_DATE.isoformat(),
                "posted_at": (base_ts + timedelta(minutes=i)).isoformat(),
            }
        )

    # Deliberate reconciliation mismatches for control testing
    valid_posted_sum = sum(
        (
            Decimal(t["amount"])
            for t in transactions
            if t["status"] == "POSTED" and t["amount"] is not None
        ),
        Decimal("0.00"),
    )
    reconciliation_records: list[dict[str, Any]] = [
        {
            "reconciliation_id": "REC-0001",
            "domain": "CORE_TRANSACTIONS_VS_LEDGER",
            "business_date": BASE_DATE.isoformat(),
            "source_total": str(quantize_money(valid_posted_sum)),
            "target_total": str(quantize_money(valid_posted_sum)),
            "variance": "0.00",
            "status": "MATCHED",
        },
        {
            "reconciliation_id": "REC-0002",
            "domain": "PAYMENTS_SETTLEMENT_VS_NOSTRO",
            "business_date": BASE_DATE.isoformat(),
            "source_total": "142500.50",
            "target_total": "142488.00",
            "variance": "12.50",
            "status": "BREAK_OPEN",
        },
        {
            "reconciliation_id": "REC-0003",
            "domain": "CARDS_CLEARING_VS_GL",
            "business_date": BASE_DATE.isoformat(),
            "source_total": "58910.00",
            "target_total": "58910.00",
            "variance": "0.00",
            "status": "MATCHED",
        },
    ]

    pipeline_execution_events: list[dict[str, Any]] = [
        {
            "run_id": f"RUN-{i:06d}",
            "pipeline_name": (
                "bronze_transactions_ingest",
                "silver_accounts_scd2",
                "gold_daily_reconciliation",
                "gold_regulatory_bcbs239",
            )[i % 4],
            "status": "SUCCEEDED" if i % 9 != 0 else "FAILED",
            "rows_read": rng.randint(500, 50000),
            "rows_quarantined": rng.randint(0, 25),
            "duration_seconds": rng.randint(8, 240),
            "business_date": BASE_DATE.isoformat(),
            "event_timestamp": (base_ts + timedelta(minutes=i * 10)).isoformat(),
        }
        for i in range(1, counts["pipeline_events"] + 1)
    ]

    audit_events: list[dict[str, Any]] = [
        {
            "audit_id": f"AUD-{i:07d}",
            "correlation_id": f"CORR-{seed}-{i:06d}",
            "actor_id": f"engineer_{(i % 5) + 1}@example.com",
            "actor_role": ("ANALYST", "DATA_ENGINEER", "APPROVER", "AUDITOR")[i % 4],
            "action": ("QUERY_EXECUTED", "APPROVAL_SUBMITTED", "PIPELINE_TRIGGERED", "ROLE_CHECK")[
                i % 4
            ],
            "resource": f"dataset://banking/gold/table_{(i % 6) + 1}",
            "outcome": "ALLOWED" if i % 12 != 0 else "DENIED",
            "event_timestamp": (base_ts + timedelta(minutes=i * 2)).isoformat(),
        }
        for i in range(1, counts["audit_events"] + 1)
    ]

    operational_incidents: list[dict[str, Any]] = [
        {
            "incident_id": f"INC-{i:05d}",
            "severity": ("SEV-1", "SEV-2", "SEV-3")[i % 3],
            "category": (
                "RECONCILIATION_BREAK",
                "SCHEMA_DRIFT",
                "CONSUMER_LAG",
                "DB_POOL_EXHAUSTION",
                "STALE_DATA",
            )[i % 5],
            "summary": f"Synthetic operational incident #{i:03d} for runbook drills",
            "status": "RESOLVED" if i % 3 != 0 else "INVESTIGATING",
            "opened_at": (base_ts + timedelta(hours=i)).isoformat(),
        }
        for i in range(1, counts["incidents"] + 1)
    ]

    return {
        "branches": branches,
        "merchants": merchants,
        "exchange_rates": exchange_rates,
        "customers": customers,
        "risk_classifications": risk_classifications,
        "accounts": accounts,
        "account_balances": account_balances,
        "transactions": transactions,
        "payments": payments,
        "cards": cards,
        "loans": loans,
        "repayments": repayments,
        "general_ledger_entries": gl_entries,
        "reconciliation_records": reconciliation_records,
        "pipeline_execution_events": pipeline_execution_events,
        "audit_events": audit_events,
        "operational_incidents": operational_incidents,
    }


def write_datasets(datasets: dict[str, list[dict[str, Any]]], output_dir: Path) -> dict[str, int]:
    """Write all entities to deterministic JSON and CSV files."""
    output_dir.mkdir(parents=True, exist_ok=True)
    summary: dict[str, int] = {}
    for name, rows in datasets.items():
        json_path = output_dir / f"{name}.json"
        json_path.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")

        csv_path = output_dir / f"{name}.csv"
        fieldnames: list[str] = []
        seen: set[str] = set()
        for row in rows:
            for key in row:
                if key not in seen:
                    seen.add(key)
                    fieldnames.append(key)
        with csv_path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        summary[name] = len(rows)

    manifest = {
        "generated_by": "datasets/generators/generate_synthetic_banking.py",
        "entity_count": len(summary),
        "total_rows": sum(summary.values()),
        "entities": summary,
    }
    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic banking datasets.")
    parser.add_argument("--seed", type=int, default=42, help="Deterministic RNG seed.")
    parser.add_argument(
        "--scale",
        choices=sorted(SCALE_PRESETS.keys()),
        default="small",
        help="Dataset scale preset.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "synthetic",
        help="Output directory for generated JSON/CSV files.",
    )
    args = parser.parse_args()
    datasets = generate_all(seed=args.seed, scale=args.scale)
    summary = write_datasets(datasets, args.output)
    print(f"Generated {len(summary)} synthetic banking entities ({sum(summary.values())} rows) -> {args.output}")


if __name__ == "__main__":
    main()
