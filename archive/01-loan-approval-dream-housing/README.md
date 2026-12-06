# Project 01 — Loan Approval: which applicants should a housing-finance lender fast-track?

> Status: **Day 2 of 7 — Cleaning + EDA done.** Model, dashboard and ₹ impact come later. Every number below is computed by `notebooks/01_data_profile.py` (see `data/profile.json`).

## ⚠️ Scope note (read first)
The project was planned as *"Loan Approval & NPA Risk"*. The data does **not** support an NPA claim:
`Loan_Status` records whether the loan was **approved**, not whether it was **repaid**. There is no default / DPD / NPA field.
So this project models **the approval decision** and the signals behind it. Any "risk" statement will be about
*credit-history signals that drive approval*, never about default rates. (Decision on renaming: pending with Raj.)

## 1. Business Understanding

### SCQA
- **Situation:** Dream Housing Finance receives home-loan applications from urban, semi-urban and rural customers. In the sample of **614 applications**, **68.73% were approved** (422) and **31.27% were not** (192).
- **Complication:** The lender wants to automate its eligibility check (this is the stated goal of the original Analytics Vidhya problem). But the data arrives incomplete — **134 of 614 applications (21.82%) have at least one missing field**, and **Credit History, the field expected to matter most, is missing for 50 applicants (8.14%)**. Manual review is slow and can be inconsistent.
- **Question:** *Which applicant signals best explain approval, and can a transparent model pre-screen applications so officers spend time only on the unclear cases?*
- **Answer:** _To be written after EDA + model (Day 3–5). Hypothesis to test: credit history dominates; income alone does not._

### Stakeholders
| Stakeholder | What they need | How this project helps |
|---|---|---|
| Credit / underwriting head | Consistent, explainable approval rules | Driver analysis + transparent model (Logistic Regression first) |
| Branch loan officers | Less time on clear-cut files | Pre-screen bands: fast-track / review / likely-decline |
| Sales / DSA team | Know which leads are likely to qualify | Eligibility signals before full application |
| Risk & compliance | Fair, auditable decisions | Gender & marital status reported but **not** used as drivers; documented assumptions |
| Applicants | Faster answer | Shorter turnaround for clear cases |

### KPI tree
```
North-star: Approval decision quality (fast AND consistent)
├── Speed
│   ├── % of applications auto-banded (fast-track or likely-decline)
│   └── Officer review load = applications left in "review" band
├── Accuracy of pre-screen (vs. actual officer decision, on held-out data)
│   ├── Recall on "Not approved"  ← missing a likely-decline is the costly error
│   ├── Precision on "fast-track"
│   └── PR-AUC / F1 (target is imbalanced 69:31 → accuracy is NOT the headline)
├── Data completeness
│   ├── % applications with missing fields (baseline 21.82%)
│   └── % missing Credit History (baseline 8.14%)
└── Fairness check
    └── Approval-rate gap by gender / marital status (reported, monitored)
```

### Success criteria (set before modelling, so we can't move the goalposts)
1. Model beats the naive "approve everyone" baseline on **recall for Not-approved** and on **F1**, measured on a stratified hold-out split.
2. Every driver claim is phrased as "associated with", not "causes".
3. ₹ impact only with stated assumptions (unit of `LoanAmount` is undocumented — see data dictionary).

## 2. Data Understanding
- Data dictionary (auto-generated): [`data_dictionary.md`](data_dictionary.md)
- Cleaning decisions + reasons: [`cleaning_log.md`](cleaning_log.md)
- Raw files: `data/raw/` (Kaggle `altruistdelhite04/loan-prediction-problem-dataset`, licence listed as *Unknown* on Kaggle — attribute the source if this repo goes public)

## 3. EDA — Day 2 findings
Notebook: [`notebooks/03_eda.ipynb`](notebooks/03_eda.ipynb) · numbers: `data/eda_results.json` · charts: `report/figures/` · clean data: `data/clean/loan_clean.csv` (614 × 22).
All 614 labelled rows; "associated with", not "causes". Tests: chi-square (categorical), Mann-Whitney (numeric), Fisher exact (2×2).

| # | Finding | Evidence | Chart |
|---|---|---|---|
| 1 | **Credit history is the dominant signal.** Applicants whose history does not meet guidelines are approved 7.87% of the time vs 79.58% for those who meet it. | n = 89 vs 475; chi-square p = 7.9e-40; 71.71 pp gap | `02_credit_history.png` |
| 2 | **Missing credit history ≠ bad credit history.** "Unknown" approves at 74.00%, statistically similar to "Meets". | n = 50; Fisher p = 0.363 vs Meets, 7.2e-16 vs Does not meet | `02_credit_history.png` |
| 3 | **Income is not associated with approval.** Approval is 67.53–71.24% in every total-income quartile; approved vs not-approved median applicant income 3,812.5 vs 3,833.5. | quartile chi-square p = 0.890; Mann-Whitney p = 0.918 (ApplicantIncome), 0.395 (LoanAmount), 0.576 (loan-to-income) | `03_income_quartiles.png` |
| 4 | **Property area is the second signal and holds within good-credit applicants.** Semiurban 87.70% vs Urban 76.82% vs Rural 71.53% (credit history = Meets only). | n = 187 / 151 / 137; chi-square p = 0.001 | `04_property_area_within_good_credit.png` |
| 5 | **Next-biggest gap is 15.37 pp (property area)** vs 71.71 pp for credit history. Education (9.64 pp, p = 0.043) is significant; Dependents, loan term, self-employment and income are not. | segments with n ≥ 30 only | `05_driver_ranking.png` |
| 6 | Data quality: 21.82% of applications have ≥1 missing field; Credit History is the most-missing field (8.14%). | 134 of 614 rows | `01_missing_values.png` |

**Fairness (reported, not modelled):** Gender gap is 2.37 pp and not significant (p = 0.709). Married applicants are approved more often (71.61% vs 62.91%, p = 0.034). A possible confounder: 67.84% of married applicants have co-applicant income vs 32.86% of unmarried. Approval with vs without co-applicant income: 71.85% vs 64.84% (p = 0.076, not significant at 0.05).

**Small-sample flag:** 480-month loans show 40.00% approval, but n = 15 — not reported as a finding.

**Day 3 hypothesis update:** A one-rule baseline ("decline if credit history does not meet guidelines") is likely to be hard to beat. The model must be compared against **both** "approve all" and this credit-history rule.

## Next: Day 3 — stratified split, baselines, Logistic Regression pipeline (imputation fitted on training folds only)
