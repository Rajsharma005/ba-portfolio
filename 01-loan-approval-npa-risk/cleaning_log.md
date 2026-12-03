# Cleaning Log — Project 01

Every decision, with the reason. Counts come from `data/profile.json`.

| # | Day | Decision | Reason | Status |
|---|---|---|---|---|
| 1 | 1 | Use only `train_u6lujuX_CVtuZ9i.csv` (614 rows) for modelling and evaluation; hold out a stratified split for testing. | The provided test file (367 rows) has **no `Loan_Status`**, so it cannot measure accuracy. | Decided |
| 2 | 1 | Drop `Loan_ID` before modelling. | Unique identifier (verified unique, 0 duplicate rows) — carries no predictive signal. | Decided |
| 3 | 1 | Convert `Dependents` "3+" → 3 (numeric ordinal). | Stored as text; ordering matters. | Decided |
| 4 | 1 | Keep `Credit_History` missing (50 rows, 8.14%) as its own category ("Unknown") rather than filling with 1. | Filling with the majority value (1) would quietly tell the model these applicants have good history — a strong assumption on the strongest expected driver. EDA will check how "Unknown" behaves. | Proposed — confirm in EDA |
| 5 | 1 | Impute other missing values **inside the model pipeline** (fit on training folds only). | Imputing on the full dataset before splitting leaks information from the test rows. | Decided |
| 6 | 1 | Do **not** use `Gender` or `Married` as approval drivers; report approval-rate gaps for fairness only. | Fairness / regulatory sensitivity. | Decided |
| 7 | 1 | No currency conversion; any ₹ figure will carry an explicit unit assumption. | Units of income and `LoanAmount` are not documented in the source. | Decided |
