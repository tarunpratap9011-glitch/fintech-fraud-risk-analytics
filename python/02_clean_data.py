from pathlib import Path
import numpy as np
import pandas as pd

project_folder = Path(__file__).resolve().parents[1]
raw_path = project_folder / "data" / "raw" / "PS_20174392719_1491204439457_log.csv"
clean_path = project_folder / "data" / "processed" / "transactions_clean.csv"
report_path = project_folder / "docs" / "data_quality_report.md"

if not raw_path.exists():
    raise FileNotFoundError(f"Raw dataset not found: {raw_path}")

transactions = pd.read_csv(raw_path)
rows_before = len(transactions)
missing_cells = int(transactions.isna().sum().sum())
duplicate_rows = int(transactions.duplicated().sum())

# Check that the two supplied labels contain only the documented binary values.
for label_column in ["isFraud", "isFlaggedFraud"]:
    unexpected = sorted(set(transactions[label_column].dropna().unique()) - {0, 1})
    if unexpected:
        raise ValueError(f"Unexpected values in {label_column}: {unexpected}")

# Remove incomplete records, exact duplicate records, and invalid negative/non-finite amounts.
# Zero-value and unusually large but finite amounts are retained for analysis.
missing_row_mask = transactions.isna().any(axis=1)
invalid_amount_mask = (~np.isfinite(transactions["amount"])) | (transactions["amount"] < 0)
cleaned = transactions.loc[~missing_row_mask & ~invalid_amount_mask].drop_duplicates().copy()
rows_after = len(cleaned)
rows_removed = rows_before - rows_after

# Export the original 11 fields with only the stated record-level cleaning applied.
cleaned.to_csv(clean_path, index=False)

amount_quantiles = cleaned["amount"].quantile([0.50, 0.95, 0.99, 0.999, 1.00])
missing_by_column = transactions.isna().sum()
report_lines = [
    "# Stage 1 — Data quality and cleaning report",
    "",
    "## Input and output",
    "",
    f"- Input file: `{raw_path.name}`",
    f"- Rows before cleaning: {rows_before:,}",
    f"- Rows after cleaning: {rows_after:,}",
    f"- Rows removed: {rows_removed:,}",
    f"- Exact duplicate rows found: {duplicate_rows:,}",
    f"- Missing cells found: {missing_cells:,}",
    "",
    "## Missing values by column",
    "",
    "| Column | Missing values |",
    "| --- | ---: |",
]
report_lines.extend(f"| `{column}` | {int(count):,} |" for column, count in missing_by_column.items())
report_lines.extend([
    "",
    "## Amount checks",
    "",
    f"- Minimum: {cleaned['amount'].min():,.2f}",
    f"- Maximum: {cleaned['amount'].max():,.2f}",
    f"- Zero-value rows retained: {int((cleaned['amount'] == 0).sum()):,}",
    f"- Negative or non-finite rows found: {int(invalid_amount_mask.sum()):,}",
    "",
    "| Percentile | Amount |",
    "| ---: | ---: |",
])
report_lines.extend(f"| {percentile * 100:g}th | {value:,.2f} |" for percentile, value in amount_quantiles.items())
report_lines.extend([
    "",
    "## Cleaning decisions",
    "",
    "- The binary labels were checked and contained only 0 and 1.",
    "- Missing records, exact duplicate records, and negative/non-finite amounts are removed by the script if present.",
    "- Zero amounts and unusually high finite amounts are retained. An unusual value is not automatically an error or fraud.",
    "- No currency symbol is assigned because the public dataset documentation does not establish a reporting currency for this file.",
    "- The cleaned export retains the source's 11 columns; no fraud labels are used to alter transaction records.",
    "",
    "## Data types",
    "",
    "```text",
    cleaned.dtypes.to_string(),
    "```",
    "",
])
report_path.write_text("\n".join(report_lines), encoding="utf-8")

print(f"Rows before cleaning: {rows_before:,}")
print(f"Rows after cleaning:  {rows_after:,}")
print(f"Rows removed:         {rows_removed:,}")
print(f"Cleaned CSV:          {clean_path}")
print(f"Quality report:       {report_path}")
