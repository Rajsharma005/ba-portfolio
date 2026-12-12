# Vehicle Loan Early-Default Risk: which new two-wheeler loans deserve a second look?

**Flagship project 01** · Credit risk · Logistic regression (champion) vs XGBoost (challenger) · Power BI · ₹ figures assumed (see Data)

> **Big idea:** a simple, explainable score ranks each month's new loans. Reviewing the riskiest 20% catches **29.48%** of first-EMI defaulters (**1.47×** random checks). Under stated assumptions, that is worth **₹1.19 cr** a month more than random review. Whether review pays at all depends on one number nobody has measured yet, so the ask is a **3-month randomised pilot**, not a rollout.

| Deliverable | Where |
|---|---|
| 6-page PDF report | [`report/Project01_Vehicle_Loan_Early_Default_Report.pdf`](report/Project01_Vehicle_Loan_Early_Default_Report.pdf) |
| Power BI dashboard (7 pages + drill-through + tooltip) | [`powerbi/`](powerbi/) (PBIP, rebuilt by `build_report.py`) · screenshots in [`report/figures/`](report/figures/) |
| ₹ impact, sensitivity and pilot design | [`impact.md`](impact.md) |
| Verified findings with exact answers | [`golden_tests.md`](golden_tests.md) |
| Interview Q&A | [`INTERVIEW_PREP.md`](INTERVIEW_PREP.md) |
| Day-by-day work log | [`WORKLOG.md`](WORKLOG.md) |

---

## 1. Business question

| SCQA | |
|---|---|
| **Situation** | L&T Financial Services lends for two-wheelers through dealers and branches. This sample has **2,33,154 loans** disbursed Aug–Oct 2018, **₹1,267.36 cr** in total. |
| **Complication** | **21.71%** of borrowers (50,611) missed their very first EMI. Loans to them total **₹284.79 cr**: exposure, not loss and not NPA. **55.66%** of applicants have no usable bureau score, so a bureau-score rule cannot screen most of the book. |
| **Question** | Using only what is known at disbursal, which loans should underwriting review first, and is that review worth its cost? |
| **Answer** | Rank every month's loans with the logistic champion. Review the Red band (riskiest 5%) first, then add Amber (next 15%). Run it as a randomised pilot and scale only if the measured benefit clears break-even. |

**Who uses it:** the Chief Risk Officer (policy and the go / no-go call), underwriters (which files get extra checks), collections (pre-EMI reminder list) and compliance (explainable score; age, pincode and employee ID are not used as drivers).

**Target, said precisely:** `loan_default = 1` means the borrower missed the **first EMI**. That is an early-warning signal, not NPA (RBI: more than 90 days overdue).

## 2. Data

| Fact | Value |
|---|---|
| Source | Kaggle, L&T Vehicle Loan Default Prediction (`mamtadhaker/lt-vehicle-loan-default-prediction`); raw files are not in git |
| Rows × columns | 2,33,154 × 41, one row per loan |
| First-EMI default | 50,611 (21.71%); Aug 21.57% · Sep 19.19% · Oct 23.51% |
| No bureau history (score 0) | 1,16,950 (50.16%): a score of 0 means "no history", not "low score" |
| Fixed in cleaning | 19,866 birth dates with a 2-digit-year bug (moved back 100 years; ages 18.0–69.1) |
| Missing values | Only employment type: 7,661 (3.29%) |

Every cleaning decision and its reason: [`cleaning_log.md`](cleaning_log.md) · column meanings: [`data_dictionary.md`](data_dictionary.md).

**Two caveats stated up front.** Amounts carry no unit in the source; values fit rupee two-wheeler loans, so ₹ is an assumption. The Kaggle page states no licence terms, so the repository stays private.

## 3. Method

1. **EDA by effect size, not p-values.** With 2.3 lakh rows almost every gap is "significant", so signals are ranked by the default-rate gap between their levels, counting only segments with n ≥ 1,000. The biggest gaps: bureau band 14.37 pp, enquiries 13.86 pp, LTV band 12.1 pp.
2. **Out-of-time test.** Train on Aug–Sep 2018 (1,34,790 loans), test once on October (98,364 loans, 23,130 defaulters), the way the score would be used. Leakage check: no date overlap, 0 shared IDs, no feature fitted on October rows.
3. **A ladder of models, judged on PR-AUC and recall at a fixed review capacity** (the target is imbalanced, so accuracy is never the headline):

| October 2018, top 20% reviewed | ROC-AUC | PR-AUC | Recall | Defaulters caught |
|---|---|---|---|---|
| Random review | 0.5020 | 0.2361 | 20.03% | 4,632 |
| Rule: bureau band × LTV | 0.5861 | 0.2850 | 25.77% | 5,960 |
| **Logistic regression (champion)** | **0.6216** | **0.3242** | **29.48%** | **6,818** |
| XGBoost (challenger) | 0.6337 | 0.3352 | 30.18% | 6,981 |

4. **Champion choice.** XGBoost ranks slightly better (PR-AUC +0.0109, bootstrap 95% CI 0.0079–0.0137), but adds only **₹0.05 cr** at 20% review. The logistic scorecard gives every flagged file its top-3 reasons (Section 5) and shows no overfit (train PR-AUC 0.297 vs October 0.324). Swap rule: the challenger replaces it only after 3 months in a row of ≥ 10% more net value.
5. **₹ translation on actual October outcomes**, not model probabilities (the champion under-predicts October by 2.3–3.4 pp per decile because the default rate drifted up). Net = loss avoided − margin lost on good borrowers who walk away − review cost. Five levers, each with low / base / high values, are listed in [`impact.md`](impact.md).

## 4. Dashboard

![Dashboard page 0: executive brief](report/figures/dashboard_p0_brief.png)

| Page | Question it answers |
|---|---|
| 0 Brief | What do we ask for, what is it worth, and who misses the first EMI? |
| 1 What | How big is the problem, by month, bureau band and state (drill-through to branch)? |
| 2 Why | Which signals separate risk, and what does the model lean on? |
| 3 What next | Pick a review capacity and the five levers: what is the net ₹ value, and which levers decide it? |
| 4 How (model) | Model ladder, champion vs challenger, capacity trade-off |
| 5 Trust | Why each flagged file is flagged (reason codes) and whether flags treat age bands alike |
| 6 Method | Steps, assumptions, checks and limitations |

**Interactions:** scenario buttons (Base / Pessimistic / Optimistic / Custom) synced across pages, what-if sliders for capacity and the five levers, drill-through from state to branch, a tooltip page on segment charts, and a page navigator.

**Design rules:** light BI theme. Colour carries meaning against a benchmark: red = 2+ pp above the 21.71% average, amber = within 2 pp, green = below. Colour always comes with ▲ ● ▼ and words. Every value is checked against `powerbi/data/expected_values.json`.

## 5. Decision

**Bands (October, ranked by the champion):**

| Band | Loans | Default rate | Action |
|---|---|---|---|
| Red · top 5% | 4,918 | 40.89% | Senior underwriter review before disbursal |
| Amber · next 15% | 14,755 | 32.58% | Document + reference check, pre-EMI reminder call |
| Green · rest | 78,691 | 20.73% | Standard process |

**The ask: a 3-month phased, randomised pilot.** Month 1 on Red files; months 2–3 on Red + Amber. Each month, half of each band's files are reviewed and half follow today's process.

**GO rule, fixed before the pilot starts:** scale only if the **lower 95% confidence limit** of the measured prevent rate is above break-even: **11.6%** for Red + Amber (**9.4%** for Red alone). If the true prevent rate is 15%, this design has power **0.82** (simulated).

**Timing:** first-EMI outcomes arrive about a month after disbursal (an assumption to confirm with the lender), so the interim read is at the end of month 2 and the decision at the end of month 4.

<!-- trust:start -->
**Why a file is flagged (reason codes).** Each of the 19,673 Red + Amber files carries up to three reasons: the signal groups that raise its log-odds most versus the average Aug–Sep applicant (each adds ≥ 0.05). The logistic score is additive, so the reasons add up exactly to the score ([`notebooks/09_reason_codes_fairness.py`](notebooks/09_reason_codes_fairness.py)).

| Top-3 reason (share of files) | Red | Amber |
|---|---|---|
| LTV & loan size | 70% | 71% |
| Bureau score / band | 53% | 29% |
| Overdue & delinquency | 46% | 19% |
| KYC documents | 43% | 29% |
| Credit history depth | 42% | 75% |
| Credit hunger (enquiries, new loans) | 22% | 16% |

Red files are flagged mostly for LTV / loan size and an adverse bureau or repayment record; Amber files mostly for a thin credit history (75%) and LTV. The riskiest October file: Credit hunger (enquiries, new loans) (36 credit enquiries · 1 new loan in 6 months); LTV & loan size (LTV 89% (typical 77%) · vehicle cost ₹72,409 (typical ₹68,877)). KYC and vehicle make are reasons to verify, never reasons to decline on their own.

**Is a flag fair across ages?** Age is not a model input, so this is checked from outside (report-only, every month):

| Age band | Loans | Default rate | Flagged | Defaulters caught | Flag precision | Pass ratio |
|---|---|---|---|---|---|---|
| 18–25 | 19,001 | 25.6% | 19.1% | 27.2% | 36.3% | 0.99 |
| 25–30 | 19,990 | 24.2% | 18.6% | 27.1% | 35.2% | 1.00 |
| 30–35 | 17,194 | 24.3% | 19.9% | 29.9% | 36.4% | 0.98 |
| 35–45 | 25,374 | 22.1% | 21.2% | 31.5% | 32.8% | 0.97 |
| 45+ | 16,805 | 21.7% | 20.8% | 32.2% | 33.5% | 0.97 |

- **A flag means similar risk at every age:** flag precision is 33–36% in all five bands.
- **No band is singled out:** the lowest pass ratio (not-flagged rate vs the best band) is 0.97 (35–45). The review line is 0.80, borrowed from the US four-fifths rule of thumb as a trigger, not a legal test; a second trigger is flag precision 5+ pp off the 34.7% average.
- **Gap to watch:** 18–25 default the most (25.6%) but the score catches only 27.2% of their defaulters, vs 32.2% for 45+. Age stays out of the model on purpose; track this gap monthly.
<!-- trust:end -->

## 6. ₹ impact (October backtest, base levers, ₹ assumed)

| Step, top 20% reviewed (19,673 files) | ₹ cr / month |
|---|---|
| Loss avoided (defaulter exposure × LGD 25% × prevent 30%) | 3.18 |
| − Margin lost on good borrowers (margin 8% × 10% who walk away) | −0.64 |
| − Review cost (19,673 files × ₹300) | −0.59 |
| **= Net value** | **1.95** |

- **₹1.19 cr** more than reviewing the same number of random files, and **₹0.47 cr** more than the bureau × LTV rule.
- Month 1 alone (Red only): **₹0.65 cr**.
- **The answer turns on two unmeasured levers.** Moving LGD alone from low to high swings the net from ₹0.04 cr to ₹3.86 cr; moving the prevent rate swings it from ₹0.36 cr to ₹4.07 cr. With every lever pessimistic it is **−₹2.26 cr**. That is why the pilot measures the prevent rate before anyone scales.

Exposure ≠ loss ≠ NPA. These are one-month backtests under labelled assumptions, not forecasts.

## 7. Limitations

- Ranking power is modest (ROC-AUC 0.6216): about 70% of defaulters fall outside a 20% queue. The score prioritises; it does not predict.
- Only three months of 2018 data: no seasonality and nothing after 2018.
- All findings are associations. Only the randomised pilot can show what a review actually causes.
- No public LGD figure for Indian two-wheeler loans was found, so every ₹ range is a judgement until the lender supplies its own.

## 8. Reproduce

One command re-runs every step below in order (5.7 min on a laptop) and ends with the number check:

```text
pip install -r requirements.txt                              # pinned versions, Python 3.12
python tools/fetch_datasets.py --project 1                 # raw data (not in git)
python 01-vehicle-loan-early-default/run_all.py            # all steps below, then check_readme.py
```

The steps it runs:

```text
python tools/fetch_datasets.py --project 1                 # raw data (not in git)
python 01-vehicle-loan-early-default/notebooks/01_data_profile.py
# run notebooks 03 → 06 (EDA, baselines, tuning, business impact)
python 01-vehicle-loan-early-default/notebooks/07_export_powerbi.py   # Power BI tables + expected values
python 01-vehicle-loan-early-default/notebooks/08_pilot_power.py      # pilot sample sizes and power
python 01-vehicle-loan-early-default/notebooks/09_reason_codes_fairness.py  # reason codes, fairness by age, champion calibration
python 01-vehicle-loan-early-default/report/build_pdf.py              # PDF report
python 01-vehicle-loan-early-default/report/check_readme.py           # re-checks every number in this README
```
