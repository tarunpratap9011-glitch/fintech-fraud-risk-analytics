# Excel inspection guide

The raw PaySim file has 6,362,620 rows, which is more than Excel's worksheet row limit. Do not try to load the entire CSV into a sheet grid. Use Power Query and the Data Model for a full-file pivot, or open a small sample for visual inspection.

## Load the full file through Power Query

1. Open Excel and choose **Blank workbook**.
2. Select **Data** > **Get Data** > **From File** > **From Text/CSV**.
3. Choose `data/processed/transactions_clean.csv`.
4. In the preview, select **Transform Data**.
5. Check the column names and types, then choose **Home** > **Close & Load To…**.
6. Choose **Only Create Connection** and tick **Add this data to the Data Model**. Select **OK**.
7. Choose **Insert** > **PivotTable** > **From Data Model**.
8. For a basic pivot, drag `type` to Rows, `isFraud` to Columns, and `amount` to Values. In Value Field Settings, use **Sum** for amount. Add a second pivot using `type` in Rows and `isFraud` in Values (set it to **Sum** to count fraud labels).

Do not call `SUM(isFraud)` a fraud rate; it is only the count of rows labeled fraud. Divide by the total transaction count for each type to get a rate.

## Inspect a small sample in a worksheet

Use **Data** > **From Text/CSV**, choose the raw file, then use the preview or Power Query to inspect a small sample before loading to a worksheet. Avoid loading all 6.36 million records into the grid.

## Business relevance

A pivot lets you compare fraud-labeled count and transaction amount by type. Always display the transaction count next to any rate, especially when a category has few rows. PaySim's labels come from the simulator and do not represent actual Dodo Payments case decisions.
