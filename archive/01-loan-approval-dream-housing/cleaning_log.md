# Cleaning Log — Project 01

Every decision, with the reason. Counts come from `data/profile.json`.

| # | Day | Decision | Reason | Status |
|---|---|---|---|---|
| 1 | 1 | Use only `train_u6lujuX_CVtuZ9i.csv` (614 rows) for modelling and evaluation; hold out a stratified split for testing. | The provided test file (367 rows) has **no `Loan_Status`**, so it cannot measure accuracy. | Decided |
| 2 | 1 | Drop `Loan_ID` before modelling. | Unique identifier (verified unique, 0 duplicate rows) — carries no predictive signal. | Decided |
| 3 | 1 | Convert `Dependents` "3+" → 3 (numeric ordinal). | Stored as text; ordering matters. | Decided |
| 4 | 1 | Keep `Credit_History` missing (50 rows, 8.14%) as its own category ("Unknown") rather than filling with 1. | Filling with the majority value (1) would quietly tell the model these applicants have good history — a strong assumption on the strongest expected driver. EDA will check how "Unknown" behaves. **Day 2 check:** Unknown approval 74.00% (n=50) vs Meets 79.58% — not significantly different (Fisher p = 0.363); vs Does not meet 7.87% — very different (p = 7.2e-16). | **Confirmed (Day 2)** |
| 5 | 1 | Impute other missing values **inside the model pipeline** (fit on training folds only). | Imputing on the full dataset before splitting leaks information from the test rows. | Decided |
| 6 | 1 | Do **not** use `Gender` or `Married` as approval drivers; report approval-rate gaps for fairness only. | Fairness / regulatory sensitivity. | Decided |
| 7 | 1 | No currency conversion; any ₹ figure will carry an explicit unit assumption. | Units of income and `LoanAmount` are not documented in the source. | Decided |
| 8 | 2 | Flag upper outliers (Tukey 1.5×IQR) in income and `LoanAmount` as `*_Outlier` columns; do **not** drop them. | Flags: ApplicantIncome 50, CoapplicantIncome 18, LoanAmount 39, TotalIncome 50 rows. High incomes are plausible real applicants, and dropping 8% of a 614-row sample loses signal. Skew (6.54 / 7.49 / 2.68) → use log or rank-based views. | Decided |
| 9 | 2 | Add row-wise features: `TotalIncome`, `LogTotalIncome`, `HasCoapplicantIncome`, `LoanToIncome` (unit-free ratio). | Row-wise only → no information from other rows, so no leakage. `LoanToIncome` is a relative index, not a ₹ EMI, because units are undocumented (log #7). | Decided |
| 10 | 2 | Keep remaining NaNs in `data/clean/loan_clean.csv`; impute on Day 3 inside the pipeline. | Same reason as #5 (leakage). | Decided |
