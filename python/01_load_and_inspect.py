from pathlib import Path
import pandas as pd

# Find the project folder, then the raw PaySim CSV inside it.
project_folder = Path(__file__).resolve().parents[1]
csv_path = project_folder / "data" / "raw" / "PS_20174392719_1491204439457_log.csv"

if not csv_path.exists():
    raise FileNotFoundError(f"Dataset not found: {csv_path}")

# Load the CSV into a pandas DataFrame (a table in Python).
transactions = pd.read_csv(csv_path)

print("First five rows:")
print(transactions.head())
print("\nDataset shape (rows, columns):", transactions.shape)
print("\nColumn data types and non-empty values:")
transactions.info()

print("\nMissing values by column:")
print(transactions.isna().sum().to_string())
print("\nExact duplicate rows:", int(transactions.duplicated().sum()))

print("\nAmount checks:")
print("Minimum:", transactions["amount"].min())
print("Maximum:", transactions["amount"].max())
print("Zero-amount rows:", int((transactions["amount"] == 0).sum()))
print("Negative-amount rows:", int((transactions["amount"] < 0).sum()))
print("Percentiles:")
print(transactions["amount"].quantile([0.50, 0.95, 0.99, 0.999, 1.00]).to_string())

print("\nFraud-label values:", sorted(transactions["isFraud"].dropna().unique().tolist()))
print("Flag-label values:", sorted(transactions["isFlaggedFraud"].dropna().unique().tolist()))
print("Simulation step range:", transactions["step"].min(), "to", transactions["step"].max())
