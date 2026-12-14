# Two-minute project explanation

“I built a beginner-friendly Fintech Fraud Risk Analytics project to practice the kind of transaction analysis a risk analyst might explain to a business team. I used PaySim, a public **simulated mobile-money dataset**. It is not Dodo Payments data, and its fraud label comes from the simulator rather than a real case investigation.

I loaded and checked 6.36 million rows in Pandas. There were no missing cells, exact duplicate rows, or negative transaction amounts, so I retained all records. I kept the zero-value and very large transactions for analysis instead of deleting them as outliers.

The dataset contains 8,213 rows labeled fraud, or 0.1291%. In this file, those labels appear in `CASH_OUT` and `TRANSFER`. Transfers have the higher fraud-label rate, while cash-outs have the larger count. The sum of the amounts on fraud-labeled rows is about 12.06 billion dataset units, which I describe as simulated exposure, not actual loss.

For a transparent screening exercise, I added one point for a `TRANSFER` or `CASH_OUT` and one point for an amount at or above the dataset’s 99th percentile. A score of zero is Low Risk, one is Medium Risk, and two is High Risk. I did not use `isFraud` or `isFlaggedFraud` to assign the score. This is not a trained or validated prediction model; the categories need calibration against reviewed cases and an operations team’s capacity before anyone could use them to make payment decisions.

The dashboard is organized around an overview, transaction-risk analysis, and business insights. A key design decision is to show simulated days rather than invent calendar dates, and to display counts with rates so small denominators are visible. My next step in a real payment setting would be to validate monitoring rules on the company’s own reviewed outcomes and measure the tradeoff between missed fraud and unnecessary review.”
