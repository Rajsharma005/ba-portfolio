# Session Log (Claude Code → chat)
Append-only. One entry per session: date | project/day | done | decisions + reasons | verified numbers | open questions | next step.


## 2026-12-07 | Project 01 (L&T) | Day 1 redo + Day 2 done
- **Done:** folders 04/06/16/25 created; `.venv` pip fixed (uv venv had no pip → installed pip 26.3); dataset swapped Dream Housing → L&T vehicle loan default (old work in `archive/01-loan-approval-dream-housing/`); Day 1 redo (profile, data dictionary, SCQA/KPI tree, cleaning log); Day 2 EDA (`notebooks/03_eda.ipynb`, 5 charts in `report/figures/`, `data/clean/loans_clean.csv` not in git); golden tests → `skills/risk-scorer/evals/` (p01a Dream Housing, p01 L&T); trackers renamed to "Vehicle Loan Early-Default Risk (L&T)", Day 1 + Day 2 = Yes; `blog/day2.md` drafted.
- **Decisions + reasons:** target framed as first-EMI early default, not NPA (NPA = 90+ DPD); ₹284.79 cr = exposure, not loss; out-of-time split Aug–Sep → Oct; score 0 = "No history" segment; signals ranked by effect size (n ≥ 1,000) because p ≈ 0 at this sample size; age/pincode/employee code not used as drivers.
- **Verified numbers:** 233,154 loans; default 50,611 (21.71%); no bureau history 116,950 (50.16%) default 23.13%; LTV ≤60 13.90% → 85–90 26.00% (no-history: 14.28% → 29.69%); enquiries 0 → 4+: 21.07% → 34.93%; State 13 30.66% vs State 10 17.56%; DOB fix 19,866 rows, age 18.0–69.1 (0 under 18, 0 over 75).
- **Open questions:** shift tracker dates (~4 days slipped)? Licence "Other" — check Kaggle page before public repo. Handoff open items (REA/artcraft, hosting, OneDrive move) untouched.
- **Next step:** Day 3 — out-of-time split, baselines (random + bureau band × LTV rule), Logistic Regression pipeline; metric = PR-AUC + recall at review capacity.

## 2026-12-07 (later) | Project 01 (L&T) | Review notes 1–7 re-check
- **Done:** re-read CLAUDE.md + CHAT_HANDOFF.md (no new changes since commit 60f7d2b). Verified all 7 notes are applied. Fixed 2 gaps: KPI-tree line now says "₹ exposure … exposure ≠ loss ≠ NPA" (note 1). Licence status added to README (note 7).
- **Decisions + reasons:** Kaggle description has no licence terms → raw data stays out of git, source attributed, repo stays private until Raj decides.
- **Verified numbers:** no change (see entry above).
- **Open questions:** public repo OK given unclear licence? Tracker dates shift (~4 days)?
- **Next step:** Day 3 — out-of-time split, baselines, Logistic Regression.

## 2026-12-07 | Project 01 (L&T) | Day 3 done — features, leakage check, baselines
- **Done:** `notebooks/04_baseline.ipynb` (out-of-time split Aug–Sep → Oct; 32 numeric + 3 categorical features; leakage checks; random vs bureau×LTV rule vs Logistic Regression; 500x bootstrap); chart `06_gains_top20.png`; README §4; cleaning log #14–17; tracker Day 3 = Yes; `blog/day3.md` draft.
- **Decisions + reasons:** review capacity 20% = ASSUMPTION (what-if lever later); headline = recall/precision @ top 20% + PR-AUC, not accuracy; coefficients of LTV/asset cost/amount not interpreted alone (collinear).
- **Verified numbers (Oct 2018 OOT, 98,364 loans, 23,130 defaulters):** LR ROC-AUC 0.6217, PR-AUC 0.3234, recall@20% 29.38% (6,796); rule 0.5861 / 0.2850 / 25.77% (5,960); random 0.502 / 0.2361 / 20.03%. Bootstrap PR-AUC gain LR−rule +0.0384 (95% CI 0.0348–0.0418). Max single-feature train AUC 0.5732 (LTV).
- **Open questions:** real review capacity of the lender (for Day 5 ₹ impact)? Tracker dates shift?
- **Next step:** Day 4 — XGBoost + time-aware tuning, threshold choice, grouped/SHAP importance.
