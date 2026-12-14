from pathlib import Path
import numpy as np
import pandas as pd

project_folder = Path(__file__).resolve().parents[1]
clean_path = project_folder / "data" / "processed" / "transactions_clean.csv"
scored_path = project_folder / "data" / "processed" / "transactions_risk_scored.csv"
report_folder = project_folder / "reports"
report_path = report_folder / "risk_scoring_summary.md"

if not clean_path.exists():
    raise FileNotFoundError(f"Cleaned dataset not found: {clean_path}. Run 02_clean_data.py first.")

transactions = pd.read_csv(clean_path)

# Rule 1: TRANSFER and CASH_OUT are money-movement types for review in this dataset.
# Rule 2: amounts at or above the dataset's 99th percentile are high-value outliers.
amount_threshold = float(transactions["amount"].quantile(0.99))
movement_type_rule = transactions["type"].isin(["TRANSFER", "CASH_OUT"])
high_amount_rule = transactions["amount"] >= amount_threshold

# Each transparent rule adds one point. Fraud labels are not used in these inputs.
transactions["risk_score"] = movement_type_rule.astype("int8") + high_amount_rule.astype("int8")
transactions["risk_category"] = np.select(
    [transactions["risk_score"] == 0, transactions["risk_score"] == 1, transactions["risk_score"] == 2],
    ["Low Risk", "Medium Risk", "High Risk"],
    default="Review",
)
transactions["risk_reason"] = np.select(
    [movement_type_rule & high_amount_rule, movement_type_rule, high_amount_rule],
    [
        "TRANSFER/CASH_OUT and amount at or above dataset 99th percentile",
        "TRANSFER/CASH_OUT type",
        "Amount at or above dataset 99th percentile",
    ],
    default="No configured rule triggered",
)

# Use isFraud only after scoring to describe how these heuristics line up with the simulation labels.
category_order = ["Low Risk", "Medium Risk", "High Risk"]
summary = transactions.groupby("risk_category").agg(
    transactions=("isFraud", "size"),
    fraud_labeled_transactions=("isFraud", "sum"),
    transaction_value=("amount", "sum"),
).reindex(category_order, fill_value=0)
summary["fraud_label_rate_pct"] = np.where(
    summary["transactions"] > 0,
    summary["fraud_labeled_transactions"] / summary["transactions"] * 100,
    0,
)
all_fraud_labels = int(transactions["isFraud"].sum())
summary["share_of_fraud_labels_pct"] = (
    summary["fraud_labeled_transactions"] / all_fraud_labels * 100 if all_fraud_labels else 0
)

scored_path.parent.mkdir(parents=True, exist_ok=True)
report_folder.mkdir(parents=True, exist_ok=True)
transactions.to_csv(scored_path, index=False)
summary.to_csv(report_folder / "risk_category_summary.csv")

high_rows = summary.loc["High Risk", "transactions"]
medium_high = summary.loc[["Medium Risk", "High Risk"], "transactions"].sum()
medium_high_fraud = summary.loc[["Medium Risk", "High Risk"], "fraud_labeled_transactions"].sum()
coverage_pct = medium_high_fraud / all_fraud_labels * 100 if all_fraud_labels else 0

report = [
    "# Stage 3 — Explainable rule-based risk categories",
    "",
    "## Rules",
    "",
    f"1. Add 1 point when `type` is `TRANSFER` or `CASH_OUT`.",
    f"2. Add 1 point when `amount` is at least the cleaned dataset's 99th percentile: {amount_threshold:,.2f} dataset units.",
    "3. Map score 0 to Low Risk, score 1 to Medium Risk, and score 2 to High Risk.",
    "",
    "The score uses transaction type and amount only. Neither `isFraud` nor `isFlaggedFraud` is an input. The `isFraud` label is used below only for descriptive comparison after categories have been assigned.",
    "",
    "## Category results",
    "",
    "| Category | Transactions | Fraud-labeled rows | Label rate | Share of all fraud labels |",
    "| --- | ---: | ---: | ---: | ---: |",
]
for category in category_order:
    row = summary.loc[category]
    report.append(
        f"| {category} | {int(row['transactions']):,} | {int(row['fraud_labeled_transactions']):,} | "
        f"{row['fraud_label_rate_pct']:.4f}% | {row['share_of_fraud_labels_pct']:.2f}% |"
    )
report.extend([
    "",
    f"High Risk contains {int(high_rows):,} rows. Medium and High together contain {int(medium_high):,} rows and {int(medium_high_fraud):,} of the {all_fraud_labels:,} simulator-labeled fraud rows ({coverage_pct:.2f}%).",
    "",
    "## Important interpretation",
    "",
    "This is a transparent triage heuristic for a portfolio exercise, not a trained or validated fraud prediction model. It does not estimate the probability that a transaction is fraudulent, and its category rates are descriptive comparisons against PaySim's simulated labels. A real payment operation would calibrate thresholds on its own reviewed outcomes and monitor false positives, missed fraud, customer impact, and changing behavior before using rules operationally.",
    "",
    f"The enriched CSV for Power BI is `{scored_path.relative_to(project_folder).as_posix()}`. It adds `risk_score`, `risk_category`, and `risk_reason` to the cleaned source fields.",
    "",
])
report_path.write_text("\n".join(report), encoding="utf-8")

print(f"99th percentile amount threshold: {amount_threshold:,.2f} dataset units")
print("\nRisk category summary:")
print(summary[["transactions", "fraud_labeled_transactions", "fraud_label_rate_pct", "share_of_fraud_labels_pct"]].to_string(float_format=lambda value: f"{value:,.4f}"))
print(f"\nRisk-scored CSV: {scored_path}")
print(f"Risk summary:    {report_path}")
