# Business Impact — Project 01 (Vehicle Loan Early-Default Risk, L&T)

> **Deployed score = logistic regression (champion).** All ₹ figures below use its ranking unless a row says "XGBoost (challenger)".
> Sources: `notebooks/06_business_impact.ipynb` → `data/impact_results.json` (assumptions, rule baseline, XGBoost tables) and `notebooks/08_pilot_power.py` → `data/pilot_power.json` (champion ₹ tables, sensitivity, pilot, workload).
> Backtest on **October 2018 actual outcomes** (98,364 loans, 23,130 first-EMI defaulters, ₹553.64 cr disbursed, ₹134.90 cr exposure to defaulters).
> **Every ₹ figure rests on labelled ASSUMPTIONS (below).** Amounts are assumed to be ₹. Exposure ≠ loss ≠ NPA. Figures are for one month (October) and are not annualised.

## Big Idea
Rank every month's new loans with the champion and review the riskiest 20%. In October, under base assumptions, this nets **₹1.95 cr**: **₹1.19 cr more than reviewing a random 20%** and **₹0.47 cr more than the bureau × LTV rule**. Whether reviewing pays *at all* depends on two numbers the lender must measure: **how much a defaulter finally costs (LGD)** and **how much a review actually prevents**. So the next step is a 3-month randomised pilot, not a full rollout.

## SCQA
- **Situation:** 2,33,154 two-wheeler loans; 21.71% missed the first EMI; half the applicants have no bureau history.
- **Complication:** The bureau score alone cannot screen the book. The champion's signal is real but modest (October ROC-AUC 0.6216).
- **Question:** Who should underwriting review, and is it worth the cost?
- **Answer:** Send a monthly ranked queue for review (Red first, then Amber). Run a 3-month phased, randomised pilot to measure the prevent rate, and scale only if it clears break-even.
## Assumptions (illustrative — replace with lender data)
| Lever | Meaning | Low | **Base** | High |
|---|---|---|---|---|
| LGD | Share of a first-EMI defaulter's disbursed amount finally lost | 10% | **25%** | 40% |
| Prevent | Share of that loss avoided when a flagged defaulter is reviewed | 15% | **30%** | 50% |
| Margin | Lifetime net margin on a good loan (% of disbursed) | 5% | **8%** | 12% |
| Lost good | Share of flagged good borrowers lost to friction | 5% | **10%** | 20% |
| Review cost | Cost per manual review | ₹100 | **₹300** | ₹500 |

Net ₹ = loss avoided − margin lost on good borrowers − review cost.

**Assumption review (7 Dec 2026):**
- A web search found **no public India-specific LGD or recovery rate for two-wheeler loans**. Sources describe the repossession process and delinquency (PAR), not loss. So every range above stays a judgement call.
- **LGD here means** the share of a *first-EMI* defaulter's amount that is finally lost. Some of these borrowers catch up later, so it can be lower than the loss on a written-off loan.
- **Biggest unknowns:** LGD and prevent. Each moves the 20% result by about ₹3.71–3.81 cr, and the pilot measures prevent directly.
- **Review cost:** ₹300 per file may overstate the cost if existing staff absorb the reviews.
- **Where to find real numbers:** NBFC annual reports and investor decks (credit cost, write-offs), and the lender's own collections data.

## Result by review capacity (champion ranking, base assumptions, October)
| Review top | Files | Defaulters caught | Loss avoided | Good margin lost | Review cost | **Net** | Random review (expected) |
|---|---|---|---|---|---|---|---|
| 5% | 4,918 | 2,011 (8.69%) | ₹0.94 cr | ₹0.15 cr | ₹0.15 cr | **₹0.65 cr** | ₹0.19 cr |
| 10% | 9,836 | 3,764 (16.27%) | ₹1.77 cr | ₹0.31 cr | ₹0.30 cr | **₹1.17 cr** | ₹0.38 cr |
| 20% | 19,673 | 6,818 (29.48%) | ₹3.18 cr | ₹0.64 cr | ₹0.59 cr | **₹1.95 cr** | ₹0.76 cr |
| 30% | 29,509 | 9,636 (41.66%) | ₹4.46 cr | ₹0.98 cr | ₹0.89 cr | **₹2.60 cr** | ₹1.15 cr |
| 50% | 49,182 | 14,601 (63.13%) | ₹6.68 cr | ₹1.67 cr | ₹1.48 cr | **₹3.54 cr** | ₹1.91 cr |
| 70% | 68,855 | 18,794 (81.25%) | ₹8.47 cr | ₹2.36 cr | ₹2.07 cr | **₹4.05 cr** | ₹2.67 cr |
| 100% | 98,364 | 23,130 (100.00%) | ₹10.12 cr | ₹3.35 cr | ₹2.95 cr | **₹3.82 cr** | ₹3.82 cr |

Random review = the expected value of reviewing the same number of files picked at random (the dashboard uses the same formula).

### Champion vs alternatives at the same capacity (base assumptions)
| Approach | Net @10% | Net @20% | Net @30% |
|---|---|---|---|
| Random review (expected value) | ₹0.38 cr | ₹0.76 cr | ₹1.15 cr |
| Rule: bureau band × LTV | ₹0.82 cr | ₹1.48 cr | ₹2.21 cr |
| **Logistic regression (champion)** | **₹1.17 cr** | **₹1.95 cr** | **₹2.60 cr** |
| XGBoost (challenger) | ₹1.20 cr | ₹2.00 cr | ₹2.71 cr |

Champion minus random: ₹0.79 / ₹1.19 / ₹1.46 cr. Champion minus rule: ₹0.35 / ₹0.47 / ₹0.39 cr. The challenger adds only ₹0.05 cr at 20%, far below the swap rule (≥ 10% more net value for 3 months in a row).

## What decides the answer (champion, 20% capacity; one lever moved at a time)
| Lever | Net if low | Net if high | Swing |
|---|---|---|---|
| Loss given default (LGD) | ₹0.04 cr | ₹3.86 cr | ₹3.81 cr |
| Loss a review prevents | ₹0.36 cr | ₹4.07 cr | ₹3.71 cr |
| Good borrowers lost to friction | ₹2.27 cr | ₹1.32 cr | ₹0.95 cr |
| Cost per review (₹) | ₹2.35 cr | ₹1.56 cr | ₹0.79 cr |
| Margin on a good loan | ₹2.19 cr | ₹1.63 cr | ₹0.56 cr |

- **LGD and prevent dominate.** Each moves the 20% result by about ₹3.71–3.81 cr; the other three levers move it by less than ₹1 cr.
- **All levers pessimistic:** reviewing the top 20% **loses ₹2.26 cr**. **All optimistic:** it gains ₹8.08 cr.
- **Break-even:** with other levers at base, review pays as long as it prevents **≥ 11.6%** of a flagged defaulter's loss at 20%, and **≥ 9.4%** for Red alone.
- Under base assumptions the net curve peaks at reviewing **77%** of loans (₹4.13 cr), and even random review is positive. That tells us the assumptions, not the model, set the "how much" answer, so capacity must come from the pilot, not from this curve.

## Decision rules (rank within each month; no cutoff tuned on October)
| Band (champion rank) | Who | Oct loans | Default rate | Median LTV | No bureau history | Defaulters in band | Action |
|---|---|---|---|---|---|---|---|
| 🔴 Red | Top 5% risk | 4,918 | 40.89% | 83.9 | 34.49% | 2,011 | Senior underwriter review; ask for a higher down payment / lower LTV; verify income and address |
| 🟠 Amber | Next 15% (5–20%) | 14,755 | 32.58% | 82.0 | 66.34% | 4,807 | Document check, plus a pre-EMI reminder call before the first due date |
| 🟢 Green | Remaining 80% | 78,691 | 20.73% | 74.7 | 48.63% | 16,312 | Standard process |

Amber is mostly **new-to-credit** (66.34% without bureau history) with high LTV. This is the segment where the bureau score cannot help and LTV is the lever (Day 2: no-history default 14.28% at LTV ≤60 vs 29.69% at 85–90).

### Review workload (ASSUMPTION: 26 working days a month, a 6-day branch week; confirm with the lender)
| | Red only | Red + Amber |
|---|---|---|
| **Pilot** (half of each band is reviewed, half is the control) | ~95 files / day | ~378 files / day |
| Full rollout (every file in the band) | ~189 files / day | ~757 files / day |

The pilot needs half the reviewers that a rollout would. Before month 2, check that the credit team can absorb ~378 reviews a day without slowing disbursal; if not, review a random sample of Amber files and re-check the power below.

<!-- trust:start -->
## Trust: reason codes and fairness (champion, October)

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

## Pilot power: is one month enough? (`notebooks/08_pilot_power.py` → `data/pilot_power.json`)
Design: each month the champion ranks new loans; files in the pilot band are split **50/50 at random** into *reviewed* vs *standard*. Outcome = first-EMI default, counted for every randomised file (intention-to-treat). Test: two-sided two-proportion z-test, α = 0.05, power = 80%. Volumes are October 2018 in this dataset; the lender's real volume will differ.

| Pilot | Files / month | Default rate (no review) | Break-even prevent | Files per arm to detect break-even | Months needed | Smallest drop detectable after 1 / 2 / 3 months |
|---|---|---|---|---|---|---|
| 🔴 Red 5% (month 1) | 4,918 | 40.89% | 9.37% | 2,543 | 1.03 | 9.53% / 6.75% / 5.52% |
| 🔴+🟠 Red + Amber 20% | 19,673 | 34.66% | 11.58% | 2,144 | 0.22 | 5.45% / 3.86% / 3.16% |

- **Red alone needs just over one month** (2,543 files per arm vs 2,459 available) to detect the break-even effect, so month 1 is a warm-up and the verdict comes after **month 2**.
- **Red + Amber detects the break-even effect within the first month.** Months 2–3 are for checking that the effect holds, and for later DPD, not for sample size.
- If the true prevent rate is the base 30%, it shows up with only 236 (Red) / 301 (Red + Amber) files per arm.
- **Assumption:** a review that prevents x% of a defaulter's loss is tested as an x% relative drop in the default rate. If reviews work by lowering the loss on loans that still default (e.g. a lower LTV), the default-rate test understates them, so track ₹ loss per file as a second outcome.
- Cross-check: Cohen's h formula gives 2,542 / 2,142 per arm (same answer).

### Go / no-go rule (decided before the pilot starts)
**GO (scale review) only if the lower 95% confidence limit of the measured prevent rate is above break-even** (11.6% for Red + Amber; 9.4% for Red alone). "There is some effect" is not enough: the review must pay even at the low end of what the pilot shows. This is a stricter test than the table above, so it needs more files:

| True prevent rate | Red 5%: files per arm (months of cohorts) | Red + Amber 20%: files per arm (months of cohorts) |
|---|---|---|
| 15% | 6,341 (2.58) | 21,557 (2.19) |
| 20% | 1,767 (0.72) | 3,519 (0.36) |
| 30% (base) | 464 (0.19) | 721 (0.07) |

(α = 0.025 one-sided, which equals a two-sided 95% CI; power 80%; log risk-ratio test. Checked by simulating 20,000 pilots per row: power 0.80–0.81; if the true prevent equals break-even, GO happens only 2.4% of the time, as intended.)

- **Phased pilot (the locked plan: month 1 = Red only, months 2–3 = Red + Amber):** simulated power of the GO rule on the pooled estimate (20,000 pilots) is **0.82 if the true prevent is 15%**, 1.00 at 20% or more, and 0.02 if it only equals break-even. A 4th month raises the 15% case to 0.93.
- **Why 3 months:** only a 3-month Red + Amber pilot can pass GO when the true effect is a modest 15%. A real but small effect is the case that matters most.
- **Outcome lag (~1 month):** first-EMI default is known only after the first EMI falls due, about a month after disbursal. *Assumption: the dataset has no due dates, so confirm the gap with the lender.* So the month-3 cohort can be read at about the **end of month 4**: an interim read after month 2 (month-1 cohort), and the GO / no-go decision at month 4.
- **If no-go:** keep the ranked queue for monitoring only, and test a different action (e.g. the LTV cap) instead of more reviews.

## Recommendations
1. **Deploy a monthly ranked queue** from the champion. Score each month's applications; Red + Amber = riskiest 20%. A rank-based queue keeps the workload fixed even when the default rate drifts (Day 4).
2. **Run the 3-month phased, randomised pilot** above: month 1 Red, months 2–3 Red + Amber, 50/50 split inside each band. GO only if the lower 95% limit of the measured prevent rate beats break-even (11.6% at 20%).
3. **Test an LTV cap for new-to-credit applicants inside the pilot**, e.g. a maximum LTV of 80 for "No bureau history". It is association-based, so test it before making it policy.
4. **Monitor and refresh.** Track the monthly default rate, score drift and calibration (the champion under-predicts October by 2.3–3.4 pp per decile). Retrain quarterly. Keep the state/branch views as monitoring only.
5. **Fairness guardrail.** Age, pincode and employee code stay out of the model. Report flag rate, flag precision and defaulters caught by age band monthly (rules and October baseline in *Trust* above).

## Limitations
- Only 3 months of disbursals (Aug–Oct 2018). The target is **first-EMI default**, not NPA or lifetime loss.
- Every ₹ figure depends on the assumptions above. The amount unit is assumed to be ₹.
- The champion's ranking power is modest (ROC-AUC 0.6216): 71% of defaulters fall outside a 20% queue.
- All findings are associations. Only the pilot can show the causal effect of a review.

## Appendix: XGBoost challenger by capacity (Day 5, `impact_results.json`)
Kept for comparison only; the decision uses the champion tables above.

| Review top | Files | Defaulters caught | **Net** |
|---|---|---|---|
| 5% | 4,918 | 2,096 (9.06%) | ₹0.69 cr |
| 10% | 9,836 | 3,861 (16.69%) | ₹1.20 cr |
| 20% | 19,673 | 6,981 (30.18%) | ₹2.00 cr |
| 30% | 29,509 | 9,894 (42.78%) | ₹2.71 cr |
| 50% | 49,182 | 15,016 (64.92%) | ₹3.74 cr |
| 70% | 68,855 | 19,103 (82.59%) | ₹4.18 cr |
| 100% | 98,364 | 23,130 (100.00%) | ₹3.82 cr |

XGBoost bands were Red 42.62% / Amber 33.11% / Green 20.52%; all-pessimistic −₹2.20 cr; break-even 12%.
