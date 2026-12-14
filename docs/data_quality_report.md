# Stage 1 — Data quality and cleaning report

## Input and output

- Input file: `PS_20174392719_1491204439457_log.csv`
- Rows before cleaning: 6,362,620
- Rows after cleaning: 6,362,620
- Rows removed: 0
- Exact duplicate rows found: 0
- Missing cells found: 0

## Missing values by column

| Column | Missing values |
| --- | ---: |
| `step` | 0 |
| `type` | 0 |
| `amount` | 0 |
| `nameOrig` | 0 |
| `oldbalanceOrg` | 0 |
| `newbalanceOrig` | 0 |
| `nameDest` | 0 |
| `oldbalanceDest` | 0 |
| `newbalanceDest` | 0 |
| `isFraud` | 0 |
| `isFlaggedFraud` | 0 |

## Amount checks

- Minimum: 0.00
- Maximum: 92,445,516.64
- Zero-value rows retained: 16
- Negative or non-finite rows found: 0

| Percentile | Amount |
| ---: | ---: |
| 50th | 74,871.94 |
| 95th | 518,634.20 |
| 99th | 1,615,979.47 |
| 99.9th | 8,956,797.68 |
| 100th | 92,445,516.64 |

## Cleaning decisions

- The binary labels were checked and contained only 0 and 1.
- Missing records, exact duplicate records, and negative/non-finite amounts are removed by the script if present.
- Zero amounts and unusually high finite amounts are retained. An unusual value is not automatically an error or fraud.
- No currency symbol is assigned because the public dataset documentation does not establish a reporting currency for this file.
- The cleaned export retains the source's 11 columns; no fraud labels are used to alter transaction records.

## Data types

```text
step                int64
type                  str
amount            float64
nameOrig              str
oldbalanceOrg     float64
newbalanceOrig    float64
nameDest              str
oldbalanceDest    float64
newbalanceDest    float64
isFraud             int64
isFlaggedFraud      int64
```
