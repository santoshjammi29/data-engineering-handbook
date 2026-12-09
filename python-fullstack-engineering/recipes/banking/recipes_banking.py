"""Banking & Financial Engineering Recipes (22 runnable ledger/FX/risk/AML recipes)."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import ROUND_HALF_EVEN, Decimal
from typing import Any


def recipe_double_entry_posting_validator() -> dict[str, Any]:
    legs = [("DR", Decimal("250.00")), ("CR", Decimal("250.00"))]
    dr = sum((a for s, a in legs if s == "DR"), Decimal("0.00"))
    cr = sum((a for s, a in legs if s == "CR"), Decimal("0.00"))
    return {"balanced": dr == cr, "total": str(dr)}


def recipe_penny_exact_split_allocation() -> dict[str, Any]:
    total = Decimal("100.00")
    n = 3
    base = (total / n).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
    parts = [base] * (n - 1)
    parts.append(total - sum(parts, Decimal("0.00")))
    return {"parts": [str(p) for p in parts], "exact_sum": sum(parts, Decimal("0.00")) == total}


def recipe_fx_conversion_with_spread() -> dict[str, Any]:
    amount_eur = Decimal("1000.00")
    mid_rate = Decimal("1.0850")
    spread_bps = Decimal("20")
    eff_rate = mid_rate * (Decimal("1") - spread_bps / Decimal("10000"))
    usd = (amount_eur * eff_rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
    return {"usd": str(usd)}


def recipe_daily_simple_interest_act365() -> dict[str, Any]:
    principal = Decimal("10000.00")
    annual_rate = Decimal("0.05")
    days = Decimal("30")
    interest = (principal * annual_rate * days / Decimal("365")).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
    return {"interest": str(interest)}


def recipe_iban_mod97_check() -> dict[str, Any]:
    iban = "GB82WEST12345698765432"
    rearranged = iban[4:] + iban[:4]
    numeric = "".join(str(ord(c) - 55) if c.isalpha() else c for c in rearranged)
    return {"valid_mod97": int(numeric) % 97 == 1}


def recipe_luhn_card_checksum_synthetic() -> dict[str, Any]:
    digits = [int(d) for d in "4111111111111111"]
    total = 0
    for idx, d in enumerate(reversed(digits)):
        if idx % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return {"luhn_valid": total % 10 == 0}


def recipe_nostro_vostro_recon_diff() -> dict[str, Any]:
    internal = Decimal("50000.00")
    statement = Decimal("49985.00")
    return {"variance": str(internal - statement), "matched": internal == statement}


def recipe_aml_structuring_smurfing_detector() -> dict[str, Any]:
    deposits = [Decimal("9500.00"), Decimal("9800.00"), Decimal("9400.00")]
    near_threshold = [d for d in deposits if Decimal("9000.00") <= d < Decimal("10000.00")]
    return {"flagged": len(near_threshold) >= 3}


def recipe_sanctions_exact_and_alias_match() -> dict[str, Any]:
    watchlist = {"BAD_ENTITY_LLC", "SHELL_HOLDINGS"}
    candidate = "bad_entity_llc".upper()
    return {"hit": candidate in watchlist}


def recipe_lcr_liquidity_coverage_ratio() -> dict[str, Any]:
    hqla = Decimal("135000000")
    net_outflows = Decimal("100000000")
    lcr = (hqla / net_outflows * Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
    return {"lcr_pct": str(lcr), "compliant": lcr >= Decimal("100.00")}


def recipe_cet1_capital_ratio() -> dict[str, Any]:
    cet1 = Decimal("14500000")
    rwa = Decimal("100000000")
    ratio = (cet1 / rwa * Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
    return {"cet1_pct": str(ratio)}


def recipe_expected_credit_loss_ifrs9() -> dict[str, Any]:
    pd, lgd, ead = Decimal("0.02"), Decimal("0.45"), Decimal("100000.00")
    ecl = (pd * lgd * ead).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
    return {"ecl": str(ecl)}


def recipe_value_date_t_plus_2_business_days() -> dict[str, Any]:
    d = date(2026, 4, 3)  # Friday
    added = 0
    while added < 2:
        d += timedelta(days=1)
        if d.weekday() < 5:
            added += 1
    return {"value_date": d.isoformat()}


def recipe_overdraft_available_balance() -> dict[str, Any]:
    ledger = Decimal("200.00")
    holds = Decimal("75.00")
    od_limit = Decimal("500.00")
    available = ledger - holds + od_limit
    return {"available": str(available)}


def recipe_dormant_account_classifier() -> dict[str, Any]:
    days_inactive = 400
    return {"dormant": days_inactive >= 365}


def recipe_wire_cutoff_time_router() -> dict[str, Any]:
    hour_utc = 17
    settlement = "NEXT_BUSINESS_DAY" if hour_utc >= 16 else "SAME_DAY"
    return {"settlement": settlement}


def recipe_chargeback_reason_mapper() -> dict[str, Any]:
    codes = {"4837": "NO_CARDHOLDER_AUTH", "4853": "GOODS_NOT_RECEIVED"}
    return {"reason": codes["4837"]}


def recipe_iso20022_pacs008_summary() -> dict[str, Any]:
    msg = {"msg_id": "MSG-1", "nb_of_txs": 2, "ctrl_sum": Decimal("300.00")}
    return {"ctrl_sum": str(msg["ctrl_sum"]), "txs": msg["nb_of_txs"]}


def recipe_loan_amortization_first_month() -> dict[str, Any]:
    principal = Decimal("120000.00")
    monthly_rate = Decimal("0.06") / Decimal("12")
    interest = (principal * monthly_rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
    return {"month1_interest": str(interest)}


def recipe_kyc_risk_score_tier() -> dict[str, Any]:
    score = 78
    tier = "HIGH" if score >= 75 else "MEDIUM" if score >= 40 else "LOW"
    return {"tier": tier}


def recipe_fee_waiver_eligibility() -> dict[str, Any]:
    avg_balance = Decimal("15000.00")
    return {"fee_waived": avg_balance >= Decimal("10000.00")}


def recipe_gl_trial_balance_zero_check() -> dict[str, Any]:
    entries = [Decimal("500.00"), Decimal("-200.00"), Decimal("-300.00")]
    net = sum(entries, Decimal("0.00"))
    return {"trial_balance_zero": net == Decimal("0.00")}
