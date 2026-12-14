from pathlib import Path
import numpy as np
import pandas as pd

project_folder = Path(__file__).resolve().parents[1]
scored_path = project_folder / "data" / "processed" / "transactions_risk_scored.csv"
powerbi_path = project_folder / "data" / "processed" / "transactions_powerbi.csv"

if not scored_path.exists():
    raise FileNotFoundError(f"Risk-scored dataset not found: {scored_path}. Run 04_rule_based_risk.py first.")

# Keep only fields used by the report, so account identifiers and balance details do not enter the PBIX.
columns = [
    "step", "type", "amount", "isFraud", "isFlaggedFraud",
    "risk_score", "risk_category", "risk_reason",
]
transactions = pd.read_csv(scored_path, usecols=columns)

# Derive the time grouping from PaySim's hourly step, not from an invented calendar date.
transactions["simulation_day"] = ((transactions["step"] - 1) // 24 + 1).astype("int16")

# Keep zero separate and sort the amount bands from low to high in Power BI.
amount_bins = [-0.01, 0, 10_000, 100_000, 500_000, 1_000_000, 5_000_000, np.inf]
amount_labels = ["Zero", "(0, 10k]", "(10k, 100k]", "(100k, 500k]", "(500k, 1m]", "(1m, 5m]", ">5m"]
transactions["amount_band"] = pd.cut(
    transactions["amount"], bins=amount_bins, labels=amount_labels, include_lowest=True
).astype("string")
transactions["amount_band_sort"] = pd.cut(
    transactions["amount"], bins=amount_bins, labels=False, include_lowest=True
).astype("int8")

ordered_columns = [
    "step", "simulation_day", "type", "amount", "amount_band", "amount_band_sort",
    "isFraud", "isFlaggedFraud", "risk_score", "risk_category", "risk_reason",
]
transactions[ordered_columns].to_csv(powerbi_path, index=False)

print(f"Power BI rows: {len(transactions):,}")
print(f"Power BI columns: {len(ordered_columns)}")
print(f"Power BI source: {powerbi_path}")
print("Excluded from the Power BI export: account identifiers and four balance fields.")
