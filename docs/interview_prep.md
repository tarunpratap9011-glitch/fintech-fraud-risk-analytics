# Interview practice: project questions and answers

## 1. What problem does this project address?
It explores how to summarize simulated payment transactions, identify patterns associated with simulator fraud labels, and make a small review score understandable to a business audience.

## 2. Why did you choose PaySim?
It is a public, large, labeled dataset for mobile-money fraud analysis. It lets me practice data cleaning, analysis, and dashboarding without using private customer records.

## 3. Is this Dodo Payments transaction data?
No. It is a simulated mobile-money dataset. I would not present its findings as Dodo Payments behavior or as evidence of a live processor's fraud patterns.

## 4. What does `isFraud` mean?
It is PaySim's simulator-provided label: 1 means the simulator marks the transaction as fraudulent and 0 means it does not. It is not the result of a real-world investigation or chargeback review.

## 5. How is `isFlaggedFraud` different?
It is a separate simulator rule flag. It is not equivalent to `isFraud`, and I did not use either label as input to my rule-based score.

## 6. What was the fraud rate?
8,213 of 6,362,620 transactions carried the fraud label, which is 0.1291%. The low base rate is why I report counts and rates together.

## 7. How did you calculate fraud rate?
I divided the number of rows with `isFraud = 1` by all rows in the relevant group, then multiplied by 100. For a transaction-type rate, the denominator is all transactions of that type.

## 8. What did you find by transaction type?
In this file, fraud labels occurred in `CASH_OUT` and `TRANSFER`. `TRANSFER` had the higher conditional rate (0.7688%); `CASH_OUT` had the higher count (4,116 vs. 4,097). This pattern is specific to PaySim.

## 9. What did you do with high transaction amounts?
I inspected percentiles and plotted a log-transformed distribution because values are strongly right-skewed. I retained large finite values; an outlier is not automatically an error or fraud.

## 10. What is the largest amount insight?
The `>5m` band has a 6.4611% simulator label rate (744 of 11,515), while `(100k, 500k]` has the most labeled cases (2,642). Rates and counts reveal different operational questions.

## 11. Does fraud-labeled value equal financial loss?
No. It is the sum of transaction amounts on rows labeled fraud. The file does not report reversals, recoveries, disputes, or net loss.

## 12. How did you handle data quality?
The file had no missing cells, exact duplicate rows, or negative amounts. Both label columns contained only 0 and 1. I retained all 6,362,620 rows.

## 13. Why keep zero amounts?
There were 16; all carried the simulator fraud label. Sixteen is too small to establish a general pattern, so I kept them visible as an anomaly rather than deleting them or turning them into a decisive rule.

## 14. How does your risk score work?
It adds one point for `TRANSFER`/`CASH_OUT` and one for an amount at or above the dataset's 99th percentile. Score 0 is Low Risk, 1 is Medium Risk, and 2 is High Risk.

## 15. Is this a fraud prediction model?
No. It is a transparent rule-based screening heuristic. It does not estimate probability and has not been calibrated or validated as an operational control.

## 16. Why use the 99th percentile?
It gives a simple data-derived definition of high amount without choosing an arbitrary currency threshold. The resulting threshold is specific to this dataset and would need recalibration on real company data.

## 17. Why not use machine learning?
The project brief asked for a simple, explainable portfolio project. A clear data-quality workflow, descriptive analysis, and auditable rules are easier to explain and appropriate for the available context.

## 18. How do you interpret `step`?
It is a simulated hourly index, not a real date or verified clock time. I converted it to simulated day for visualization and did not claim real calendar-month trends.

## 19. Would you block High Risk transactions?
No. The score is not validated. In this sample, High Risk has 63,622 rows and a 3.0948% label rate; Medium plus High covers about 43.5% of all rows. A real policy needs measured review capacity, false-positive cost, and reviewed outcomes.

## 20. What are the main limitations?
PaySim is synthetic, includes no real merchant/card/device/IP context or investigation outcomes, and its labels and balance behavior come from a simulator. The data covers simulated time, not actual calendar months. Findings cannot be generalized to Dodo Payments or another processor without validation.
