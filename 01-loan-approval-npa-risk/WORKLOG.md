# Project 01 — Work log (Day 1–5, kept as written)

> The case study is in [`README.md`](README.md). This file is the day-by-day record and is kept for traceability.
> **Superseded:** Section 6 uses XGBoost-ranked numbers (net ₹2.00 cr, Red 42.62%, break-even 12%). The deployed score is the logistic champion (Day 6–7): net ₹1.95 cr, Red 40.89%, break-even 11.6%. See README and `impact.md`.

> Status: **Day 5 of 7 — Business translation done (7 Dec 2026).** Model, dashboard and ₹ impact come later.
> Every number below is computed by `notebooks/01_data_profile.py` (see `data/profile.json`).

## ⚠️ Scope note (read first)
- **Dataset swap:** The first version used Dream Housing Finance (614 rows, approval label only, no default). It could not support a risk claim, so it was replaced with the L&T vehicle-loan data. Old work: [`../archive/01-loan-approval-dream-housing/`](../archive/01-loan-approval-dream-housing/).
- **What the target means:** `loan_default` = 1 when the borrower **missed the first EMI on its due date**. This is an *early-default* signal. It is **not** NPA (RBI classifies an asset as NPA when it is overdue for more than 90 days). So we say "first-EMI default risk / NPA early warning", never "NPA prediction".
- **Licence:** Kaggle lists it as *Other (specified in description)*, but the description (checked 7 Dec 2026) contains **no licence terms**. So the raw data stays out of git, the source is attributed, and the repo is not made public until Raj decides.
- **Units:** amounts are not labelled in the source. Values fit rupee two-wheeler loans (median disbursed 53,803), so ₹ is used as a **stated assumption**.

## 1. Business Understanding

### SCQA
- **Situation:** L&T Financial Services gives two-wheeler loans through dealers and branches across India. In this sample, **2,33,154 loans** were disbursed between **1 Aug and 31 Oct 2018**, worth **₹1,267.36 crore** in total (assuming ₹).
- **Complication:** **21.71% of borrowers (50,611) missed their very first EMI.** Those loans account for **₹284.79 crore (22.47%)** of the amount disbursed. This is **exposure**, not loss and not NPA, because recoveries and later repayments are unknown. Risk assessment is hard because **55.66% of applicants (1,29,785) have no usable bureau score**: 50.16% have no bureau history at all and the rest are "Not Scored". A bureau-score-only rule therefore cannot screen most of the book.
- **Question:** *Using only information available at disbursal, which applicants are most likely to miss their first EMI, and how should the lender act on that (extra checks, lower LTV, or decline) without losing too many good borrowers?*
- **Answer:** _To be written after EDA + model (Day 2–5). Hypotheses to test: LTV, bureau band, recent delinquencies and enquiry count are associated with first-EMI default; "no bureau history" needs its own treatment._

### Stakeholders
| Stakeholder | What they need | How this project helps |
|---|---|---|
| Chief Risk Officer / credit policy | Fewer early defaults without choking volume | Risk bands + LTV/score cut-off what-if with ₹ trade-off |
| Credit underwriters | Know which files need extra checks | Pre-disbursal risk score with top reasons per applicant |
| Collections team | Who to call *before* the first EMI date | Ranked "pre-EMI reminder" list for the highest-risk band |
| Branch & dealer (supplier) managers | Which branches/dealers bring risky loans | Segment view by branch / dealer (as monitoring, not as a customer score) |
| Compliance / fair lending | Explainable, non-discriminatory decisions | Age, pincode and employee ID are reported but **not** used as drivers |

### KPI tree
```
North-star: ₹ lost to early default ↓ while good-loan volume is protected
├── Risk
│   ├── First-EMI default rate (baseline 21.71%)
│   └── ₹ exposure to first-EMI defaulters (baseline ₹284.79 cr = 22.47% of book, ₹ assumed; exposure ≠ loss ≠ NPA)
├── Model quality (on out-of-time hold-out, never accuracy as headline)
│   ├── Recall on defaulters at a chosen review capacity
│   ├── Precision in the "high-risk" band
│   └── PR-AUC (baseline = default rate 0.2171) and ROC-AUC / Gini
├── Business trade-off
│   ├── % of good borrowers flagged (lost/delayed volume)
│   └── Net ₹ = avoided default exposure − margin lost on good loans flagged (assumptions stated)
└── Coverage & fairness
    ├── Score quality for "no bureau history" applicants (55.66% unscored)
    └── Default-rate gaps by age band / state (monitored, not used as drivers)
```

### Success criteria (set before modelling, so we can't move the goalposts)
1. **Out-of-time test:** train on Aug–Sep 2018, test on Oct 2018. The provided test file (Nov 2018) has no labels, so October stands in for "the future".
2. Beat two baselines on PR-AUC and on recall at a fixed review capacity: (a) the default rate, i.e. random flagging; (b) a simple rule built from bureau band + LTV.
3. Driver claims say "associated with", never "causes".
4. Every ₹ figure lists its assumptions: unit = ₹, recovery rate, margin per good loan.

## 2. Data Understanding
- Data dictionary (auto-generated): [`data_dictionary.md`](data_dictionary.md)
- Cleaning decisions + reasons: [`cleaning_log.md`](cleaning_log.md)
- Raw files: `data/raw/` (not in git; re-create with `tools/fetch_datasets.py --project 1`). Source + SHA-256: [`data/raw/SOURCE.md`](data/raw/SOURCE.md)

| Quick fact | Value |
|---|---|
| Rows × columns (train) | 2,33,154 × 41 |
| First-EMI default | 50,611 (21.71%) |
| Default % by month (Aug / Sep / Oct 2018) | 21.57% / 19.19% / 23.51% |
| Missing values | Only `Employment.Type`: 7,661 (3.29%) |
| No bureau history (score = 0) | 1,16,950 (50.16%) |
| DOB parsed into the future (2-digit year bug) | 19,866 (8.52%) → fixed by −100 years |
| Constant column | `MobileNo_Avl_Flag` (always 1) |

## 3. EDA — Day 2 findings
Notebook: [`notebooks/03_eda.ipynb`](notebooks/03_eda.ipynb) · numbers: `data/eda_results.json` · charts: `report/figures/` · clean data: `data/clean/loans_clean.csv` (2,33,154 × 51, not in git; the notebook re-creates it).
Signals are ranked by **effect size**, because with 2.3 lakh rows almost every gap has p ≈ 0. Only segments with n ≥ 1,000 are counted. All findings are associations, not causes.

| # | Finding | Evidence | Chart |
|---|---|---|---|
| 1 | **Half the book has no bureau history, and those borrowers default more than average:** 23.13% vs 21.71% overall. The scored bands climb steadily from Very Low 15.81% to Very High 30.18%. | No history n = 1,16,950 (50.16%); Very Low n = 50,728; Very High n = 9,910 | `01_bureau_band.png` |
| 2 | **LTV works as a risk lever even without a bureau score.** Default rises from 13.90% at LTV ≤60 to 26.00% at 85–90. For no-history borrowers it rises from 14.28% to 29.69%. | n = 26,089 (≤60) / 35,023 (85–90); the 90–95 band (n = 883) is flagged as small | `02_ltv_band.png` |
| 3 | **More loan enquiries go with more risk.** Default is 21.07% with 0 enquiries and 34.93% with 4+. | n = 2,01,961 vs 1,732 | `03_enquiries.png` |
| 4 | **Same product, different state.** State 13 defaults at 30.66% vs State 10 at 17.56%. Across branches with n ≥ 1,000, default ranges 13.34%–34.39% (median 20.80%). | n = 17,884 / 3,605; 59 branches | `04_state.png` |
| 5 | **No single magic signal.** The largest gaps are bureau band 14.37 pp, enquiries 13.86 pp, state 13.1 pp and LTV 12.1 pp. Employment type (2.42 pp) and PAN (0.32 pp) barely matter. | 13 signals compared | `05_signal_ranking.png` |

**Supporting facts**
- Larger loans default more: 15.39% in the smallest amount quintile vs 25.87% in the largest. Amount is partly tied to LTV (Spearman 0.42), so the two are not independent signals.
- Borrowers with an overdue account default at 27.12% vs 20.99% without (n = 27,243). Borrowers delinquent in the last 6 months default at 27.09% vs 21.25% (n = 18,195).
- KYC: Aadhaar not shared → 25.64% default (n = 37,230). Most of these borrowers shared a Voter ID instead (31,532 rows), so the Aadhaar and Voter ID gaps are largely the same group of people.
- Month: Aug 21.57%, Sep 19.19%, Oct 23.51%. The October out-of-time test month is harder than the training months, so the test is a fair stress test.

**Fairness (reported, not modelled):** Default falls with age, from 24.08% (18–25) to 19.84% (45+), a 4.24 pp gap. Age stays out of the driver set (cleaning log #8). State and branch are monitoring views, not customer scores.

**Day 3 implications:** Treat "No history" as its own segment. Candidate features: LTV, bureau band, enquiries, overdue/delinquent flags and amount. Baseline rule to beat: bureau band + LTV band.

## 4. Baselines — Day 3 (out-of-time: train Aug–Sep 2018, test Oct 2018)
Notebook: [`notebooks/04_baseline.ipynb`](notebooks/04_baseline.ipynb) · numbers: `data/baseline_results.json` · chart: `report/figures/06_gains_top20.png`.
Train has 1,34,790 rows (20.39% default) and test has 98,364 rows (23.51% default). Review capacity = top 20% of files; **this is an assumption**, not a lender fact.

| Approach | ROC-AUC | PR-AUC | Recall @ top 20% | Precision @ top 20% | Lift |
|---|---|---|---|---|---|
| A. Random flagging | 0.502 | 0.2361 | 20.03% | 23.54% | 1.00 |
| B. Rule: bureau band × LTV band (learned on Aug–Sep) | 0.5861 | 0.2850 | 25.77% | 30.30% | 1.29 |
| **C. Logistic Regression** (32 numeric + 3 categorical features) | **0.6217** | **0.3234** | **29.38%** | **34.54%** | **1.47** |

**Reading it honestly**
- In the top 20% list, LR catches **6,796 of 23,130** October defaulters, vs **5,960** for the rule and **4,632** for random flagging.
- The PR-AUC gain over the rule is real. In 500 bootstrap resamples of October, the mean gain is +0.0384, with a 95% CI of +0.0348 to +0.0418. The interval does not include 0.
- **The signal is weak overall.** ROC-AUC 0.62 means first-EMI default is hard to predict from these fields. Most defaulters (about 70%) still fall outside the top-20% list. The claim stays "better prioritisation", not "accurate prediction".
- **No overfitting:** PR-AUC is 0.297 on train and 0.323 on test. Test is higher partly because October has more defaults, and PR-AUC rises with the base rate.

**Leakage check ✅**
- Train and test date ranges do not overlap, and 0 IDs are shared.
- The best single feature (LTV) has a train AUC of only 0.573, so no feature "knows the answer".
- All bureau fields are recorded "at the time of disbursement".

**Coefficients:** LTV, asset cost and disbursed amount are strongly linked (LTV ≈ loan ÷ asset value), so their individual signs must not be read on their own. They are interpreted together on Day 4 (SHAP / grouped importance).

## 5. Model tuning — Day 4 (tune Aug → Sep, refit Aug–Sep, test once on Oct)
Notebook: [`notebooks/05_model_tuning.ipynb`](notebooks/05_model_tuning.ipynb) · numbers: `data/model_results.json` · chart: `report/figures/07_grouped_importance.png` · October scores: `data/clean/oct_scores.csv` (not in git).

| Approach (Oct 2018, 98,364 loans) | ROC-AUC | PR-AUC | Recall @ top 20% | Precision @ top 20% | Defaulters caught |
|---|---|---|---|---|---|
| A. Random | 0.502 | 0.2361 | 20.03% | 23.54% | 4,632 |
| B. Rule: bureau band × LTV | 0.5861 | 0.2850 | 25.77% | 30.30% | 5,960 |
| C. Logistic Regression (C = 0.01) | 0.6216 | 0.3242 | 29.48% | 34.66% | 6,818 |
| **D. XGBoost (tuned, 24 configs)** | **0.6337** | **0.3352** | **30.18%** | **35.49%** | **6,981** |

**Reading it honestly**
- **XGBoost wins, but only by a small margin over LR.** In 500 bootstrap resamples, its PR-AUC gain is +0.0109 (95% CI +0.0079 to +0.0137) and its recall@20% gain is +0.68 pp (95% CI +0.29 to +1.12 pp). Both intervals stay above 0, so the gain is real. In practice it means 163 extra defaulters caught in October.
- **Some overfitting:** XGB PR-AUC is 0.384 on train vs 0.335 on October. Expected for trees; watch it when the model is refreshed.
- **Tuning barely moves LR:** Sep PR-AUC is 0.2787–0.2793 across C = 0.01 to 10.
- **Probabilities run low on October.** In every decile, the predicted rate is about 2.5–4 pp below the actual rate (decile 10: predicted 36.66% vs actual 39.25%), because October's default rate (23.51%) is higher than training's (20.39%). **Ranking is fine; raw probabilities must not be used as ₹ expected loss without recalibration.** Brier score 0.1737 vs 0.1808 for "predict the average".

**Operating point = review capacity (XGBoost, October)**

| Review top… | Files flagged | Defaulters caught (recall) | Precision | Good borrowers flagged |
|---|---|---|---|---|
| 5% | 4,918 | 2,096 (9.06%) | 42.62% | 2,822 |
| 10% | 9,836 | 3,861 (16.69%) | 39.25% | 5,975 |
| **20%** | 19,673 | 6,981 (30.18%) | 35.49% | 12,692 |
| 30% | 29,509 | 9,894 (42.78%) | 33.53% | 19,615 |
| 40% | 39,346 | 12,549 (54.25%) | 31.89% | 26,797 |
| 50% | 49,182 | 15,016 (64.92%) | 30.53% | 34,166 |

Every step up in capacity catches more defaulters but flags more good borrowers. The ₹ value of that trade-off is Day 5.

**What drives the ranking** (grouped permutation importance: drop in October PR-AUC when a whole signal group is shuffled)
- **LTV & loan size** is the largest group: 0.0459, i.e. 32% of the total drop.
- Next come credit history depth (0.0297), overdue & delinquency (0.0186) and bureau score/band (0.0182).
- Co-applicant/guarantor loans add almost nothing (0.0001).
- These are associations, not causes.

## 6. Business translation — Day 5
Full write-up: **[`impact.md`](impact.md)** · notebook: [`notebooks/06_business_impact.ipynb`](notebooks/06_business_impact.ipynb) · chart: `report/figures/08_net_value_by_capacity.png`.

- **Decision:** rank each month's loans and review the top 20%. Red = top 5% (default 42.62%), Amber = 5–20% (default 33.11%), Green = the rest (20.52%).
- **₹ (October backtest, base assumptions, ₹ assumed):** net ₹2.00 cr at 20% review. That is ₹1.22 cr more than random review and ₹0.53 cr more than the bureau × LTV rule.
- **Big caveat:** LGD and prevent rate decide whether review pays at all. With all levers pessimistic it is −₹2.20 cr; break-even prevent = 12%. Hence the recommendation is a **2–3 month controlled pilot** before scaling.

## Next: Day 6 — Power BI dashboard (What / Why / What next + capacity & assumption what-if)
