# Business Impact — Project 01 (Vehicle Loan Early-Default Risk, L&T)

> Source: `notebooks/06_business_impact.ipynb` → `data/impact_results.json`. Backtest on **October 2018 actual outcomes** (98,364 loans, 23,130 first-EMI defaulters, ₹553.64 cr disbursed, ₹134.90 cr exposure to defaulters).
> **Every ₹ figure rests on labelled ASSUMPTIONS (below).** Amounts are assumed to be ₹. Exposure ≠ loss ≠ NPA. Figures are for one month (October) and are not annualised.

## Big Idea
Rank every month's new loans with the model and review the top 20%. In October, under base assumptions, this is worth **₹1.22 cr more than reviewing a random 20%** and **₹0.53 cr more than the bureau × LTV rule**. Whether reviewing pays *at all* depends on two numbers the lender must measure: **how much a defaulter finally costs (LGD)** and **how much a review actually prevents**. So the next step is a pilot, not a full rollout.

## SCQA
- **Situation:** 2,33,154 two-wheeler loans; 21.71% missed the first EMI; half the applicants have no bureau history.
- **Complication:** The bureau score alone cannot screen the book. The model's signal is real but modest (Oct ROC-AUC 0.6337).
- **Question:** Who should underwriting review, and is it worth the cost?
- **Answer:** Send a monthly top-20% queue for review. Run a 2–3 month controlled pilot to measure the prevention rate. Scale review up or down from the measured numbers.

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
- **Biggest unknowns:** LGD and prevent. Each moves the 20% result by about ₹3.8 cr, and the pilot measures prevent directly.
- **Review cost:** ₹300 per file may overstate the cost if existing staff absorb the reviews.
- **Where to find real numbers:** NBFC annual reports and investor decks (credit cost, write-offs), and the lender's own collections data.

## Result by review capacity (XGBoost ranking, base assumptions, October)
| Review top | Files | Defaulters caught | Loss avoided | Good margin lost | Review cost | **Net** |
|---|---|---|---|---|---|---|
| 5% | 4,918 | 2,096 (9.06%) | ₹0.97 cr | ₹0.14 cr | ₹0.15 cr | **₹0.69 cr** |
| 10% | 9,836 | 3,861 (16.69%) | ₹1.79 cr | ₹0.29 cr | ₹0.30 cr | **₹1.20 cr** |
| 20% | 19,673 | 6,981 (30.18%) | ₹3.21 cr | ₹0.62 cr | ₹0.59 cr | **₹2.00 cr** |
| 30% | 29,509 | 9,894 (42.78%) | ₹4.56 cr | ₹0.96 cr | ₹0.89 cr | **₹2.71 cr** |
| 50% | 49,182 | 15,016 (64.92%) | ₹6.86 cr | ₹1.65 cr | ₹1.48 cr | **₹3.74 cr** |
| 70% | 68,855 | 19,103 (82.59%) | ₹8.59 cr | ₹2.34 cr | ₹2.07 cr | **₹4.18 cr** |
| 100% | 98,364 | 23,130 (100.0%) | ₹10.12 cr | ₹3.35 cr | ₹2.95 cr | **₹3.82 cr** |

### Model value at the same capacity (base assumptions)
| Approach | Net @10% | Net @20% | Net @30% |
|---|---|---|---|
| Random | ₹0.38 cr | ₹0.78 cr | ₹1.12 cr |
| Rule: bureau band × LTV | ₹0.82 cr | ₹1.48 cr | ₹2.21 cr |
| Logistic Regression | ₹1.17 cr | ₹1.95 cr | ₹2.60 cr |
| XGBoost (final) | ₹1.20 cr | ₹2.00 cr | ₹2.71 cr |

XGBoost minus random: ₹0.82 / ₹1.22 / ₹1.60 cr. XGBoost minus rule: ₹0.38 / ₹0.53 / ₹0.51 cr.

## What decides the answer (sensitivity at 20% capacity; one lever moved at a time)
| Lever | Net if low | Net if high | Swing |
|---|---|---|---|
| lgd | ₹0.08 cr | ₹3.93 cr | ₹3.85 cr |
| prevent | ₹0.40 cr | ₹4.14 cr | ₹3.75 cr |
| lost_good | ₹2.31 cr | ₹1.38 cr | ₹0.93 cr |
| review_cost | ₹2.40 cr | ₹1.61 cr | ₹0.79 cr |
| margin | ₹2.24 cr | ₹1.69 cr | ₹0.54 cr |

- **LGD and prevent dominate.** Each moves the 20% result by about ₹3.80 cr; the other three levers move it by less than ₹1 cr.
- **All levers pessimistic:** reviewing the top 20% **loses ₹2.20 cr**, and the best choice is to review nobody. **All optimistic:** it gains ₹8.18 cr.
- **Break-even:** with other levers at base, review at 20% pays as long as it prevents **≥ 12%** of a flagged defaulter's loss (XGBoost ranking, Day 5). With the deployed logistic champion it is **≥ 11.6%** at 20% and **≥ 9.4%** for Red 5% (`notebooks/08_pilot_power.py`).
- Under base assumptions the net curve peaks at reviewing **76%** of loans (₹4.20 cr). Even random review is positive in the base case, which tells us the assumptions, not the model, set the "how much" answer. That is why the capacity must come from a pilot.

## Decision rules (rank within each month; no cutoff tuned on October)
| Band | Who | Oct loans | Default rate | Median LTV | No bureau history | Action |
|---|---|---|---|---|---|---|
| 🔴 Red | Top 5% risk | 4,918 | 42.62% | 82.4 | 29.89% | Senior underwriter review; ask for a higher down payment / lower LTV; verify income and address |
| 🟠 Amber | Next 15% (5–20%) | 14,755 | 33.11% | 83.9 | 66.87% | Document check, plus a pre-EMI reminder call before the first due date |
| 🟢 Green | Remaining 80% | 78,691 | 20.52% | 74.8 | 48.81% | Standard process |

*Table above = bands by the XGBoost challenger (Day 5). Since 11 Dec 2026 the deployed score is the logistic champion, so the dashboard and the pilot use these bands (October, same 5% / 15% cuts):*

| Band (logistic champion) | Oct loans | Default rate | Median LTV | No bureau history | Defaulters in band |
|---|---|---|---|---|---|
| 🔴 Red | 4,918 | 40.89% | 83.9 | 34.49% | 2,011 |
| 🟠 Amber | 14,755 | 32.58% | 82.0 | 66.34% | 4,807 |
| 🟢 Green | 78,691 | 20.73% | 74.7 | 48.63% | 16,312 |

Amber is mostly **new-to-credit** (66.87% without bureau history) with high LTV. This is the segment where the bureau score cannot help and LTV is the lever (Day 2: no-history default 14.28% at LTV ≤60 vs 29.69% at 85–90).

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
1. **Deploy a monthly ranked queue.** Score each month's applications and send the top 20% for review (Red + Amber). A rank-based queue keeps the workload fixed even when the default rate drifts (Day 4).
2. **Run a controlled pilot for 2–3 months.** Randomly split Red + Amber files into "reviewed" and "standard" groups. Compare first-EMI default and later DPD between the two. This measures the real *prevent* rate, which must be **≥ 11.6%** (logistic champion) for 20% review to pay under base assumptions. Sample size: see *Pilot power* below.
3. **Test an LTV cap for new-to-credit applicants inside the pilot**, e.g. a maximum LTV of 80 for "No bureau history". It is association-based, so test it before making it policy.
4. **Monitor and refresh.** Track the monthly default rate, score drift and calibration (October was under-predicted by about 2.5–4 pp). Retrain quarterly. Keep the state/branch views as monitoring only.
5. **Fairness guardrail.** Age, pincode and employee code stay out of the model. Report default and flag rates by age band monthly.

## Limitations
- Only 3 months of disbursals (Aug–Oct 2018). The target is **first-EMI default**, not NPA or lifetime loss.
- Every ₹ figure depends on the assumptions above. The amount unit is assumed to be ₹.
- The model's ranking power is modest (ROC-AUC 0.6337). Most defaulters fall outside any small review queue.
- All findings are associations. Only the pilot can show the causal effect of a review.

> **Note on +₹1.22 cr vs +₹1.24 cr (model vs random, 20%, base).** The notebook compares the model with one seeded random draw (random net ₹0.78 cr → gain ₹1.22 cr). The Power BI dashboard uses the *expected value* of random review (₹0.76 cr → gain ₹1.24 cr). Both are correct; headlines say "≈ ₹1.2 cr/month" so one number appears everywhere.
