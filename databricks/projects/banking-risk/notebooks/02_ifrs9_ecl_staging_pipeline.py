# Databricks notebook source
# MAGIC %md
# MAGIC > 🧭 **Modern Data Engineering Ecosystem Navigation**
# MAGIC > - 📘 **Architecture & Concept:** [Data System Design — Lakehouse & Medallion Architecture](https://github.com/santoshjammi29/data-engineering-handbook/tree/main/data-system-design/modules/01_lakehouse_and_medallion_architecture)
# MAGIC > - 💻 **Hands-On Recipe:** [dbt Handbook — Module 06: Data Contracts & Model Constraints](https://github.com/santoshjammi29/data-engineering-handbook/tree/main/sql/dbt/modules/06_data_contracts_and_model_constraints)
# MAGIC > - 🔬 **Empirical Lab:** [Banking Risk Lakehouse — IFRS 9 ECL Staging Pipeline](https://github.com/santoshjammi29/data-engineering-handbook/blob/main/databricks/projects/banking-risk/notebooks/02_ifrs9_ecl_staging_pipeline.py) *(You are here)*
# MAGIC > - 🚨 **Incident Runbook:** [DataOps Runbook 09: Observability & SLA Alerting](https://github.com/santoshjammi29/data-engineering-handbook/tree/main/dataops-cicd/modules/09_observability_sla_alerting_and_telemetry)
# MAGIC > - 🎯 **Interview Defense:** [Interview Handbook — Pillar 12: Data Modeling and CDC](https://github.com/santoshjammi29/data-engineering-handbook/blob/main/data-system-design/interview-preparation/pillars/12_data_modeling_and_cdc.md)
# MAGIC > - 🌐 **Interactive Web Practice:** [Practice on moderndataengineer.uk](https://moderndataengineer.uk/practice/sql)

# COMMAND ----------
# MAGIC %md
# MAGIC # IFRS 9 Expected Credit Loss (ECL) Calculation Engine
# MAGIC
# MAGIC ## Regulatory Standard: IFRS 9 Financial Instruments & EBA Staging Guidelines
# MAGIC
# MAGIC ### Three-Stage Impairment Model:
# MAGIC - **Stage 1 (Performing)**: No significant increase in credit risk since origination. Provision = 12-Month ECL.
# MAGIC - **Stage 2 (Underperforming / SICR)**: Significant Increase in Credit Risk (30+ DPD, $\ge 2$ notch rating downgrade, or forbearance). Provision = Lifetime ECL.
# MAGIC - **Stage 3 (Credit-Impaired / Default)**: Objective evidence of default (90+ DPD, bankruptcy, debt restructuring). Provision = Specific Lifetime Impairment.
# MAGIC
# MAGIC ### Multi-Scenario Macroeconomic Probability Weighting:
# MAGIC $$\text{Total ECL} = \sum_{s \in \{\text{Baseline, Adverse, Favorable}\}} w_s \cdot (\text{PD}_s \times \text{LGD}_s \times \text{EAD} \times \text{Discount Factor})$$

# COMMAND ----------

MACRO_SCENARIOS = {
    "BASELINE": {"weight": 0.50, "pd_scalar": 1.00, "lgd_scalar": 1.00},
    "ADVERSE": {"weight": 0.30, "pd_scalar": 1.35, "lgd_scalar": 1.15},
    "FAVORABLE": {"weight": 0.20, "pd_scalar": 0.80, "lgd_scalar": 0.90},
}

class IFRS9ECLEngine:
    """
    Production IFRS 9 Staging and Probability-Weighted ECL Calculator.
    """

    @staticmethod
    def classify_stage(
        days_past_due: int,
        origination_rating: int,
        current_rating: int,
        is_forbearance: bool = False
    ) -> int:
        """
        Determines IFRS 9 stage based on objective trigger criteria:
        - Stage 3: DPD >= 90 or rating >= 20 (default grade)
        - Stage 2 (SICR): DPD >= 30, rating downgrade >= 2 notches, or forbearance
        - Stage 1: All performing exposures
        """
        if days_past_due >= 90 or current_rating >= 20:
            return 3
        rating_downgrade = current_rating - origination_rating
        if days_past_due >= 30 or rating_downgrade >= 2 or is_forbearance:
            return 2
        return 1

    @staticmethod
    def calculate_ecl(
        stage: int,
        ead: float,
        pd_12m: float,
        pd_lifetime: float,
        lgd: float,
        effective_interest_rate: float,
        tenor_years: float = 1.0
    ) -> dict[str, float]:
        """
        Computes scenario-weighted Expected Credit Loss across macroeconomic scenarios.
        """
        discount_factor = 1.0 / ((1.0 + effective_interest_rate) ** tenor_years)

        scenario_ecls = {}
        weighted_ecl = 0.0

        for scn_name, scn in MACRO_SCENARIOS.items():
            base_pd = pd_12m if stage == 1 else pd_lifetime
            scenario_pd = min(1.0, base_pd * scn["pd_scalar"])
            scenario_lgd = min(1.0, lgd * scn["lgd_scalar"])

            scenario_loss = ead * scenario_pd * scenario_lgd * discount_factor
            scenario_ecls[scn_name] = round(scenario_loss, 2)
            weighted_ecl += scenario_loss * scn["weight"]

        return {
            "stage": stage,
            "ead": round(ead, 2),
            "weighted_ecl": round(weighted_ecl, 2),
            "provision_rate_pct": round((weighted_ecl / ead) * 100.0, 3) if ead > 0 else 0.0,
            "scenario_breakdown": scenario_ecls
        }

# COMMAND ----------
# Verification Demo across sample loan portfolio
sample_facilities = [
    {"facility_id": "LN_STAGE1_001", "dpd": 0, "orig_rating": 4, "curr_rating": 4, "ead": 250000.0, "pd_12m": 0.008, "pd_life": 0.025, "lgd": 0.35, "eir": 0.045},
    {"facility_id": "LN_STAGE2_002", "dpd": 45, "orig_rating": 4, "curr_rating": 7, "ead": 500000.0, "pd_12m": 0.035, "pd_life": 0.120, "lgd": 0.40, "eir": 0.052},
    {"facility_id": "LN_STAGE3_003", "dpd": 95, "orig_rating": 5, "curr_rating": 21, "ead": 150000.0, "pd_12m": 1.0, "pd_life": 1.0, "lgd": 0.65, "eir": 0.060},
]

print(f"{'Facility ID':<16} | {'Stage':<6} | {'EAD (EUR)':<12} | {'Weighted ECL':<14} | {'Provision %':<12}")
print("-" * 70)
for fac in sample_facilities:
    stg = IFRS9ECLEngine.classify_stage(fac["dpd"], fac["orig_rating"], fac["curr_rating"])
    calc = IFRS9ECLEngine.calculate_ecl(stg, fac["ead"], fac["pd_12m"], fac["pd_life"], fac["lgd"], fac["eir"])
    print(f"{fac['facility_id']:<16} | Stage {calc['stage']} | {calc['ead']:>10,.2f} | {calc['weighted_ecl']:>12,.2f} | {calc['provision_rate_pct']:>10.3f}%")
