# PaySim data dictionary

PaySim is a **simulated mobile-money dataset**. The simulator was informed by aggregated patterns from a real mobile-money service and injects simulated malicious behavior; this public Kaggle file is not actual Dodo Payments data or a dump of real customer transactions. See the [Kaggle dataset page](https://www.kaggle.com/datasets/ealaxi/paysim1) and the [PaySim simulator paper](https://www.msc-les.org/proceedings/emss/emss2016/emss2016_249.html).

The canonical file is reported as 6,362,620 transaction rows and 11 columns. We will verify the downloaded file's exact dimensions locally before reporting findings.

| Column | Meaning | Initial handling / importance |
| --- | --- | --- |
| `step` | Simulated time index; one step represents one hour. | Useful for time patterns. It is not a real calendar timestamp, so charts should use simulation hour/day rather than imply actual calendar months. |
| `type` | Transaction category: `CASH_IN`, `CASH_OUT`, `DEBIT`, `PAYMENT`, or `TRANSFER`. | Key comparison dimension for transaction and fraud rates. |
| `amount` | Transaction value in the simulator's units. | Key for value exposure and amount distribution. Do not assign an INR or other currency symbol without a source confirming it. |
| `nameOrig` | Identifier for the originating account. | Useful for account-level patterns; identifier is not a person's name. Usually excluded from aggregated dashboard visuals. |
| `oldbalanceOrg` | Origin account balance before the transaction. | Balance consistency and transaction context. |
| `newbalanceOrig` | Origin account balance after the transaction. | Balance consistency and transaction context. |
| `nameDest` | Identifier for the destination account. | Useful for aggregated patterns; identifier is not a person's name. Usually excluded from dashboard visuals. |
| `oldbalanceDest` | Destination account balance before the transaction. | Balance context; inspect unusual or zero balances carefully. |
| `newbalanceDest` | Destination account balance after the transaction. | Balance context; inspect consistency with transaction amount and destination type. |
| `isFraud` | Simulator-provided label: `1` means the transaction is marked fraudulent in the simulation; `0` means it is not. | The dataset's reference label, not a real-world investigation outcome and not a live input to a rule-based risk score. |
| `isFlaggedFraud` | A separate flag produced by a simulator rule. | Treat as a supplied baseline flag, not as equivalent to `isFraud` or as independent proof of fraud. |

## Why these fields matter for payment-risk analysis

Real fraud-monitoring workflows often examine transaction type, amount, timing, account behavior, and money movement. PaySim lets us practice those questions with public data. It does not include the full context a payment company may use, such as actual merchant, card, device, IP, customer-history, or case-review data. Its patterns and calculated risk categories must not be presented as validated controls for a live payment processor.
