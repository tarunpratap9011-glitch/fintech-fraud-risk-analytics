# Stage 3 — Explainable rule-based risk categories

## Rules

1. Add 1 point when `type` is `TRANSFER` or `CASH_OUT`.
2. Add 1 point when `amount` is at least the cleaned dataset's 99th percentile: 1,615,979.47 dataset units.
3. Map score 0 to Low Risk, score 1 to Medium Risk, and score 2 to High Risk.

The score uses transaction type and amount only. Neither `isFraud` nor `isFlaggedFraud` is an input. The `isFraud` label is used below only for descriptive comparison after categories have been assigned.

## Category results

| Category | Transactions | Fraud-labeled rows | Label rate | Share of all fraud labels |
| --- | ---: | ---: | ---: | ---: |
| Low Risk | 3,592,206 | 0 | 0.0000% | 0.00% |
| Medium Risk | 2,706,792 | 6,244 | 0.2307% | 76.03% |
| High Risk | 63,622 | 1,969 | 3.0948% | 23.97% |

High Risk contains 63,622 rows. Medium and High together contain 2,770,414 rows and 8,213 of the 8,213 simulator-labeled fraud rows (100.00%).

## Important interpretation

This is a transparent triage heuristic for a portfolio exercise, not a trained or validated fraud prediction model. It does not estimate the probability that a transaction is fraudulent, and its category rates are descriptive comparisons against PaySim's simulated labels. A real payment operation would calibrate thresholds on its own reviewed outcomes and monitor false positives, missed fraud, customer impact, and changing behavior before using rules operationally.

The enriched CSV for Power BI is `data/processed/transactions_risk_scored.csv`. It adds `risk_score`, `risk_category`, and `risk_reason` to the cleaned source fields.
