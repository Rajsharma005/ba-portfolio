<!-- risk-scorer eval set. Copied from 01-loan-approval-npa-risk (L&T, 233,154 rows) on 2026-12-07. Answers verified by code. -->
# Golden Tests — Project 01 (L&T Vehicle Loan Early-Default)

Verified findings with exact answers. Source: `data/raw/train.csv` (2,33,154 rows, Kaggle `mamtadhaker/lt-vehicle-loan-default-prediction`). Re-compute with `notebooks/01_data_profile.py` and `notebooks/03_eda.ipynb`.

| # | Question | Exact answer |
|---|---|---|
| 1 | Overall first-EMI default rate (`loan_default == 1`)? | 50,611 of 2,33,154 = **21.71%** |
| 2 | How many rows have `PERFORM_CNS.SCORE == 0`, and what is their default rate? | **1,16,950** rows (50.16%), all labelled "No Bureau History Available"; default **23.13%** |
| 3 | Default rate for LTV ≤ 60 vs LTV in (85, 90]? | **13.90%** (n=26,089) vs **26.00%** (n=35,023) |
| 4 | Default rate with 0 enquiries vs 4 or more? | **21.07%** (n=2,01,961) vs **34.93%** (n=1,732) |
| 5 | How many `Date.of.Birth` values parse after the disbursal date (2-digit year)? | **19,866** (8.52%). After subtracting 100 years, ages range 18.0–69.1 |
| 6 | Out-of-time (Oct 2018) recall of the tuned XGBoost in the top 20% riskiest loans? | **30.18%** (6,981 of 23,130). LR 29.48%, rule 25.77%, random 20.03%. *(xgboost 3.4.1, seed 42)* |
| 7 | Base-case net ₹ of reviewing the top 20% in October, and the main sensitivity? | **₹2.00 cr** (₹ assumed; LGD 25%, prevent 30%, margin 8%, lost-good 10%, ₹300/review). LGD and prevent dominate; all-pessimistic = **−₹2.20 cr** |

Traps: a score of 0 is **not** a low score. It means no bureau history. ₹ figures are assumption-based backtests, not forecasts. Exposure ≠ loss ≠ NPA.
