# Stage 2 — Exploratory analysis

## Overall metrics

- Total transactions: 6,362,620
- Transactions labeled fraud by PaySim: 8,213
- Fraud-label rate: 0.1291%
- Total transaction value: 1,144,392,944,759.77 dataset units
- Fraud-labeled transaction value: 12,056,415,427.84 dataset units
- Fraud-labeled value / total transaction value: 1.0535%

**Interpretation:** fraud-labeled value is the sum of amounts on rows where `isFraud = 1`. It is an exposure proxy in the simulated data, not confirmed loss, unrecovered funds, or chargeback value.

## Computed observations

- `CASH_OUT` has the largest number of fraud-labeled transactions: 4,116 of 2,237,500 transactions (0.1840% label rate).
- `TRANSFER` has the highest observed label rate by type: 0.7688% (4,097 of 532,909).
- `TRANSFER` has the largest fraud-labeled transaction value: 6,067,213,184.01 dataset units.
- Amount band `>5m` has the highest label rate among bands with at least 1,000 transactions: 6.4611% (744 of 11,515).
- Amount band `(100k, 500k]` has the largest fraud-labeled count: 2,642.
- Simulation day 17 has the largest fraud-labeled count (320).
- Daily transaction volume ranges from 272 on day 31 to 574,255 on day 1. Day 31 has a raw label rate of 100.0000% from 272 transactions; treat that small denominator cautiously.
- The zero-value band contains 16 transactions, of which 16 carry the fraud label. This is too small a group to generalize from, so the records remain separate from the positive-amount chart.

## Business interpretation and limitations

- A transaction-type rate is the share of that type's transactions carrying the simulator's fraud label. Counts and rates answer different questions, so report both with their denominators.
- Amount bands help compare observed labels across value ranges; the band rates are descriptive and do not establish causal risk or a production decision rule.
- The dataset's `step` is simulated hourly time. The trend is by simulated day, not an actual calendar-month series. Daily transaction volume is uneven, so rates should always be read with their denominators.
- PaySim is synthetic mobile-money data, not Dodo Payments data. Fraud labels and value totals are simulation outputs, not real-world adjudications or losses.

## Figures

- `reports/charts/01_fraud_label_balance.png`
- `reports/charts/02_fraud_rate_by_type.png`
- `reports/charts/03_fraud_count_by_type.png`
- `reports/charts/04_fraud_value_by_type.png`
- `reports/charts/05_amount_distribution_log.png`
- `reports/charts/06_fraud_rate_by_amount_band.png`
- `reports/charts/07_simulated_day_volumes.png`
