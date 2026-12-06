# Project 01 — Vehicle Loan Early-Default Risk: which two-wheeler loans should an NBFC flag before disbursal?

> Status: **Day 1 of 7 — Business & Data Understanding (redone on the new dataset, 7 Dec 2026).** Model, dashboard and ₹ impact come later.
> Every number below is computed by `notebooks/01_data_profile.py` (see `data/profile.json`).

## ⚠️ Scope note (read first)
- **Dataset swap:** The first version used Dream Housing Finance (614 rows, approval label only, no default). It could not support a risk claim, so it was replaced with the L&T vehicle-loan data. Old work: [`../archive/01-loan-approval-dream-housing/`](../archive/01-loan-approval-dream-housing/).
- **What the target means:** `loan_default` = 1 when the borrower **missed the first EMI on its due date**. This is an *early-default* signal. It is **not** NPA (RBI classifies an asset as NPA when it is overdue for more than 90 days). So we say "first-EMI default risk / NPA early warning", never "NPA prediction".
- **Units:** amounts are not labelled in the source. Values fit rupee two-wheeler loans (median disbursed 53,803), so ₹ is used as a **stated assumption**.

## 1. Business Understanding

### SCQA
- **Situation:** L&T Financial Services gives two-wheeler loans through dealers and branches across India. In this sample, **2,33,154 loans** were disbursed between **1 Aug and 31 Oct 2018**, worth **₹1,267.36 crore** in total (assuming ₹).
- **Complication:** **21.71% of borrowers (50,611) missed their very first EMI.** Those loans account for **₹284.79 crore (22.47%)** of the amount disbursed. Risk assessment is hard because **55.66% of applicants (1,29,785) have no usable bureau score**: 50.16% have no bureau history at all and the rest are "Not Scored". A bureau-score-only rule therefore cannot screen most of the book.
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
│   └── ₹ disbursed to first-EMI defaulters (baseline ₹284.79 cr = 22.47% of book, ₹ assumed)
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

## Next: Day 2 — cleaning + EDA (descriptive and diagnostic, insight-title charts)
