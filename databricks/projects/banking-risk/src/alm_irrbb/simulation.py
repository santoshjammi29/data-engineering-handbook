"""
Asset & Liability Management (ALM) Dynamic Simulation Engine
Calculates Interest Rate Risk in the Banking Book (IRRBB) across balance sheet positions
under standard European regulatory shock curves (+/-200bps, steepener, flattener).
"""
import argparse
import pandas as pd
import numpy as np
from pyspark.sql import SparkSession
from pyspark.sql.functions import pandas_udf, col
from pyspark.sql.types import ArrayType, StructType, StructField, DoubleType, IntegerType

cashflow_schema = ArrayType(StructType([
    StructField("period_month", IntegerType(), False),
    StructField("projected_cashflow", DoubleType(), False),
    StructField("discounted_pv", DoubleType(), False)
]))

@pandas_udf(cashflow_schema)
def project_contract_cashflows(
    principal_series: pd.Series,
    rate_series: pd.Series,
    term_months_series: pd.Series,
    shock_bps_series: pd.Series
) -> pd.Series:
    """
    Vectorized NumPy projection of amortization cash flows and Present Value (PV) discounting
    across regulatory interest rate shock curves with behavioral prepayment rates.
    """
    results = []
    for principal, base_rate, term, shock in zip(principal_series, rate_series, term_months_series, shock_bps_series, strict=False):
        effective_annual_rate = max(0.0001, base_rate + (shock / 10000.0))
        monthly_rate = effective_annual_rate / 12.0
        periods = np.arange(1, int(term) + 1)

        # Behavioral Prepayment Rate (CPR) dynamic adjustment
        annual_cpr = 0.07 if shock < 0 else 0.03
        monthly_cpr = 1.0 - (1.0 - annual_cpr) ** (1.0 / 12.0)

        # Fixed annuity formula
        annuity_factor = (monthly_rate / (1.0 - (1.0 + monthly_rate) ** (-term)))
        monthly_installment = principal * annuity_factor

        balance = principal
        cf_rows = []
        for m in periods:
            interest = balance * monthly_rate
            scheduled_principal = monthly_installment - interest
            prepayment = balance * monthly_cpr
            total_cf = scheduled_principal + interest + prepayment
            balance = max(0.0, balance - (scheduled_principal + prepayment))

            # Discount to present value for Economic Value of Equity (EVE)
            pv = total_cf / ((1.0 + monthly_rate) ** m)
            cf_rows.append((int(m), float(total_cf), float(pv)))
            if balance <= 0.0:
                break

        results.append(cf_rows)
    return pd.Series(results)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--catalog", default="prod_risk_catalog")
    args = parser.parse_args()

    spark = SparkSession.builder.appName("ALM_IRRBB_Simulation").getOrCreate()

    # Load conformed active contracts
    contracts_df = spark.table(f"{args.catalog}.silver.active_contracts")
    scenarios_df = spark.table(f"{args.catalog}.reference.regulatory_shock_curves")

    # Cross-join scenarios for multi-curve evaluation
    sim_inputs = contracts_df.crossJoin(scenarios_df)

    simulated_cf = sim_inputs.withColumn(
        "cashflow_vector",
        project_contract_cashflows(
            col("principal_amount"),
            col("contract_rate"),
            col("remaining_term_months"),
            col("shock_bps")
        )
    )

    (
        simulated_cf.write
        .format("delta")
        .mode("overwrite")
        .option("mergeSchema", "true")
        .saveAsTable(f"{args.catalog}.gold.simulated_cashflows")
    )
    print("ALM cash flow simulation complete.")

if __name__ == "__main__":
    main()
