# Business findings and recommendations

These recommendations describe the PaySim simulation only. They do not describe Dodo Payments or a live payment operation.

## Findings from the loaded file

1. **Fraud labels are rare.** 8,213 of 6,362,620 rows carry `isFraud = 1`, a 0.1291% label rate. A dashboard should show counts and rates together because the rate has a small numerator.
2. **The labels occur in two transaction types.** `CASH_OUT` contains 4,116 labeled rows and has a 0.1840% label rate. `TRANSFER` contains 4,097 and has the higher rate, 0.7688%. The absence of labels in other types is a property of this simulation, not proof those types are safe in another payment system.
3. **Fraud-labeled value is not confirmed loss.** The sum of `amount` on labeled rows is 12,056,415,427.84 dataset units. The file has no recovery, reversal, dispute, or chargeback outcome to calculate net loss.
4. **Observed label rate rises across the larger positive amount bands.** The `>5m` band has 744 labeled transactions among 11,515 rows (6.4611%). The `(100k, 500k]` band has the most labeled transactions (2,642), showing why a rate and a case count answer different questions. Amounts are in dataset units, with no currency symbol asserted.
5. **The zero-amount group is tiny.** All 16 zero-value rows carry the fraud label. Retain this as a data pattern to investigate, but do not generalize from 16 observations or make it a stand-alone rule.
6. **The time index has uneven daily volumes.** The smallest simulated day has 272 rows and all are labeled fraud; that 100% rate is driven by a small denominator and is not a stable calendar trend. Use simulated-day labels and show volumes alongside rates.
7. **The simple risk tiers are broad.** The High Risk tier has 63,622 rows (about 1% of the file) and a 3.0948% label rate. Medium plus High contains about 43.5% of rows and all simulator fraud labels. This is a descriptive score, not an operationally calibrated queue.

## Recommendations for a monitoring discussion

1. **Prioritize `TRANSFER` and `CASH_OUT` for deeper review in this portfolio analysis.** Compare their fraud-label rates, case counts, and value totals; do not automatically decline every transaction of those types.
2. **Combine amount with transaction context.** The high-value bands have higher observed label rates, but the medium-value band contains the largest number of labeled cases. A threshold-only rule can miss volume outside the top band.
3. **Show denominators and value labels.** Report counts next to rates, and call the fraud amount measure “fraud-labeled transaction value” or “simulated exposure,” not loss.
4. **Treat small samples and low-volume days carefully.** Keep the 16 zero-value cases visible as an anomaly and avoid using thin daily slices to set action thresholds.
5. **Calibrate before operational use.** A real payment team would need reviewed outcomes, customer and merchant context, the cost of missed fraud, review capacity, and false-positive impact before setting blocking or manual-review rules. PaySim does not provide those inputs.
