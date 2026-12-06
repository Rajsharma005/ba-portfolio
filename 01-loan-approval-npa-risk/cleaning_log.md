# Cleaning Log — Project 01 (L&T Vehicle Loan Early-Default)

Every decision, with the reason. Counts come from `data/profile.json`.

| # | Day | Decision | Reason | Status |
|---|---|---|---|---|
| 1 | 1 | Use `train.csv` (2,33,154 rows) for modelling **and** evaluation. Use an **out-of-time** split: train on Aug–Sep 2018 (1,34,790 rows), test on Oct 2018 (98,364 rows). | `test.csv` (1,12,392 rows) has no `loan_default`. A time-based split is closer to real deployment than a random split. Default % differs by month (21.57 / 19.19 / 23.51%), so the split is a realistic stress test. | Decided |
| 2 | 1 | Drop `UniqueID` and `MobileNo_Avl_Flag`. | `UniqueID` is unique (0 duplicate rows, 0 overlap with test). `MobileNo_Avl_Flag` is constant (always 1). Neither carries signal. | Decided |
| 3 | 1 | Fix `Date.of.Birth` years: when the parsed DOB falls after the disbursal date, subtract 100 years. Then derive `age_at_disbursal`. | The 2-digit year is parsed as 20yy for 19,866 rows (8.52%), which puts birth after disbursal. After the fix, ages range 18.0–69.13 with 0 rows under 18, which is plausible. | Decided |
| 4 | 1 | Treat `PERFORM_CNS.SCORE = 0` as **"no bureau history"**, not as a low score: add a `has_bureau_score` flag and keep the band from `PERFORM_CNS.SCORE.DESCRIPTION`. | 0 appears in exactly the 1,16,950 rows (50.16%) labelled "No Bureau History Available". A model reading 0 as "worse than 300" would be wrong. | Decided — validate in EDA |
| 5 | 1 | Parse `AVERAGE.ACCT.AGE` and `CREDIT.HISTORY.LENGTH` ("1yrs 11mon") into months. | Stored as text. All rows parse (0 failures). | Decided |
| 6 | 1 | Keep `Employment.Type` missing (7,661 rows, 3.29%) as its own category "Missing". | It is the only missing column, and missingness may itself carry signal. EDA will check this. | Proposed — confirm in EDA |
| 7 | 1 | Keep negative `PRI.CURRENT.BALANCE` (448 rows) and `SEC.CURRENT.BALANCE` (61 rows) and add a flag. Do not drop them. | Negative balances can mean overpayment or credit balance. The counts are small, and dropping rows would bias the sample. | Proposed — check in EDA |
| 8 | 1 | Do **not** use `Employee_code_ID` (3,270 values), `Current_pincode_ID` (6,698) or age as approval drivers. Report them for monitoring and fairness only. | The employee code is a process attribute, not a customer trait. Pincode is a geo-redlining risk. Age is fairness-sensitive. | Decided |
| 9 | 1 | `branch_id` (82), `supplier_id` (2,953), `State_ID` (22), `manufacturer_id` (11): use for segment analysis. If used in the model, apply target/frequency encoding fitted **inside training folds only**. | High-cardinality IDs overfit and leak target information if encoded on the full data. | Decided |
| 10 | 1 | No currency conversion. ₹ is an explicit assumption in every money figure. | The source dictionary does not state units. | Decided |
