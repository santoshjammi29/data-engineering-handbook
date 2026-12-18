# Databricks notebook source
# MAGIC %md
# MAGIC > 🧭 **Modern Data Engineering Ecosystem Navigation**
# MAGIC > - 📘 **Architecture & Concept:** [Data System Design — Lakehouse & Medallion Architecture](https://github.com/santoshjammi29/data-engineering-handbook/tree/main/data-system-design/modules/01_lakehouse_and_medallion_architecture)
# MAGIC > - 💻 **Hands-On Recipe:** [Databricks Handbook — Notebook 04_02: Declarative DLT Pipelines](https://github.com/santoshjammi29/data-engineering-handbook/blob/main/databricks/notebooks/04_lakeflow_ingestion_and_dlt/04_02_dlt_streaming_bronze_to_silver.py)
# MAGIC > - 🔬 **Empirical Lab:** [Banking Risk Lakehouse — Monte Carlo IRRBB Simulation](https://github.com/santoshjammi29/data-engineering-handbook/blob/main/databricks/projects/banking-risk/notebooks/01_irrbb_monte_carlo_ecb_shocks.py) *(You are here)*
# MAGIC > - 🚨 **Incident Runbook:** [DataOps Runbook 09: Observability & SLA Alerting](https://github.com/santoshjammi29/data-engineering-handbook/tree/main/dataops-cicd/modules/09_observability_sla_alerting_and_telemetry)
# MAGIC > - 🎯 **Interview Defense:** [Interview Handbook — Pillar 14: System Design at Scale](https://github.com/santoshjammi29/data-engineering-handbook/blob/main/data-system-design/interview-preparation/pillars/14_system_design_at_scale.md)
# MAGIC > - 🌐 **Interactive Web Practice:** [Practice on moderndataengineer.uk](https://moderndataengineer.uk/practice/databricks)

# COMMAND ----------
# MAGIC %md
# MAGIC # Asset & Liability Management (ALM) — IRRBB Monte Carlo Simulation Engine
# MAGIC
# MAGIC ## Regulatory Framework: EBA/GL/2018/02 & BCBS Standards on IRRBB
# MAGIC This engine calculates Interest Rate Risk in the Banking Book across retail and wholesale balance sheets:
# MAGIC 1. **Economic Value of Equity ($\Delta$EVE)**: Run-off balance sheet cash flow discounting across 6 supervisory shock curves.
# MAGIC 2. **Net Interest Income ($\Delta$NII)**: 12-month and 24-month earnings sensitivity under constant balance sheet assumption.
# MAGIC
# MAGIC ### The 6 ECB / EBA Supervisory Standard Shock Scenarios:
# MAGIC - **Scenario 1**: Parallel Shock Up (+200 bps for EUR)
# MAGIC - **Scenario 2**: Parallel Shock Down (-200 bps floored at 0% or regulatory bound)
# MAGIC - **Scenario 3**: Steepener Shock (short rates down, long rates up)
# MAGIC - **Scenario 4**: Flattener Shock (short rates up, long rates down)
# MAGIC - **Scenario 5**: Short Rates Shock Up (+250 bps short, decaying to 0 bps long)
# MAGIC - **Scenario 6**: Short Rates Shock Down (-250 bps short, decaying to 0 bps long)

# COMMAND ----------
import numpy as np

# ── 1. Define ECB Regulatory 6 Shock Curve Parameters ─────────────────────────
ECB_SHOCK_SCENARIOS = {
    "PARALLEL_UP": {"name": "Parallel Shock Up (+200 bps)", "short_bps": 200, "long_bps": 200},
    "PARALLEL_DOWN": {"name": "Parallel Shock Down (-200 bps)", "short_bps": -200, "long_bps": -200},
    "STEEPENER": {"name": "Steepener Shock (Short Down / Long Up)", "short_bps": -100, "long_bps": 150},
    "FLATTENER": {"name": "Flattener Shock (Short Up / Long Down)", "short_bps": 150, "long_bps": -100},
    "SHORT_UP": {"name": "Short Rates Shock Up", "short_bps": 250, "long_bps": 0},
    "SHORT_DOWN": {"name": "Short Rates Shock Down", "short_bps": -250, "long_bps": 0},
}

# COMMAND ----------
class IRRBBMonteCarloEngine:
    """
    Monte Carlo ALM Engine calculating Delta-NII and Delta-EVE.
    """

    def __init__(self, random_seed: int = 42):
        self.rng = np.random.default_rng(random_seed)

    def calculate_contract_cashflows(
        self,
        principal: float,
        base_annual_rate: float,
        term_months: int,
        shock_bps: float,
        prepayment_cpr: float = 0.05
    ) -> list[tuple[int, float, float]]:
        """
        Projects monthly amortization cashflows and discounted Present Value (PV).
        Returns list of (month, total_cashflow, pv).
        """
        effective_annual_rate = max(0.0001, base_annual_rate + (shock_bps / 10000.0))
        monthly_rate = effective_annual_rate / 12.0
        monthly_smm = 1.0 - (1.0 - prepayment_cpr) ** (1.0 / 12.0)

        # Standard annuity installment formula
        if monthly_rate > 0:
            scheduled_payment = principal * (monthly_rate / (1.0 - (1.0 + monthly_rate) ** (-term_months)))
        else:
            scheduled_payment = principal / term_months

        balance = principal
        cashflows = []
        for m in range(1, term_months + 1):
            if balance <= 0:
                break
            interest_component = balance * monthly_rate
            scheduled_principal = min(balance, scheduled_payment - interest_component)
            prepayment = max(0.0, (balance - scheduled_principal) * monthly_smm)
            total_principal = min(balance, scheduled_principal + prepayment)
            total_cashflow = total_principal + interest_component

            discount_factor = (1.0 + monthly_rate) ** (-m)
            pv = total_cashflow * discount_factor

            cashflows.append((m, total_cashflow, pv))
            balance -= total_principal

        return cashflows

    def evaluate_ecb_shocks(
        self,
        portfolio_positions: list[dict],
        n_simulations: int = 1000
    ) -> dict[str, dict[str, float]]:
        """
        Executes Monte Carlo simulations across all 6 ECB standard shock scenarios.
        Computes Delta-EVE (total portfolio PV change) and Delta-NII (12-month net interest income delta).
        """
        results = {}

        # Baseline NPV
        baseline_pv = sum(
            sum(pv for _, _, pv in self.calculate_contract_cashflows(
                pos["principal"], pos["rate"], pos["term_months"], 0, pos.get("cpr", 0.05)
            ))
            for pos in portfolio_positions
        )

        baseline_nii_12m = sum(
            sum(cf for m, cf, _ in self.calculate_contract_cashflows(
                pos["principal"], pos["rate"], pos["term_months"], 0, pos.get("cpr", 0.05)
            ) if m <= 12)
            for pos in portfolio_positions
        )

        for scenario_code, spec in ECB_SHOCK_SCENARIOS.items():
            shock_bps = spec["short_bps"]
            # Monte Carlo perturbation over shock distribution
            shock_draws = self.rng.normal(loc=shock_bps, scale=15.0, size=n_simulations)

            sim_pvs = []
            sim_niis = []
            for draw in shock_draws:
                draw_pv = sum(
                    sum(pv for _, _, pv in self.calculate_contract_cashflows(
                        pos["principal"], pos["rate"], pos["term_months"], draw, pos.get("cpr", 0.05)
                    ))
                    for pos in portfolio_positions
                )
                draw_nii = sum(
                    sum(cf for m, cf, _ in self.calculate_contract_cashflows(
                        pos["principal"], pos["rate"], pos["term_months"], draw, pos.get("cpr", 0.05)
                    ) if m <= 12)
                    for pos in portfolio_positions
                )
                sim_pvs.append(draw_pv)
                sim_niis.append(draw_nii)

            mean_pv = float(np.mean(sim_pvs))
            mean_nii = float(np.mean(sim_niis))
            delta_eve = mean_pv - baseline_pv
            delta_nii = mean_nii - baseline_nii_12m
            delta_eve_pct = (delta_eve / baseline_pv) * 100.0 if baseline_pv != 0 else 0.0

            results[scenario_code] = {
                "scenario_name": spec["name"],
                "baseline_pv": round(baseline_pv, 2),
                "shock_pv": round(mean_pv, 2),
                "delta_eve": round(delta_eve, 2),
                "delta_eve_pct": round(delta_eve_pct, 3),
                "delta_nii_12m": round(delta_nii, 2),
                "p95_delta_eve": round(float(np.percentile(sim_pvs, 5) - baseline_pv), 2),
            }

        return results

# COMMAND ----------
# Sample Balance Sheet Positions (Retail Mortgages, Corporate Facilities, Deposits)
sample_portfolio = [
    {"asset_id": "MORT_001", "type": "MORTGAGE", "principal": 50000000.0, "rate": 0.035, "term_months": 240, "cpr": 0.04},
    {"asset_id": "CORP_002", "type": "CORP_LOAN", "principal": 25000000.0, "rate": 0.048, "term_months": 60, "cpr": 0.02},
    {"asset_id": "RETAIL_003", "type": "CONSUMER", "principal": 15000000.0, "rate": 0.065, "term_months": 36, "cpr": 0.08},
]

engine = IRRBBMonteCarloEngine(random_seed=2026)
outcomes = engine.evaluate_ecb_shocks(sample_portfolio, n_simulations=500)

print(f"{'Scenario':<20} | {'Delta EVE (EUR)':<18} | {'Delta EVE %':<12} | {'Delta NII 12M':<15}")
print("-" * 72)
for k, v in outcomes.items():
    print(f"{k:<20} | {v['delta_eve']:>16,.2f} | {v['delta_eve_pct']:>10.2f}% | {v['delta_nii_12m']:>13,.2f}")
