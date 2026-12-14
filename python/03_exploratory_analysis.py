from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

project_folder = Path(__file__).resolve().parents[1]
clean_path = project_folder / "data" / "processed" / "transactions_clean.csv"
report_folder = project_folder / "reports"
chart_folder = report_folder / "charts"

if not clean_path.exists():
    raise FileNotFoundError(f"Cleaned dataset not found: {clean_path}. Run 02_clean_data.py first.")

chart_folder.mkdir(parents=True, exist_ok=True)
transactions = pd.read_csv(clean_path)
fraud = transactions.loc[transactions["isFraud"] == 1]

row_count = len(transactions)
fraud_count = len(fraud)
fraud_rate = fraud_count / row_count * 100
total_value = transactions["amount"].sum()
fraud_value = fraud["amount"].sum()
fraud_value_share = fraud_value / total_value * 100 if total_value else 0

# Summarize counts and amounts by transaction type.
by_type = transactions.groupby("type").agg(
    transactions=("isFraud", "size"),
    fraud_transactions=("isFraud", "sum"),
    total_value=("amount", "sum"),
)
fraud_value_by_type = fraud.groupby("type")["amount"].sum().rename("fraud_value")
by_type = by_type.join(fraud_value_by_type).fillna({"fraud_value": 0})
by_type["fraud_rate_pct"] = by_type["fraud_transactions"] / by_type["transactions"] * 100
by_type["share_of_fraud_pct"] = by_type["fraud_transactions"] / fraud_count * 100
by_type["fraud_value_share_pct"] = by_type["fraud_value"] / fraud_value * 100 if fraud_value else 0
by_type = by_type.sort_values("fraud_transactions", ascending=False)

# Use clear dataset-unit bands. Zero is kept separate; the bands do not imply currency.
amount_bins = [-0.01, 0, 10_000, 100_000, 500_000, 1_000_000, 5_000_000, np.inf]
amount_labels = ["0", "(0, 10k]", "(10k, 100k]", "(100k, 500k]", "(500k, 1m]", "(1m, 5m]", ">5m"]
transactions["amount_band"] = pd.cut(
    transactions["amount"], bins=amount_bins, labels=amount_labels, include_lowest=True
)
by_amount = transactions.groupby("amount_band", observed=False).agg(
    transactions=("isFraud", "size"),
    fraud_transactions=("isFraud", "sum"),
    total_value=("amount", "sum"),
)
fraud_amount_by_band = fraud.groupby(
    pd.cut(fraud["amount"], bins=amount_bins, labels=amount_labels, include_lowest=True),
    observed=False,
)["amount"].sum().rename("fraud_value")
by_amount = by_amount.join(fraud_amount_by_band).fillna({"fraud_value": 0})
by_amount["fraud_rate_pct"] = np.where(
    by_amount["transactions"] > 0,
    by_amount["fraud_transactions"] / by_amount["transactions"] * 100,
    0,
)

# One simulated day is 24 hourly steps; this is not a real calendar date.
transactions["simulation_day"] = ((transactions["step"] - 1) // 24 + 1).astype(int)
fraud = transactions.loc[transactions["isFraud"] == 1]
by_day = transactions.groupby("simulation_day").agg(
    transactions=("isFraud", "size"),
    fraud_transactions=("isFraud", "sum"),
    total_value=("amount", "sum"),
)
by_day["fraud_rate_pct"] = by_day["fraud_transactions"] / by_day["transactions"] * 100
fraud_value_by_day = fraud.groupby("simulation_day")["amount"].sum().rename("fraud_value")
by_day = by_day.join(fraud_value_by_day).fillna({"fraud_value": 0})

# Save small summary tables so the figures can be checked and reused.
by_type.to_csv(report_folder / "transaction_type_summary.csv")
by_amount.to_csv(report_folder / "amount_band_summary.csv")
by_day.to_csv(report_folder / "simulation_day_summary.csv")

plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.edgecolor": "#CBD5E1",
    "axes.labelcolor": "#263449",
    "text.color": "#17263C",
    "xtick.color": "#475569",
    "ytick.color": "#475569",
    "font.size": 10,
    "axes.titleweight": "bold",
})
navy = "#17324D"
coral = "#D95F59"
teal = "#2C8C83"
gold = "#D39B32"

# 1. Show how rare the simulator's positive fraud label is.
fig, ax = plt.subplots(figsize=(7, 4.5))
label_counts = transactions["isFraud"].map({0: "Not labeled fraud", 1: "Labeled fraud"}).value_counts()
label_counts = label_counts.reindex(["Not labeled fraud", "Labeled fraud"])
bars = ax.bar(label_counts.index, label_counts.values, color=[navy, coral], width=0.58)
ax.set_yscale("log")
ax.set_ylabel("Transactions (log scale)")
ax.set_title("PaySim fraud labels are highly imbalanced")
for bar, value in zip(bars, label_counts.values):
    ax.text(bar.get_x() + bar.get_width() / 2, value * 1.12, f"{value:,}", ha="center", va="bottom", fontsize=9)
fig.tight_layout()
fig.savefig(chart_folder / "01_fraud_label_balance.png", dpi=180)
plt.close(fig)

# 2. Compare the share of transactions labeled fraud within each transaction type.
rate_data = by_type.sort_values("fraud_rate_pct", ascending=True)
fig, ax = plt.subplots(figsize=(7.5, 4.5))
bars = ax.barh(rate_data.index, rate_data["fraud_rate_pct"], color=coral)
ax.set_xlabel("Fraud-labeled transactions / all transactions (%)")
ax.set_title("Observed fraud-label rate by transaction type")
for bar, value in zip(bars, rate_data["fraud_rate_pct"]):
    ax.text(value + max(rate_data["fraud_rate_pct"].max() * 0.015, 0.01), bar.get_y() + bar.get_height() / 2, f"{value:.3f}%", va="center", fontsize=8)
ax.set_xlim(left=0, right=max(rate_data["fraud_rate_pct"].max() * 1.22, 0.1))
fig.tight_layout()
fig.savefig(chart_folder / "02_fraud_rate_by_type.png", dpi=180)
plt.close(fig)

# 3. Show the number of fraud-labeled transactions by type, alongside the rate table.
count_data = by_type.sort_values("fraud_transactions", ascending=True)
fig, ax = plt.subplots(figsize=(7.5, 4.5))
bars = ax.barh(count_data.index, count_data["fraud_transactions"], color=coral)
ax.set_xlabel("Fraud-labeled transactions")
ax.set_title("Fraud-labeled transaction count by type")
for bar, value in zip(bars, count_data["fraud_transactions"]):
    ax.text(value + max(count_data["fraud_transactions"].max() * 0.015, 1), bar.get_y() + bar.get_height() / 2, f"{value:,}", va="center", fontsize=8)
ax.set_xlim(left=0, right=max(count_data["fraud_transactions"].max() * 1.2, 1))
fig.tight_layout()
fig.savefig(chart_folder / "03_fraud_count_by_type.png", dpi=180)
plt.close(fig)

# 4. Compare value labeled as fraud by transaction type; this is not confirmed net loss.
value_data = by_type.sort_values("fraud_value", ascending=True)
fig, ax = plt.subplots(figsize=(7.5, 4.5))
bars = ax.barh(value_data.index, value_data["fraud_value"], color=gold)
ax.set_xlabel("Fraud-labeled transaction value (dataset units)")
ax.set_title("Fraud-labeled transaction value by type")
for bar, value in zip(bars, value_data["fraud_value"]):
    ax.text(value + max(value_data["fraud_value"].max() * 0.015, 1), bar.get_y() + bar.get_height() / 2, f"{value:,.0f}", va="center", fontsize=8)
ax.set_xlim(left=0, right=max(value_data["fraud_value"].max() * 1.2, 1))
fig.tight_layout()
fig.savefig(chart_folder / "04_fraud_value_by_type.png", dpi=180)
plt.close(fig)

# 5. Compare normal and fraud-labeled amount distributions on log10(amount + 1).
fig, ax = plt.subplots(figsize=(8, 4.8))
for label, color, name in [(0, navy, "Not labeled fraud"), (1, coral, "Labeled fraud")]:
    values = np.log10(transactions.loc[transactions["isFraud"] == label, "amount"] + 1)
    ax.hist(values, bins=55, density=True, histtype="step", linewidth=1.8, color=color, label=name)
ax.set_xlabel("log10(amount + 1), amount in dataset units")
ax.set_ylabel("Share density")
ax.set_title("Transaction amounts are strongly right-skewed")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(chart_folder / "05_amount_distribution_log.png", dpi=180)
plt.close(fig)

# 6. Show the observed fraud-label rate across positive-amount bands.
# Zero-value records are shown separately in the caption because their sample is tiny.
fig, ax = plt.subplots(figsize=(9, 4.8))
rate_by_amount = by_amount.drop(index="0")["fraud_rate_pct"]
positive_amount_counts = by_amount.drop(index="0")["transactions"]
bars = ax.bar(range(len(rate_by_amount)), rate_by_amount.values, color=teal)
ax.set_xticks(range(len(rate_by_amount)), labels=[f"{label}\n(n={int(positive_amount_counts.loc[label]):,})" for label in rate_by_amount.index])
ax.set_xlabel("Amount band (dataset units; n = all transactions in band)")
ax.set_ylabel("Fraud-labeled transactions / all transactions (%)")
ax.set_title("Observed fraud-label rate by positive transaction amount band")
for bar, value in zip(bars, rate_by_amount.values):
    ax.text(bar.get_x() + bar.get_width() / 2, value + max(rate_by_amount.max() * 0.02, 0.01), f"{value:.3f}%", ha="center", va="bottom", fontsize=8)
ax.set_ylim(bottom=0, top=max(rate_by_amount.max() * 1.25, 0.1))
fig.text(0.5, 0.01, "Zero-value group shown separately: 16 transactions, all 16 labeled fraud (small sample).", ha="center", fontsize=8, color="#475569")
fig.tight_layout(rect=[0, 0.04, 1, 1])
fig.savefig(chart_folder / "06_fraud_rate_by_amount_band.png", dpi=180)
plt.close(fig)

# 7. Show all-transaction and fraud-labeled counts by simulated day.
fig, ax_count = plt.subplots(figsize=(9, 4.8))
days = by_day.index.to_numpy()
ax_count.bar(days, by_day["transactions"], color=navy, alpha=0.28, label="All transactions")
ax_count.set_xlabel("Simulation day (derived from hourly step)")
ax_count.set_ylabel("All transactions", color=navy)
ax_fraud = ax_count.twinx()
ax_fraud.plot(days, by_day["fraud_transactions"], color=coral, marker="o", markersize=3, linewidth=1.5, label="Fraud-labeled transactions")
ax_fraud.set_ylabel("Fraud-labeled transactions", color=coral)
ax_count.set_title("Transaction volumes across simulated days")
ax_count.set_xticks(range(int(days.min()), int(days.max()) + 1, 2))
fig.tight_layout()
fig.savefig(chart_folder / "07_simulated_day_volumes.png", dpi=180)
plt.close(fig)

# Derive findings from the computed tables, retaining denominators for context.
top_count_type = by_type["fraud_transactions"].idxmax()
top_rate_type = by_type["fraud_rate_pct"].idxmax()
top_value_type = by_type["fraud_value"].idxmax()
min_sample_bands = by_amount.loc[by_amount["transactions"] >= 1_000]
top_rate_band = min_sample_bands["fraud_rate_pct"].idxmax()
top_count_band = by_amount["fraud_transactions"].idxmax()
top_fraud_day = by_day["fraud_transactions"].idxmax()
highest_rate_day = by_day["fraud_rate_pct"].idxmax()
lowest_volume_day = by_day["transactions"].idxmin()
highest_volume_day = by_day["transactions"].idxmax()

summary = [
    "# Stage 2 — Exploratory analysis",
    "",
    "## Overall metrics",
    "",
    f"- Total transactions: {row_count:,}",
    f"- Transactions labeled fraud by PaySim: {fraud_count:,}",
    f"- Fraud-label rate: {fraud_rate:.4f}%",
    f"- Total transaction value: {total_value:,.2f} dataset units",
    f"- Fraud-labeled transaction value: {fraud_value:,.2f} dataset units",
    f"- Fraud-labeled value / total transaction value: {fraud_value_share:.4f}%",
    "",
    "**Interpretation:** fraud-labeled value is the sum of amounts on rows where `isFraud = 1`. It is an exposure proxy in the simulated data, not confirmed loss, unrecovered funds, or chargeback value.",
    "",
    "## Computed observations",
    "",
    f"- `{top_count_type}` has the largest number of fraud-labeled transactions: {int(by_type.loc[top_count_type, 'fraud_transactions']):,} of {int(by_type.loc[top_count_type, 'transactions']):,} transactions ({by_type.loc[top_count_type, 'fraud_rate_pct']:.4f}% label rate).",
    f"- `{top_rate_type}` has the highest observed label rate by type: {by_type.loc[top_rate_type, 'fraud_rate_pct']:.4f}% ({int(by_type.loc[top_rate_type, 'fraud_transactions']):,} of {int(by_type.loc[top_rate_type, 'transactions']):,}).",
    f"- `{top_value_type}` has the largest fraud-labeled transaction value: {by_type.loc[top_value_type, 'fraud_value']:,.2f} dataset units.",
    f"- Amount band `{top_rate_band}` has the highest label rate among bands with at least 1,000 transactions: {by_amount.loc[top_rate_band, 'fraud_rate_pct']:.4f}% ({int(by_amount.loc[top_rate_band, 'fraud_transactions']):,} of {int(by_amount.loc[top_rate_band, 'transactions']):,}).",
    f"- Amount band `{top_count_band}` has the largest fraud-labeled count: {int(by_amount.loc[top_count_band, 'fraud_transactions']):,}.",
    f"- Simulation day {int(top_fraud_day)} has the largest fraud-labeled count ({int(by_day.loc[top_fraud_day, 'fraud_transactions']):,}).",
    f"- Daily transaction volume ranges from {int(by_day.loc[lowest_volume_day, 'transactions']):,} on day {int(lowest_volume_day)} to {int(by_day.loc[highest_volume_day, 'transactions']):,} on day {int(highest_volume_day)}. Day {int(highest_rate_day)} has a raw label rate of {by_day.loc[highest_rate_day, 'fraud_rate_pct']:.4f}% from {int(by_day.loc[highest_rate_day, 'transactions']):,} transactions; treat that small denominator cautiously.",
    f"- The zero-value band contains {int(by_amount.loc['0', 'transactions']):,} transactions, of which {int(by_amount.loc['0', 'fraud_transactions']):,} carry the fraud label. This is too small a group to generalize from, so the records remain separate from the positive-amount chart.",
    "",
    "## Business interpretation and limitations",
    "",
    "- A transaction-type rate is the share of that type's transactions carrying the simulator's fraud label. Counts and rates answer different questions, so report both with their denominators.",
    "- Amount bands help compare observed labels across value ranges; the band rates are descriptive and do not establish causal risk or a production decision rule.",
    "- The dataset's `step` is simulated hourly time. The trend is by simulated day, not an actual calendar-month series. Daily transaction volume is uneven, so rates should always be read with their denominators.",
    "- PaySim is synthetic mobile-money data, not Dodo Payments data. Fraud labels and value totals are simulation outputs, not real-world adjudications or losses.",
    "",
    "## Figures",
    "",
]
for image_name in [
    "01_fraud_label_balance.png",
    "02_fraud_rate_by_type.png",
    "03_fraud_count_by_type.png",
    "04_fraud_value_by_type.png",
    "05_amount_distribution_log.png",
    "06_fraud_rate_by_amount_band.png",
    "07_simulated_day_volumes.png",
]:
    summary.append(f"- `reports/charts/{image_name}`")
summary.append("")
(report_folder / "eda_summary.md").write_text("\n".join(summary), encoding="utf-8")

print(f"Total transactions: {row_count:,}")
print(f"Fraud-labeled transactions: {fraud_count:,} ({fraud_rate:.4f}%)")
print(f"Total transaction value: {total_value:,.2f} dataset units")
print(f"Fraud-labeled transaction value: {fraud_value:,.2f} dataset units")
print("\nFraud summary by transaction type:")
print(by_type[["transactions", "fraud_transactions", "fraud_rate_pct", "fraud_value"]].to_string(float_format=lambda value: f"{value:,.4f}"))
print(f"\nEDA summary: {report_folder / 'eda_summary.md'}")
print(f"Charts: {chart_folder}")
