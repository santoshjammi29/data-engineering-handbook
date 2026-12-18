"""
Distributed IFRS 9 Multi-Scenario Expected Credit Loss (ECL) Engine
Evaluates Significant Increase in Credit Risk (SICR) staging and computes
probability-weighted provisions across macroeconomic projections.
"""
import argparse
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

def evaluate_sicr_and_ecl(facilities_df, macro_scenarios_df):
    """
    Classifies loans into IFRS 9 Stages:
    - Stage 1: Performing (12-month ECL)
    - Stage 2: Underperforming / SICR (Lifetime ECL)
    - Stage 3: Non-performing / Defaulted (Specific provisions)
    """
    staged = facilities_df.withColumn(
        "ifrs9_stage",
        F.when((F.col("days_past_due") >= 90) | (F.col("internal_rating") >= 20), F.lit(3))
        .when((F.col("days_past_due") >= 30) | ((F.col("internal_rating") - F.col("origination_rating")) >= 2), F.lit(2))
        .otherwise(F.lit(1))
    )

    # Join with macroeconomic projection curves (Baseline, Adverse, Severe Adverse)
    joined = staged.join(F.broadcast(macro_scenarios_df), "portfolio_segment")

    # Select appropriate PD horizon based on stage
    scored = joined.withColumn(
        "effective_pd",
        F.when(F.col("ifrs9_stage") == 1, F.col("pd_12m") * F.col("macro_multiplier"))
        .otherwise(F.col("pd_lifetime") * F.col("macro_multiplier"))
    ).withColumn(
        "scenario_ecl",
        F.col("drawn_exposure") * F.col("effective_pd") * F.col("lgd_ratio") * F.col("discount_factor")
    )

    # Calculate final probability-weighted ECL
    final_provisions = (
        scored.groupBy("facility_id", "counterparty_id", "ifrs9_stage", "currency")
        .agg(
            F.sum(F.col("scenario_ecl") * F.col("scenario_weight")).alias("weighted_ecl_provision"),
            F.max("drawn_exposure").alias("total_ead")
        )
    )
    return final_provisions

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--catalog", default="prod_risk_catalog")
    args = parser.parse_args()

    spark = SparkSession.builder.appName("IFRS9_ECL_Calculation").getOrCreate()

    facilities_df = spark.table(f"{args.catalog}.silver.conformed_credit_facilities")
    scenarios_df = spark.table(f"{args.catalog}.reference.macro_scenarios")

    ecl_results = evaluate_sicr_and_ecl(facilities_df, scenarios_df)

    (
        ecl_results.write
        .format("delta")
        .mode("overwrite")
        .option("mergeSchema", "true")
        .saveAsTable(f"{args.catalog}.gold.ifrs9_provisions")
    )
    print("IFRS 9 ECL calculation successfully committed.")

if __name__ == "__main__":
    main()
