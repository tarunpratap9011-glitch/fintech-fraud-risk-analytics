# Fintech Fraud Risk Analytics Dashboard

A portfolio project using PaySim, a synthetic mobile-money simulator dataset, to examine transaction patterns, simulator fraud labels, and transparent rule-based risk categories. The project uses Python (Pandas, NumPy, Matplotlib), Excel for basic inspection, and Power BI.

> **Data caveat:** PaySim is simulated data. It is not Dodo Payments data, does not represent a real payment processor, and its fraud-labeled amounts are not confirmed financial losses.

## Project status

- Data quality review and cleaning: complete. All 6,362,620 rows were retained; no missing values, exact duplicate rows, or negative amounts were found.
- Exploratory analysis: complete. Seven charts and summary tables are in `reports/`.
- Rule-based risk categories: complete. The two-rule score is transparent but not a validated prediction model.
- Power BI: complete. The saved report is `powerbi/fintech_fraud_risk_analytics.pbix` and contains three report pages.
- Documentation: complete. See `docs/` and `powerbi/README.md`.

## Dashboard pages

### Overview

A transaction type slicer, simulator fraud-label counts by type, and fraud-label counts by simulated day. PaySim's `step` field represents simulated hours; the day grouping is not a calendar or monthly trend.

![Overview page](screenshots/page-1-overview.jpg)

### Risk Analysis

Shows total transaction value grouped by the transparent risk category. This is category exposure in dataset units, not fraud loss or a prediction score.

![Risk Analysis page](screenshots/page-2-risk-analysis.jpg)

### Business Insights

Shows simulator fraud-label counts across amount bands. The amount bands are sorted from smallest to largest.

![Business Insights page](screenshots/page-3-business-insights.jpg)

The report's `isFraud` visuals count simulator labels. The DAX examples in `powerbi/measures.dax` are optional measures for extending the report with KPI cards and additional visuals.

## Findings from this dataset

- 8,213 of 6,362,620 transactions carry the PaySim fraud label (0.1291%).
- Fraud labels appear on `CASH_OUT` and `TRANSFER` rows only. `TRANSFER` has the higher label rate; `CASH_OUT` has the higher number of labeled rows.
- Fraud-labeled transaction value totals 12,056,415,427.84 dataset units. This is not confirmed net loss.
- The score adds one point for `TRANSFER` or `CASH_OUT`, and one point when amount is at or above the dataset's 99th percentile (1,615,979.47 units). Scores map to Low, Medium, or High Risk.
- High Risk contains 63,622 rows, including 1,969 fraud labels (3.0948%). Medium and High together include all 8,213 labels, but also 43.5% of the dataset. This is a retrospective description of simulator labels, not calibrated predictive performance or a production review queue.

Full denominators, charts, and limitations are in `reports/eda_summary.md` and `reports/risk_scoring_summary.md`.

## Project structure

- `data/raw/` — original PaySim CSV
- `data/processed/` — cleaned, risk-scored, and Power BI-ready CSV exports
- `python/` — data inspection, cleaning, EDA, risk rules, and Power BI export scripts
- `reports/` — computed findings, summary tables, and seven Python charts
- `powerbi/` — saved PBIX, dashboard guide, and optional DAX measures
- `screenshots/` — screenshots of all three Power BI pages
- `docs/` — data dictionary, quality review, Excel guide, recommendations, resume summary, pitch, and interview prep

## Run the Python workflow

The raw CSV should be present at `data/raw/PS_20174392719_1491204439457_log.csv`. From the project folder, create a virtual environment and run the scripts in order:

```powershell
python -m venv .venv
.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt
.\\.venv\\Scripts\\python.exe .\\python\\01_load_and_inspect.py
.\\.venv\\Scripts\\python.exe .\\python\\02_clean_data.py
.\\.venv\\Scripts\\python.exe .\\python\\03_exploratory_analysis.py
.\\.venv\\Scripts\\python.exe .\\python\\04_rule_based_risk.py
.\\.venv\\Scripts\\python.exe .\\python\\05_prepare_powerbi_data.py
```

The Power BI-ready source is `data/processed/transactions_powerbi.csv`. It contains 6,362,620 rows and only the 11 fields used in the report. Account identifiers and balance fields are excluded.

## Data source and learning materials

The dataset is [Synthetic Financial Datasets For Fraud Detection on Kaggle](https://www.kaggle.com/datasets/ealaxi/paysim1), created by Edgar Lopez-Rojas and published under CC BY-SA 4.0. If you need to recreate the local copy, download the CSV from Kaggle and place it in `data/raw/`.

- [Data dictionary](docs/data_dictionary.md)
- [Data quality report](docs/data_quality_report.md)
- [Excel inspection guide](docs/excel_inspection.md)
- [Business recommendations](docs/business_recommendations.md)
- [Resume project summary](docs/resume_project.md)
- [Two-minute project pitch](docs/project_pitch.md)
- [Interview questions and answers](docs/interview_prep.md)
- [Power BI instructions](powerbi/README.md)



## GitHub data policy

The raw PaySim download, generated CSV exports, and local \`.venv\` are excluded from Git by \`.gitignore\`. The PBIX includes its imported model so the report can be reviewed without committing the CSVs. To refresh or rebuild the report after cloning, download the CSV from Kaggle, put it in \`data/raw/\`, run the five scripts above, and use \`data/processed/transactions_powerbi.csv\` as the Power BI source.
