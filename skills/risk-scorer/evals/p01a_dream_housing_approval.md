<!-- risk-scorer eval set. Copied from archive/01-loan-approval-dream-housing (approval label, 614 rows) on 2026-12-07. Answers verified by code. -->
# Golden Tests — Project 01 (Loan Approval)

Verified findings with the exact correct answer. Source: `data/raw/train_u6lujuX_CVtuZ9i.csv` (614 rows). Re-compute with `notebooks/03_eda.ipynb` → `data/eda_results.json`.

| # | Question | Exact answer |
|---|---|---|
| 1 | Overall approval rate (`Loan_Status == "Y"`)? | 422 of 614 = **68.73%** |
| 2 | Approval rate when `Credit_History == 0`? | 7 of 89 = **7.87%** |
| 3 | Approval rate when `Credit_History == 1`? | 378 of 475 = **79.58%** |
| 4 | Approval rate when `Credit_History` is missing? | 37 of 50 = **74.00%** (Fisher p vs history = 1: 0.363) |
| 5 | Approval rate by `Property_Area`? | Semiurban **76.82%** (n=233) · Urban **65.84%** (n=202) · Rural **61.45%** (n=179); chi-square p = 0.0021 |

Trap for any tool/model answering these: income is **not** a significant driver (quartile chi-square p = 0.890).
