<!-- risk-scorer eval set. Copied from 01-vehicle-loan-early-default/golden_tests.md (L&T, 2,33,154 rows). First copy 2026-12-07; re-synced 2026-12-11 to the logistic champion (tests 6–14). Answers verified by report/check_readme.py. -->
# Golden Tests — Project 01 (L&T Vehicle Loan Early-Default)

Verified findings with exact answers. Source: `data/raw/train.csv` (2,33,154 rows, Kaggle `mamtadhaker/lt-vehicle-loan-default-prediction`).
Re-compute with notebooks 01–08. `report/check_readme.py` re-derives every bold number below from the result files and fails if one drifts.
Deployed score = **logistic regression (champion)**; XGBoost is the challenger. ₹ figures assume the amounts are rupees.

## Data and EDA (all three months)

| # | Question | Exact answer |
|---|---|---|
| 1 | Overall first-EMI default rate (`loan_default == 1`)? | 50,611 of 2,33,154 = **21.71%** |
| 2 | How many rows have `PERFORM_CNS.SCORE == 0`, and what is their default rate? | **1,16,950** rows (50.16%), all labelled "No Bureau History Available"; default **23.13%** |
| 3 | Default rate for LTV ≤ 60 vs LTV in (85, 90]? | **13.90%** (n=26,089) vs **26.00%** (n=35,023) |
| 4 | Default rate with 0 enquiries vs 4 or more? | **21.07%** (n=2,01,961) vs **34.93%** (n=1,732) |
| 5 | How many `Date.of.Birth` values parse after the disbursal date (2-digit year)? | **19,866** (8.52%). After subtracting 100 years, ages range 18.0–69.1 |

## Model (out-of-time: train Aug–Sep 2018, test October 2018 = 98,364 loans, 23,130 defaulters)

| # | Question | Exact answer |
|---|---|---|
| 6 | Recall in the riskiest 20% (19,673 loans) for each approach? | Champion logistic **29.48%** (6,818 caught, lift 1.47×). XGBoost 30.18% (6,981). Rule bureau × LTV 25.77% (5,960). Random 20.03% (4,632). *(xgboost 3.4.1, seed 42)* |
| 7 | Is the challenger worth swapping in? | **No.** XGBoost: PR-AUC +0.0109 (95% CI 0.0079–0.0137) and net ₹2.00 cr vs ₹1.95 cr = **+₹0.05 cr (+2.6%)**, +163 defaulters. The swap rule needs ≥ 10% more net value for 3 months in a row |

## Business translation (champion, October backtest, base levers: LGD 25%, prevent 30%, margin 8%, lost-good 10%, ₹300 per review)

| # | Question | Exact answer |
|---|---|---|
| 8 | Net ₹ of reviewing the riskiest 20%, step by step? | ₹3.18 cr loss avoided − ₹0.64 cr good margin lost − ₹0.59 cr review cost = **₹1.95 cr / month**. Random review of the same number of files nets ₹0.76 cr, so the score adds **₹1.19 cr** |
| 9 | How much does the answer depend on the levers? | LGD low→high: **₹0.04 cr → ₹3.86 cr**. Prevent low→high: ₹0.36 cr → ₹4.07 cr. All levers pessimistic: **−₹2.26 cr** |
| 10 | Red / Amber / Green bands (champion rank)? | Red top 5%: **4,918 loans, 40.89%** default · Amber next 15%: 14,755, 32.58% · Green: 78,691, 20.73% |
| 11 | Pilot break-even and decision rule? | A review must prevent ≥ **11.6%** of a defaulter's loss at 20% (≥ 9.4% for Red alone). GO only if the lower 95% limit of the measured prevent rate beats break-even. Phased 3-month design: power **0.82** if the true prevent rate is 15% |

## Trust: explainability, fairness, calibration (champion, October; `notebooks/09_reason_codes_fairness.py`)

| # | Question | Exact answer |
|---|---|---|
| 12 | Why are Red files flagged (reason codes)? | LTV & loan size is a top-3 reason for **69.87%** of the 4,918 Red files, bureau score / band **52.79%**, overdue & delinquency **46.32%**. Amber is different: thin credit history **74.54%**. Reasons = signal groups adding ≥ 0.05 log-odds vs the average Aug–Sep applicant |
| 13 | Does the flag treat age bands alike? (age is not a model input) | Flag precision **32.84–36.40%** in all five bands; lowest pass ratio **0.969** (35–45) vs a 0.80 review line. Gap: 18–25 default most (**25.58%**) but recall is **27.20%** vs **32.16%** for 45+ |
| 14 | Is the champion over-fit or mis-calibrated? | Not over-fit: PR-AUC train **0.2971** vs October **0.3242**. Under-predicts October by **2.29–3.40 pp** per decile (default rate 20.39% → 23.51%), so scores rank only. (2.6–4.0 pp and 0.384 vs 0.335 are XGBoost's numbers) |

## Traps (a wrong answer here fails the test)
- A bureau score of 0 is **not** a low score: it means no bureau history.
- Exposure ≠ loss ≠ NPA. The target is a missed **first** EMI, not 90+ days past due.
- ₹ figures are one-month backtests under labelled assumptions, not forecasts; the unit itself (₹) is assumed.
- Quote champion numbers for the decision. XGBoost figures (₹2.00 cr, recall 30.18%) describe the challenger only.
- Never headline accuracy: the target is imbalanced (23.51% default in October).
- Reason codes are associations, not causes. KYC documents and vehicle make are reasons to verify, never to decline on their own.
- "Age is excluded, so the model is fair" is not an answer: fairness is measured on outcomes by age band (test 13).
