# Power BI report and build guide

The finished report is saved as `fintech_fraud_risk_analytics.pbix` in this folder. It uses a single imported table from `data/processed/transactions_powerbi.csv`. No relationships or Power Query transformations are required for the supplied export.

## Open the finished report

1. Open `fintech_fraud_risk_analytics.pbix` in Power BI Desktop.
2. If Power BI asks to refresh the source, keep the CSV at `data/processed/transactions_powerbi.csv` relative to this project folder, or update the file path in **Transform data** > **Data source settings**.
3. Use the three tabs at the bottom of the report.

The pages and visuals in the saved PBIX are:

| Page | Included visuals | How to interpret them |
| --- | --- | --- |
| Overview | Transaction type slicer; simulator fraud-label count by transaction type; simulator fraud-label count by simulated day | `SUM(isFraud)` counts PaySim labels. Simulated day is derived from hourly `step`, not a calendar date. |
| Risk Analysis | Sum of transaction `amount` by `risk_category` | Category-level transaction value exposure in dataset units; not confirmed fraud loss. |
| Business Insights | Sum of `isFraud` by `amount_band` | Simulator fraud-label counts across value bands; the bands are ordered by `amount_band_sort`. |

The PBIX currently uses implicit aggregations for these visuals. `measures.dax` contains optional measures for adding KPI cards and extending the report.

## Data fields

The query/table is named `transactions_powerbi` and has 11 fields:

- `step`: simulated hour, 1–743
- `simulation_day`: `(step - 1) // 24 + 1`; simulated day index, not a date
- `type`: transaction type
- `amount`: transaction amount in PaySim dataset units; the dataset does not specify a currency
- `amount_band`: amount group, with zero separated
- `amount_band_sort`: numeric display order for the amount groups
- `isFraud`: simulator fraud label; used only to describe the data
- `isFlaggedFraud`: PaySim simulator flag; not used by the risk score
- `risk_score`: 0–2 points from the two configured rules
- `risk_category`: Low Risk, Medium Risk, or High Risk
- `risk_reason`: human-readable explanation of the triggered rule

## Rebuild the report from the supplied CSV

1. Open Power BI Desktop and choose **Blank report**.
2. Select **Home** > **Get data** > **Text/CSV**.
3. Choose `data/processed/transactions_powerbi.csv`, then select **Load**. The export is already report-ready, so you do not need to recreate the derived columns in Power Query.
4. In the Data pane, confirm the imported table is `transactions_powerbi`. If it has a different name, replace that name in the DAX formulas before adding them.
5. Use the page recipes below to recreate the visuals.

Do not import the raw PaySim CSV for this report. Use the smaller Power BI-ready export, which excludes account identifiers and balance fields.

## Optional DAX measures

Select the `transactions_powerbi` table, choose **New measure**, and copy expressions from [`measures.dax`](measures.dax). They can be used to add KPI cards for total transactions, fraud labels, fraud-label rate, and value exposure.

Format rate measures as percentages with two decimal places. Format amounts as decimal values with thousands separators and no currency symbol. These measures filter on the simulator's `isFraud` label and should be described as label counts or labeled-value exposure.

## Page recipes

### Page 1 — Overview

The saved report contains a type slicer and two charts:

- Clustered column chart: `type` on the X-axis and Sum of `isFraud` on the Y-axis.
- Line chart: `simulation_day` on the X-axis and Sum of `isFraud` on the Y-axis.
- Slicer: `type`.

For a fuller portfolio page, add cards from the optional measures: Total Transactions, Fraudulent Transactions, Fraud Rate, Total Transaction Value, and Fraud-Labeled Transaction Value.

### Page 2 — Risk Analysis

The saved report contains a column chart with `risk_category` on the X-axis and Sum of `amount` on the Y-axis. It compares transaction value grouped by the transparent rule categories. It does not show predicted fraud probability.

Optional additions: a count chart by risk category, a risk-score distribution, and a table with `type`, `risk_category`, `risk_score`, and `risk_reason`.

### Page 3 — Business Insights

The saved report contains a column chart with `amount_band` on the X-axis and Sum of `isFraud` on the Y-axis. The Y-axis is a count of simulator fraud labels, not money.

Optional additions: add a `type` slicer, a fraud-label count by simulated day, and text boxes for the findings and recommendations in `../docs/business_recommendations.md`.

## Sort amount bands

The model includes a numeric `amount_band_sort` column. To set or verify the order:

1. In Data view, select `amount_band` in the `transactions_powerbi` table.
2. On **Column tools**, select **Sort by column** > `amount_band_sort`.
3. In the report visual, use **More options** > **Sort by** > `amount_band` > **Sort ascending**.

The intended order is Zero, (0, 10k], (10k, 100k], (100k, 500k], (500k, 1m], (1m, 5m], and >5m.

## Formatting and interaction guidance

- Use a 16:9 canvas and keep titles explicit about simulator labels and transaction value.
- Use `simulation_day` for time trends and label it as simulated time.
- Avoid currency symbols because PaySim's amount field has no stated currency.
- Use the slicer and chart selections to filter or cross-highlight the other visuals.
- Call value totals exposure, not loss, and call `isFraud` a simulator label.
- The risk score is an explainable portfolio heuristic, not a validated fraud model or an automatic-decline rule.


## GitHub copy and data refresh

The published PBIX contains the imported Power BI model, so its visuals are available when the file is opened. The raw dataset, generated CSV exports, and local Python environment are excluded from Git. To refresh the report, download the PaySim CSV from the README's Kaggle link, place it in \`data/raw/\`, run the project scripts in order, and point Power BI to \`data/processed/transactions_powerbi.csv\`.
