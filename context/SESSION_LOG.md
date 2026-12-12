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

## 2026-12-07 | Project 01 (L&T) | Day 4 done — XGBoost + time-aware tuning
- **Done:** `notebooks/05_model_tuning.ipynb` (LR C grid + 24 XGB configs tuned Aug→Sep; refit Aug–Sep; single Oct test; bootstrap XGB−LR; capacity table 5–50%; decile calibration; grouped permutation importance); chart `07_grouped_importance.png`; `data/clean/oct_scores.csv` (not in git) for Day 5/6; README §5; cleaning log #18–20; tracker Day 4 = Yes; `blog/day4.md`.
- **Decisions + reasons:** final = XGBoost via pre-set rule (bootstrap CI of PR-AUC gain > 0); LR kept as explainable challenger; scores used for ranking only (Oct under-predicted 2.5–4 pp per decile due to base-rate drift).
- **Verified numbers (Oct OOT):** XGB ROC-AUC 0.6337, PR-AUC 0.3352, recall@20% 30.18% (6,981/23,130), precision 35.49%; LR 0.6216 / 0.3242 / 29.48% (6,818); gain PR-AUC +0.0109 (CI 0.0079–0.0137), recall +0.68 pp (CI 0.29–1.12). XGB train PR-AUC 0.3839. Top group LTV & loan size 0.0459 (32%).
- **Open questions:** Raj to confirm XGB vs LR for the deck (accuracy vs explainability); real review capacity; ₹ assumptions for Day 5 (recovery rate, margin per good loan, cost of a review).
- **Next step:** Day 5 — ₹ trade-off by capacity, decision rules, recommendations, golden tests.

## 2026-12-07 | Project 01 (L&T) | Day 5 done — business translation
- **Done:** `notebooks/06_business_impact.ipynb` (October backtest on actual outcomes; 5 labelled assumptions with ranges; net ₹ by capacity 0–100%; model vs rule vs random; sensitivity; break-even; Red/Amber/Green bands); `impact.md`; chart `08_net_value_by_capacity.png`; README §6; golden tests 6–7 (+ evals copy); cleaning log #21–23; tracker Day 5 = Yes; `blog/day5.md`.
- **Decisions + reasons:** XGB confirmed final by Raj; ₹ via backtest not probabilities (calibration drift); rank-based bands (Red top 5%, Amber 5–20%); recommend 2–3 month controlled pilot because LGD + prevent decide the sign.
- **Verified numbers (Oct, base, ₹ assumed):** net at 20% review ₹2.00 cr; XGB − random +₹1.22 cr; XGB − rule +₹0.53 cr; pessimistic −₹2.20 cr, optimistic ₹8.18 cr; break-even prevent 12%; base curve peaks at 76% (₹4.20 cr) — assumption-driven. Red 4,918 loans 42.62% default; Amber 14,754 33.11% (66.87% no history); Green 78,692 20.52%.
- **Open questions:** real LGD / review cost / capacity from any lender source? Tracker dates shift?
- **Next step:** Day 6 — Power BI (What / Why / What next + capacity & assumption what-if). Needs Power BI Desktop on Raj's PC.

## 2026-12-07 | Project 01 (L&T) | Day 6 prep (Power BI) + assumption review
- **Done:** `notebooks/07_export_powerbi.py` → `powerbi/data/` (fact_loans 28.3 MB + fact_oct_scores 7.7 MB, not in git; 6 ref tables; `expected_values.json` with asserts against notebook results); `powerbi/measures.dax` (what-if params: Capacity, LGD, Prevent, Margin, LostGood, ReviewCost; net ₹, random benchmark, dynamic title); `powerbi/DASHBOARD_SPEC.md` (3 pages + drill-through + tooltips + bookmarks + validation table). impact.md: assumption review note. Tracker Day 6 = Partial.
- **Correction to Day 5 entry:** band counts are Red 4,918 / Amber **14,755** / Green **78,691** (Day 5 notebook used floor instead of round(N × 20%); fixed to the capacity-table convention; default % unchanged 42.62 / 33.11 / 20.52).
- **Decisions + reasons:** risk_rank stored as integer so DAX reproduces Python exactly (k = round(N × capacity)); random benchmark in DAX = expected value (0.76 cr at 20%) vs notebook single seeded draw (0.78).
- **Verified numbers:** see `powerbi/data/expected_values.json` (net 20% base 2.00 cr; flagged 19,673; caught 6,981; recall 30.18%).
- **Open questions:** no public India two-wheeler LGD found (web search 7 Dec) — ranges stay judgement; Raj to build .pbix in Power BI Desktop.
- **Next step:** Raj builds .pbix from the spec and checks it against expected_values.json; then Day 7 case study + publish.

## 2026-12-07 | Project 01 (L&T) | Power BI Modeling MCP setup
- **Done:** verified `@microsoft/powerbi-modeling-mcp` v1.0.1 (Microsoft maintainers, repo microsoft/powerbi-modeling-mcp); Node v26.14.0. Added MCP `powerbi-modeling` (local scope) via PowerShell: `cmd /c npx -y @microsoft/powerbi-modeling-mcp@latest --start` → Connected. Committed `powerbi/model_setup.tmdl` + CHAT_HANDOFF entries.
- **Decisions + reasons:** add via PowerShell, not Git Bash (Git Bash rewrites `/c` → `C:/`, connection timed out).
- **Verified numbers:** none new.
- **Open questions:** .pbix not yet saved inside `01-loan-approval-npa-risk/powerbi/` (PBIDesktop running). dim_ltv_band / dim_bureau_band exist only if model_setup.tmdl was applied.
- **Next step:** restart Claude Code → MCP tools load → clean relationships + DAX validation vs expected_values.json (pass/fail table).

## 2026-12-07 | Project 01 (L&T) | Power BI model validated via MCP
- **Done:** EULA accepted by Raj; connected Power BI Modeling MCP to `01-loan-approval-npa-risk.pbix` (Desktop, port 50890). Deleted 2 auto-detected ref relationships (ref_model_comparison→ref_capacity_table on `flagged`; ref_sensitivity↔ref_assumptions on `lever`). Created missing `rel_oct_scores_loans` (fact_oct_scores↔fact_loans on uniqueid, 1:1, both). Kept rel_ltv_band, rel_bureau_band (+ system auto date table on disbursal_month). `_Measures` has 24 measures in folders 01–05 with format strings; 6 what-if tables present.
- **Validation (DAX vs expected_values.json, defaults Capacity 20 / LGD 25 / Prevent 30 / Margin 8 / LostGood 10 / ReviewCost 300): 19/19 PASS.** Loans 233,154; default 21.71%; exposure 284.79 cr; Aug/Sep/Oct 21.57/19.19/23.51%; No history 23.13%; LTV ≤60 13.90% / 85–90 26.00%; Oct 98,364; flagged 19,673; caught 6,981; recall 30.18%; net 2.00 cr; random 0.76 cr; over random +1.24 cr (DAX expected-value benchmark; notebook seeded draw gives +1.22); bands 4,918/14,755/78,691 at 42.62/33.11/20.52%.
- **Decisions + reasons:** headline stays "+₹1.22 cr vs random" (notebook number); the DAX card shows +1.24 because random is expected value, not one seeded draw — note this on the dashboard tooltip. LTV 90–95 band n = 883 (< 1,000) → Small Segment Flag.
- **Open questions:** Raj must Ctrl+S in Power BI to persist MCP changes. Turn off Auto date/time + Autodetect relationships in Options.
- **Next step:** visuals for Page 1–3 per DASHBOARD_SPEC.md (manual in Desktop, or PBIP/PBIR automation), then Day 7 (Excel, PDF, INTERVIEW_PREP, power calc).

## 2026-12-07 | Project 01 (L&T) | Power BI visuals via PBIP/PBIR
- **Done:** Raj saved as PBIP (PBIR). `powerbi/build_report.py` generates 5 pages / 39 visuals (1 What, 2 Why, 3 What next, hidden Branch drill-through, hidden Tooltip page) + custom theme; validated against Microsoft PBIR JSON schemas (visualContainer 2.4.0, page 2.1.0): 47 files, 0 errors (negative test caught 3/3 injected errors). report.json 3.4.0 schema not public → not schema-checked. Installed into `.Report` with Desktop closed.
- **Bug fixed:** `enquiries_capped` (values 0,1,2,3,"4+") had been auto-typed Int64 by Desktop → "4+" rows broken. TMDL changed to string (M step `type text`, summarizeBy none). Needs a Refresh in Desktop; then re-check 0 enquiries 21.07% / 4+ 34.93%.
- **Decisions + reasons:** PBIP is now the source of truth (git-diffable); .pbix not committed (stale binary). Visuals reference measures only — no typed numbers except verified headline/titles. Bookmarks + zero reference line deferred until pages open cleanly.
- **Open questions:** does Desktop render every visual (slicer 'Single' mode, dashed line style, tooltip binding)? Fix from Raj's screenshots.
- **Next step:** Raj opens .pbip → Refresh → screenshots of 3 pages; then bookmarks, then Day 7.

## 2026-12-07 | Project 01 (L&T) | Power BI round 2 — performance + visual fixes
- **Done:** reviewed Raj's 5 screenshots (`powerbi/ss/`). Page 3 capacity curve was blank because the measures took ~10.3 s (100% formula engine, 435 MB). Added hidden calculated table `cap_curve` (101 rows: k, n_flagged, caught, def_amt, good_amt per capacity) and rewrote Flagged Loans / Defaulters Caught / Loss Avoided / Good Margin Lost as LOOKUPVALUE on it → 16 ms. Small Segment Flag now returns "OK · n ≥ 1,000" instead of blank. measures.dax synced. Visual fixes in build_report.py: cards without K units, linear lines, LTV legend title + colours, what-if slicers preset to base values, sensitivity totals off, tooltip word-wrap, subtitle on Model-vs-random card.
- **Verified numbers (DAX after change):** flagged 19,673; caught 6,981; recall 30.18%; net 2.00 cr; random 0.76; over random 1.24; curve 5% 0.69 / 50% 3.74 / 76% 4.20 / 100% 3.82 (= Day 5). cap_curve 5% = 4,918 loans, 2,096 caught (Red band). Enquiries 4+ = 34.93% renders after type fix.
- **Decisions + reasons:** pre-computed curve instead of per-point rank filters (FE-bound); levers stay live because they only multiply the pre-computed sums. Capacity measures now ignore other fact_oct_scores filters (page 3 has none) — documented in measures.dax.
- **Next step:** Raj reopens .pbip → screenshot page 3; then bookmarks (Base / Pessimistic −2.20 / Optimistic) and Day 7.

## 2026-12-07 | Project 01 (L&T) | Power BI round 3 — Executive Brief + scenarios (chat review 15:10)
- **Done:** read CHAT_HANDOFF 15:10 (review was on the 14:58 screenshots; bugs 1, 4 (units), 5, 6, 7 were already fixed in round 2). Model via MCP: `Scenario` table (Base/Pessimistic/Optimistic/Custom, values from ref_assumptions/impact.md), lever Value measures follow the scenario (Custom = sliders), `WF_Step` + `[WF Value (₹ cr)]`, `[Active Assumptions]`, ₹ format strings (₹1,267 cr etc.). Report: new Page 0 Executive Brief (headline, 3 hero cards, ₹ waterfall, synced scenario buttons, decision box), page navigator on pages 0–3, Page 1 month as columns from 0 (Oct highlighted), Page 3 headline "≈ ₹1.2 cr", scenario buttons on Page 3. Theme: value-axis gridlines off (templates/powerbi_theme.json). impact.md: note on 1.22 vs 1.24. 64 files, 0 schema errors.
- **Verified numbers (DAX):** net @20% Base 2.00 / Pessimistic −2.20 / Optimistic 8.18 cr (= impact.md); waterfall total = net in all 4 scenarios; flagged 19,673.
- **Decisions + reasons:** scenario table instead of bookmarks (bookmark JSON is fragile and not DAX-testable); one headline number "≈ ₹1.2 cr" (1.22 notebook draw vs 1.24 expected value). Raj asked about Claude Design → use it later for the website/mobile Executive Brief, not for the .pbip.
- **Deferred:** mobile layout, sparklines/deltas on KPI cards, rule line on capacity curve, dashboard PNGs to report/figures/.
- **Next step:** Raj opens .pbip → screenshots of Page 0 and 3 → fix → Day 7.

## 2026-12-07 | Project 01 (L&T) | Power BI round 4 — self-screenshots + slider fix
- **Done:** Raj asked Claude to take screenshots itself → PowerShell helper (CopyFromScreen + mouse click on page tabs/buttons; scratchpad `pbi_shot.ps1`). Verified in Desktop: Page 0 renders; Pessimistic button → net −₹2.20 cr live in waterfall + cards; Page 3 curve renders, scenario synced, NoFilter on capacity slider works. Slider default bug: learned Desktop's own format by setting one slider and saving (data.numericStart "20D" + general.filter Comparison Equal "20D") → applied to all 6 sliders; now show 20/25/30/8/10/300. Page navigator hides hidden pages (pages.showHiddenPages false). Page 0 layout filled to full height. Dashboard PNGs saved: report/figures/dashboard_p0_brief, p1_what, p2_why, p3_whatnext.
- **Known cosmetic:** slider knob drawn at the left until first touch (value box is correct). LTV legend title shortened in build_report.py — installs on next round.
- **Next step:** Day 7 — Excel workbook, PDF report, INTERVIEW_PREP.md, pilot power calc.

## 2026-12-07 | Project 01 (L&T) | Power BI Page 4 (How — model) + Page 5 (Method)
- **Done:** build_report.py adds Page 4 "How (model)" (PR-AUC ladder bar from ref_model_comparison, "Kyun XGBoost?" + honest-limits text, 4-model comparison table, capacity 5–50% table) and Page 5 "Method" (7 pipeline steps, leakage guard, ref_assumptions table, limitations). All text numbers taken from verified SESSION_LOG entries (Day 2–5). 83 files, 0 schema errors; installed; Desktop reopened.
- **Open:** screenshots of Pages 4–5 not yet taken (Raj was using the browser; did not steal focus). Pages 4–5 PNGs → report/figures/ when Raj is away from the PC for a minute.
- **Next step:** screenshots 4–5 → Day 7 (fresh session).

## 2026-12-07 | Project 01 (L&T) | KPI status colours + action text
- **Done:** 13 DAX measures via MCP (folder KPI Status): benchmark-based status (good/watch/bad/neutral) for Default rate, Recall, Net value, Model-vs-random; colour hex + ▲●▼ icon action text as card subtitle; Page 0 "Abhi kya karein (live)" detailed action card. build_report.py card() wires them automatically (KPI_STATUS map). 84 files, 0 schema errors; model saved to TMDL; installed.
- **Decisions + reasons:** colour only where a benchmark exists (Loans/Disbursed/Exposure stay neutral); cyan/amber/coral + icon instead of red/green (colour-blind safe, on-brand). Thresholds ±2 pp, 1.3×, ±₹0.25 cr are Raj-approved choices → must be listed on Page 5 / PDF as assumptions.
- **Verified:** Base net 2.00 good; Pessimistic −2.20 bad (over random +0.39 good); Optimistic 8.18 good; recall lift 1.51× good.
- **Open:** screenshots of Pages 0/3/4/5 with colours not taken (Raj was using the PC). Constructive note to Raj: dashboard is now FROZEN — next is Day 7.

## 2026-12-07 | Project 01 (L&T) | Design sprint step 1 — designed background + legend
- **Decision (Raj):** chase design perfection on Project 1 even if plan slips; agreed a 5-item Definition of Done + 1-day timebox (background · Card(new) with vs-benchmark label · SVG icons/sparkline · less text · final QA + mobile). Becomes the template for all 25 projects.
- **Done:** build_report.py draws a 1920x1080 glass-panel background per page from the visuals' own coordinates (PIL; cyan glow, 24 px dot grid, header rule, rounded panels + shadow), registers bg_<page>.png as RegisteredResources images, sets page background (schema-verified: background.image + ResourcePackageItem), makes visuals transparent. KPI colour legend on pages 0/1/3. 87 files, 0 schema errors; verified in Desktop (Pages 0 and 3 render correctly).
- **Reference:** Raj shared a screenshot of Bas Dohmen's video list (Downloads PDF) — titles used only as a checklist, contents not watched.
- **Open (next sprint steps):** scenario buttons still white (off-brand); slider knob drawn at left until touched; Card(new) + reference label; SVG sparkline; trim text; screenshots → report/figures.

## 2026-12-07 | Project 01 (L&T) | Paused (Raj going home)
- **State:** sprint step 1 done + committed (c2f85be, not pushed). Working tree has Desktop-save normalised visual.json files (schema 2.15.0 / key order) — not user edits; next `build_report.py --install` regenerates them.
- **Next step:** Sprint step 2 — Card(new) with "vs benchmark" reference label + dark/cyan scenario buttons (learn JSON via Desktop-save once; needs a 2-min no-touch window). Then steps 3–5, then Day 7.

## 2026-12-11 | Project 01 (L&T) | Dashboard redesign concept + Design SOP
- **Ask (Raj):** humanise the dashboard, far more creative storytelling (reference: an airline dashboard screenshot), English on the dashboard.
- **Done:** HTML/PNG mockup of Page 0 at powerbi/design/concept_p0.{html,png}: headline "Catch nearly 1 in 3 first-EMI defaulters by checking just 1 in 5 new loans"; 100-borrower icon array (natural frequencies); "The ask" pilot box; ₹ bridge + break-even; 4 borrower profiles vs 21.7% average. Added Dashboard Design SOP as section 7 of context/PROCESS_SOP.md (8 steps, humanising patterns, QA checklist).
- **Self-review fixes:** "1 in 4" was wrong for the overall 21.7% (≈ 1 in 5) → now labelled October 23.5%; "per month" → "October test month"; text contrast #6E7680 (3.9:1, fails) → #8A919A (5.6:1); "will pay" figures #3A4048 (1.7:1) → #646C76 (3.4:1).
- **Verified (code, fact_*.csv):** per 100 Oct loans: 23.51 defaulters → 24; caught in top 20 = 7.10 → 7; random 4.70 → 5; missed 17. Precision top 20% 35.49%. Waterfall 3.21 − 0.62 − 0.59 = 2.00. Break-even prevent rate 11.3% (base). Profiles: no history & LTV ≥85 29.60% (n 16,160); any overdue account 27.12% (27,243); no history 23.13% (1,16,950); very-low-risk bureau 15.81% (50,728); self-employed 22.77%, salaried 20.35%.
- **Decisions:** keep dark brand (CLAUDE.md) over the reference's light theme; borrow its hero + callout + icon-chip + pill ideas, reject smoothed curves / donut / "2K" rounding / decorative photo.
- **Open:** Raj to run a 10-second stakeholder test on the mockup; then build Page 0 in Power BI (icon array via DAX SVG), then other pages in English. Schedule: redesign ≈ 1–1.5 days; Day 7 shifts.

## 2026-12-11 | Project 01 (L&T) | Stakeholder feedback on concept (VP Risk view)
- **Feedback (pasted by Raj):** strong, trusted because of honest limits. Pushbacks: (1) ~20k pre-disbursal reviews/month = heavy ops load, dealer speed; (2) 1.51× is modest — why XGBoost over 2–3 simple rules? Nitpick: define Red + Amber on screen.
- **Changes:** "The ask" is now a phased pilot — month 1 Red only (riskiest 5%, ~190 files per working day), add Amber (next 15%) if reviews don't slow disbursal; Red + Amber defined as riskiest 20%.
- **Verified (code, October, base assumptions):** per working day (26/month): 5% = 189, 10% = 378, 20% = 757 files. Net ₹ cr: XGB 5% 0.69 · 10% 1.20 · 20% 2.00. Break-even share of flagged good customers walking away: 42.3% at 20%, 59.4% at 5% (assumed 10%).
  Rules vs model at equal volume: "no history & LTV ≥85" 5,084 loans → 1,552 caught, net 0.39 vs XGB 2,147, net 0.70; "+ overdue account" 16,023 → 4,907, net 1.20 vs XGB 5,875, net 1.73; "+ bureau High/Very High" 17,354 → 5,295, net 1.29 vs XGB 6,287, net 1.83. Rule score top 20% net 1.48.
  **Honest:** logistic regression at 20% = 6,818 caught, net 1.95 vs XGB 6,981, net 2.00 → the model beats rules clearly, but XGBoost's edge over logistic is small (+163 defaulters, +₹0.05 cr).
- **Open:** decide whether to recommend logistic (scorecard, explainable, cheaper to maintain) as the deployable model with XGBoost as challenger → goes into INTERVIEW_PREP + Page 4.

## 2026-12-11 | Project 01 (L&T) | Decision: champion–challenger + staged capacity
- **Raj:** decide once using industry standard; no option menus.
- **Decision 1 — model:** Logistic regression = champion (deployed scorecard), XGBoost = challenger. Reason: industry practice for application scoring is explainable scorecards with ML as challenger (BoE 2024: 16% of UK firms use AI for credit risk, 19% planning; ECB 2025: where AI is used for scoring it is mainly tree-based) + model-risk/explainability needs (reason codes). Our gap is small: at 20% XGB net 2.00 vs LR 1.95 (+2.5%), +163 defaulters. Policy rule (our choice): a challenger replaces the champion only if it adds ≥10% net value at the operating point for 3 consecutive months.
- **Decision 2 — capacity:** unconstrained net-maximising capacity = 76% (Base) / 100% (Optimistic) / ~0% (Cautious: every review loses money) → the "optimum" is driven entirely by unvalidated assumptions (LGD, prevent rate). Under that uncertainty the robust choice is to buy information cheaply: start at Red 5% (worst case −₹0.47 cr vs −₹2.20 cr at 20%; base +0.69), measure the prevent rate, expand to 20% only if prevent ≥ 11.3%.
- **Verified (code):** optimum XGB Base 76% net 4.20; LR Base 77% net 4.13; Cautious best 1% (−0.08 XGB). 5%: XGB 0.69 / LR 0.65 base, −0.47 / −0.50 cautious.
- **Source check (11 Dec, after Raj pasted a second-opinion summary):** EBA innovation trends factsheet (Dec 2026) confirms creditworthiness assessment still relies mainly on supervised/traditional models → cite it. Claim "BoE/FCA 2026: ≤9% expect agents to approve/decline" NOT verified → do not cite. Decisions unchanged.

## 11 Dec 2026 (evening) | Project 01 · Day 6 Power BI | Page 0 built + all pages in English
- **Done:** Page 0 "Brief" built in Power BI from concept_p0 (icon array of 100 people as a DAX SVG, 4 borrower-profile SVG cards, the ask, ₹ waterfall, break-even card). Pages 1–5 translated to English (no Hinglish on dashboard). Page 4 now says champion = logistic, challenger = XGBoost, with the EBA Dec 2026 line and the swap rule. Larger table/text fonts on pages 4–5. Fresh screenshots dashboard_p0…p5 in report/figures.
- **Fixes:** TMDL \r\r\n line endings (script now writes bytes); DAX variable names `cells`/`avg` are rejected in this Desktop version → renamed svgCells/avgRate; long text cards clipped → replaced with number cards (Model Value over Random, Break-even Prevent %).
- **Decisions:** Number cards over sentence cards on Page 0 (sentences got cut off at 488 px; numbers read in 1 sec). Waterfall axis labels drop at this height → subtitle names the steps left to right.
- **Verified numbers (DAX in Desktop):** net ₹2.00 cr · +₹1.24 cr vs random · break-even 11.3% · recall lift 1.51× · Oct default 23.51% · Aug–Oct 21.71% · profiles 29.6% / 27.1% / 23.1% / 15.8%.
- **Open:** mobile layout for Page 0; waterfall step labels; .pbix not committed (Kaggle licence) → add `*.pbix` to .gitignore? (ask Raj). Push only after repo-private check.
- **Next:** Day 7 → Excel workbook, pilot power calc (impact.md), INTERVIEW_PREP, PDF, case study README, trackers.

## 11 Dec 2026 (late evening) | Project 01 · Day 6 | Page 0 shows the champion (CHAT_HANDOFF 16:40, tasks 1–6)
- **Done:** (1) `*.pbix` in .gitignore, committed + pushed (repo PRIVATE, checked with `gh repo view`). (2) `risk_rank_lr` added in 07_export_powerbi.py (stable sort on score_lr), `cap_curve_lr` calc table + 13 champion measures (folder "07 Champion (logistic)"); Page 0 cards, waterfall, lift, vs-random, break-even and the 100-people picture now use the logistic champion. (3) "What it is worth" = two cards: Month 1 · Red 5% ₹0.65 cr | Full pilot · top 20% ₹1.95 cr. (4) Footnote: logistic champion; XGBoost adds ₹0.05 cr at 20%, below the 10% swap rule. (5) Lift 1.47×. Page 3 curve now shows champion + challenger + random; Page 4 unchanged (both models). (6) Screenshots p0–p5 refreshed.
- **Verified (Python on fact_oct_scores.csv = DAX in Desktop):** LR 5%: 4,918 flagged, 2,011 caught, recall 8.69%, net ₹0.65 cr · LR 20%: 19,673, 6,818, 29.48%, net ₹1.95 cr, vs random +₹1.19 cr, lift 1.474×, break-even prevent 11.6%, per-100 caught 6.93 → "7" · XGB 20%: 6,981, net ₹2.00 cr (+₹0.05 cr = 2.6% over LR). expected_values.json unchanged after re-export.
- **Decision:** ties in score_lr (1,120 duplicate scores) broken by XGB order — deterministic, matches chat Claude's table exactly.
- **Open:** Page 3 Red/Amber band table is still ranked by XGBoost; the ask's Red 5% is by logistic → switch bands to the champion? (small change, numbers shift). Waterfall step labels still hidden at this height.
- **Next:** Day 7 → Excel workbook (live formulas).

## 11 Dec 2026 (~17:05) | Project 01 · Day 6 | Page 3 bands → logistic champion
- **Done:** band in 07_export_powerbi.py now cut on risk_rank_lr (5% / 15%). Page 3 band table subtitle "Ranked by the logistic champion". impact.md: champion band table added under the XGB one; DASHBOARD_SPEC updated; expected_values.json regenerated.
- **Verified (Python = DAX):** Red 4,918 · 40.89% · 2,011 defaulters (= LR caught at 5%) · Amber 14,755 · 32.58% · 4,807 (Red+Amber 6,818 = LR caught at 20%) · Green 78,691 · 20.73%. Median LTV 83.9 / 82.0 / 74.7; no bureau history 34.49% / 66.34% / 48.63%. Same code reproduces the old XGB table exactly (42.62/33.11/20.52, LTV 82.4, 29.89%).
- **Next:** Day 7 — Raj asked why Excel is needed before starting it.

## 2026-12-11 ~17:40 | Project 01 · Day 7 (start)
- **Decision:** Excel workbook SKIPPED for Project 01 (Raj chose option 2). Reason: no new insight; every number is already reproducible in Python + Power BI. Note: CLAUDE.md still lists Excel as a per-project deliverable, so the website Excel tab stays empty for P01 unless revisited.
- **Done:** pilot power calc → `notebooks/08_pilot_power.py`, `data/pilot_power.json`, new "Pilot power" section in impact.md; break-even text aligned to the champion (11.6% at 20%, 9.4% Red 5%).
- **Verified numbers** (α 0.05 two-sided, power 80%, 50/50 split, Oct volumes): Red 5%: p0 40.89%, break-even 9.37%, 2,543/arm, 1.03 months, MDE 9.53/6.75/5.52% after 1/2/3 months. Red+Amber 20%: p0 34.66%, break-even 11.58%, 2,144/arm, 0.22 months, MDE 5.45/3.86/3.16%. Cohen's h cross-check 2,542 / 2,142.
- **Open:** "prevent" mapped as relative default-rate drop (assumption stated); track ₹ loss per file as a second outcome.
- **Next:** INTERVIEW_PREP.md → 5–6 page PDF → README case study → trackers.

## 2026-12-11 ~18:30 | Project 01 · Day 7 (INTERVIEW_PREP)
- **Done:** 59de176 pushed. `INTERVIEW_PREP.md` (30-sec pitch, 12 Qs from the handoff, pilot decision rule, traps). impact.md: "Go / no-go rule" subsection + outcome lag timeline.
- **Decision rule (Raj):** GO only if the lower 95% CI limit of prevent > break-even (11.6% Red+Amber; 9.4% Red). Stricter than the earlier "any effect" power calc, so sample size recomputed (log risk-ratio, α 0.025 one-sided, power 80%).
- **Verified:** files/arm (months of cohorts) — Red+Amber: true prevent 15% → 21,557 (2.19), 20% → 3,519 (0.36), 30% → 721 (0.07). Red: 6,341 (2.58) / 1,767 (0.72) / 464 (0.19). Simulation (20k pilots): power 0.80–0.81; at true = break-even GO rate 2.4%. → 3-month pilot is justified by the 15% case.
- **Lag:** first-EMI outcome ~1 month after disbursal (assumption; dataset has no due dates — confirm with lender) → interim read end of month 2, GO/no-go end of month 4.
- **Champion sensitivity @20% (now in pilot_power.json):** base 1.95; LGD 0.04–3.86; prevent 0.36–4.07; all pessimistic −2.26 cr (Day 5 XGB figures were 0.08–3.93 / −2.20).
- **Next:** 5–6 page PDF → README case study → trackers.

## 2026-12-11 ~21:45 | Project 01 · Day 7 (PDF report)
- **Done:** 0dadaa1 pushed. 6-page PDF `report/Project01_Vehicle_Loan_Early_Default_Report.pdf` built by `report/build_pdf.py` (every number read from data/*.json or recomputed from powerbi/data CSVs; 6 new English, champion-based charts `report/figures/pdf_c*.png`). Reusable brand kit `templates/pdf_report.py` + fonts `templates/fonts/` (IBM Plex Sans, JetBrains Mono; SIL OFL, licence files included). Dark brand theme (#0A0A0A, cyan).
- **Found + fixed:** the pilot power calc assumed Red + Amber from month 1, but the locked plan is phased (month 1 Red, months 2–3 Red + Amber). Simulated the phased design (pooled RR, GO rule at 11.6%): power 0.82 at true prevent 15%, 1.00 at 20%+, 0.02 at break-even; 4 months → 0.93 at 15%. Added to 08_pilot_power.py / pilot_power.json, impact.md, INTERVIEW_PREP (timeline now shows Red → Red + Amber), PDF pages 1 and 5.
- **PDF numbers checked against earlier verified values:** recall 29.48%, lift 1.474, net 20% ₹1.9522 cr, Red ₹0.6475 cr, random EV ₹0.7633 cr, over random ₹1.1888 cr, waterfall 3.18/−0.64/−0.59/1.95, bands as on Page 3.
- **Tooling:** pypdfium2 installed in .venv (renders PDF pages for visual QA). JetBrains Mono has no ₹ glyph → template draws ₹ in Plex.
- **Next:** README case study (Business Question → Data → Method → Dashboard → Decision → ₹ Impact) → trackers (shift dates).

## 2026-12-11 ~21:40 | Project 01 · Dashboard theme → light BI (handoff 21:25, tasks 1–5)
- **Done:** 94ef637 pushed. Tag `p01-dark-theme` = last dark version (on 94ef637). New `templates/powerbi_theme_light.json` (white canvas, dark text, labels 12 pt, axes 11 pt, titles 14 pt, bar inner padding 25%, lines 3 px, card values 26 pt). `build_report.py`: PALETTE config (good #1B7F3B, bad #C62828, watch #B26A00, grey #6B7280, highlight #1F4E79), light background PNGs (white + light-grey panels), `semantic_bars()` = bar colour from [KPI Color Default] (vs 21.71% average, ±2 pp amber) on bureau band, state, enquiries, branch; other bars grey + one blue highlight (P4 now highlights the logistic champion). Waterfall green/red/blue. `model_brief_measures.py`: KPI Color measures (all 7) + hero/profile SVGs in the light palette; profiles better-than-average = green.
- **Text fixes:** P4 "₹ figures use XGBoost ranking" → "Brief uses the champion; What next shows both"; P5 step 7 headline +₹1.19 cr (champion); P0 ask subtitle = GO rule.
- **Verified (DAX, unchanged):** loans 2,33,154 · default 21.71% · exposure ₹284.79 cr · LR net 5% 0.6475 / 20% 1.9522 · over random 1.1888 · break-even 11.58% · lift 1.474 · XGB net 2.0029 / over 1.2396. Bureau colours: Very Low/Low green, Medium/High/Very High red, Not scored/No history amber.
- **Caught:** (1) global label size 12 shrank card values → card-specific theme style. (2) model script rewrote cap_curve_lr.tmdl without lineageTags → restored from git, script now skips an existing table.
- **Open:** (a) 1920×1080 canvas on a 1366×768 laptop renders at ~56% (same as these screenshots), so 12 pt labels show at ~7 pt → recommend 1280×720 canvas in the template for Project 2+. (b) PDF report is still dark; CLAUDE.md now says PDF = light BI theme → switch templates/pdf_report.py next. (c) "Levers in use" text truncates at 11 pt.
- **Next:** PDF to light theme → README case study → trackers.

## 2026-12-11 ~22:20 | Project 01 · Dashboard polish sprint (after "is it professional?" → honest 7/10)
- **Done:** (1) tables formatted via display measures (2,33,154 · 40.89% · ₹0.04 cr), readable lever names (07_export now writes them; ref CSVs read as UTF-8). (2) P3 = champion everywhere (cards, title, band table + defaulters column); XGBoost only as the grey comparison line. (3) Sensitivity table recomputed for the champion in 07_export (LGD ₹0.04–3.86 cr, prevent ₹0.36–4.07 cr: matches pilot_power.json). (4) P2 LTV legend in words ("No bureau history" / "Has a bureau score"), signal chart = Top 8 filter. (5) P4/P5 paragraphs → short headed bullets; P4 capacity table now champion + "How to read it" (12,855 of 19,673 flagged repay ≈ 2 in 3). (6) P1 month chart uses the same benchmark colours as the rest of the page. (7) P0 waterfall shows step names; levers line fits.
- **Verified (DAX):** net 20% 1.9522, over random 1.1888, champion capacity 20% = 19,673 reviewed / 6,818 caught / recall 29.48%; Red 4,918 / 2,011 / 40.89%. Validator 97 files, 0 errors.
- **Caught:** "19.673" on cards looked like a locale bug; real cause = added subtitle pushed the value down and clipped the comma's tail. Removed the subtitle, no extra measures.
- **Open:** 1366×768 laptop scale (template canvas 1280×720 for Project 2+); PDF still dark + embeds the old dashboard screenshots.
- **Next:** PDF → light theme (re-embed new figures) → README case study → trackers.

## 2026-12-11 ~22:45 | Project 01 · PDF → light BI theme
- **Done:** templates/pdf_report.py now uses the dashboard palette (white page, dark text, blue #1F4E79 highlight, green/amber/red by benchmark, grey context); added `status_color()` (±2 pp = amber). Old colour names kept as aliases. build_pdf.py: bureau and enquiries charts coloured vs the 21.71% average with the key written in words; signals grey + one blue; XGBoost = grey, random = light grey dashed. Page 6 now embeds the new light dashboard screenshot.
- **Verified:** rebuild prints the same numbers (net 20% 1.9522, Red 5% 0.6475, over random 1.1888, recall 29.48%). Plex has no ▲●▼ glyphs in matplotlib, so the charts use words.
- **Next:** README case study → trackers. Pushes pending Raj's OK (1b119a7 + this commit).

## 2026-12-11 ~23:05 | Project 01 · README case study
- **Done:** pushed 1b119a7 + 999e1ef. README rewritten as the case study (Business question → Data → Method → Dashboard → Decision → ₹ impact → Limitations → Reproduce), champion numbers throughout. Old Day 1–5 README moved with `git mv` to WORKLOG.md (nothing deleted) + a note that its Section 6 XGBoost numbers are superseded.
- **Verified:** new `report/check_readme.py` recomputes 62 README numbers from the JSONs and fact_oct_scores.csv → 62/62 match (e.g. net 1.95 = 3.18 − 0.64 − 0.59, +₹1.19 cr vs random, +₹0.47 cr vs rule, Red 4,918 / 40.89%).
- **Decision:** README carries no "~190 files a working day" figure (no computed source; the dashboard ask text has it, open question whether to back it with a calc).
- **Next:** trackers (shift dates, Done = Yes) → Project 01 wrap-up (blog day 6–7 drafts, memory update).

## 2026-12-11 ~23:20 | Project 01 · Golden tests → champion
- **Done:** golden_tests.md rewritten in 3 sections (data/EDA 1–5 unchanged; model 6–7; ₹ translation 8–11) + traps. Champion numbers: recall 29.48% (6,818), net ₹1.95 cr = 3.18 − 0.64 − 0.59, +₹1.19 cr vs random, LGD swing ₹0.04–3.86 cr, pessimistic −₹2.26 cr, bands, break-even 11.6% / 9.4%, power 0.82. skills/risk-scorer/evals copy re-synced.
- **Verified:** check_readme.py now also checks golden_tests.md → README 62/62, golden 29/29.
- **Caught:** XGBoost's gain over the champion is +2.6% (2.0029 vs 1.9522), not "+2.5%" (that came from rounded 2.00/1.95). Fixed in INTERVIEW_PREP and build_report.py (dashboard picks it up at the next rebuild).
- **Next:** top-notch gaps: reason codes for Red files, model fairness by age band, review-capacity calc ("~190 files/day").

## 2026-12-11 ~23:15 | Project 01 · Sync audit (dashboard ↔ PDF ↔ docs)
- **Raj asked:** is everything synced after the dashboard changes? Grep audit found 5 stale places.
- **Fixed:** impact.md regenerated champion-first from JSON (XGBoost tables kept as a labelled appendix); expected_values.json Page 3 now champion (6,818 / 29.48%) + challenger line; DASHBOARD_SPEC.md rewritten to describe the code-built 6-page dashboard; measures.dax marked historical; build_report.py comment colours.
- **New, computed (08_pilot_power.py):** champion capacity table; all-optimistic ₹8.08 cr; peak at 77% (₹4.13 cr); workload at 26 working days (assumption): pilot Red ~95/day, Red+Amber ~378/day; rollout 189 / 757. The unsourced "~190 files a working day" was a rollout figure shown as the pilot ask; now "review half of Red, ~95 files a working day", read from JSON.
- **Bug found:** Net Value Random measure had no format → tooltip showed "1.37"; now ₹0.00 cr.
- **Rebuilt:** dashboard (97 files, 0 errors), P0/P3/P4 screenshots, PDF. Checks: README 62/62, golden 29/29.
- **Open:** README, P4 and INTERVIEW_PREP say logistic "gives reason codes", but none have been generated yet. Next task.

## 2026-12-11 ~23:55 | Project 01 · Reason codes + fairness + champion calibration (notebook 09)
- **Done:** notebooks/09_reason_codes_fairness.py refits the logistic champion (max score diff 0.0 vs oct_scores) →
  (a) reason codes for all 19,673 Red+Amber files (signal groups, ≥ 0.05 log-odds, additive check passes);
  (b) fairness by age band (report-only); (c) champion grouped importance (replaces XGBoost's on P2); (d) champion calibration + train/Oct PR-AUC.
- **Dashboard:** new page "5 Trust" (Method → 6); P2 importance title computed; P4 limits now champion. PDF p6 = Trust + method (still 6 pages). README/impact trust section generated by report/write_trust_section.py. Golden tests 12–14 (checked 40/40), README 62/62. Interview Q13–14.
- **Verified numbers:** Red top-3 reasons: LTV & loan size 69.87%, bureau 52.79%, overdue 46.32%; Amber: thin history 74.54%. Flag precision 32.84–36.40% across age bands; min pass ratio 0.969 (35–45); 18–25 default 25.58% but recall 27.20% vs 32.16% (45+). Champion: no overfit (PR-AUC train 0.2971 vs Oct 0.3242), under-predicts Oct 2.29–3.40 pp/decile.
- **Caught (stale XGBoost numbers on the champion's dashboard):** P2 importance was XGBoost's; P4 "ROC 0.63", "2.5–4 pp", "0.384 vs 0.335 overfit" were XGBoost's. README/impact/PDF calibration also XGBoost's. All now champion.
- **Learned:** MCP RefreshWithXMLA did not reload a changed CSV; Desktop's Refresh button did. Desktop's save rewrites report JSON → always reinstall build_report output before committing.
- **Open:** report/figures/dashboard_p5_method.png is stale (Method is now page 6, new file dashboard_p6_method.png): ask Raj before deleting. Fairness subtitle on P5 is slightly truncated. Push not approved yet.

## 2026-12-12 ~00:20 | Project 01 · Close-out (push + blogs + trackers)
- **Done (Raj approved "1&2"):** stale dashboard_p5_method.png removed; 5 commits pushed to main (repo PRIVATE, checked with gh). Blog drafts day1, day6, day7 written (Raj to edit). Trackers: Day 6 = Yes, Day 7 = Partial (publish pending), Verified Insight filled for Day 6–7.
- **Decision:** no tracker date shift. The plan has Project 01 ending on 11 Dec and it ended on 11 Dec, so Project 2 Day 1 stays on 12 Dec.
- **Caught:** Day 5 "Verified Insight" in the tracker still had XGBoost numbers (₹2.00 cr, −₹2.20 cr, 12%). Reels read that column, so it is now champion: ₹1.95 cr, +₹1.19 cr vs random, +₹0.47 cr vs rule, −₹2.26 cr, 11.6%, Red 40.89%.
- **Open:** website page, LinkedIn post, reels, YouTube long video for Project 01; P5 fairness subtitle slightly truncated.
- **Next:** Project 2 (Telco churn) Day 1, or Project 01 publish items first (Raj's call).

## 2026-12-12 ~00:40 | Project 01 · Folder rename + one project blog
- **Raj:** one blog for the whole project (not daily); folder name should match the project.
- **Done:** folder 01-loan-approval-npa-risk → **01-vehicle-loan-early-default** (also .pbip/.Report/.SemanticModel/.pbix names, CSV paths in TMDL, scripts, README, .gitignore, datasets.json, risk-scorer eval). blog/day1–7.md merged into **blog/blog.md** (final champion numbers only; day files remain in git history). CLAUDE.md: project-blog rule + folder naming rule.
- **Verified after rename:** check_readme README 62/62, golden 40/40; validator 105 files 0 errors; PDF rebuilt; Desktop opened from the new path + Refresh → DAX 2,33,154 loans, 58,838 reason rows, 5 fairness rows; Brief page numbers unchanged.
- **Learned:** OneDrive/another process held a handle on the powerbi folder, so the folder rename failed; moving the children into a new folder worked.
- **Note for chat Claude:** older SESSION_LOG/CHAT_HANDOFF entries still say 01-loan-approval-npa-risk (append-only, not edited).

## 2026-12-12 ~01:00 | Project 01 · Audit + close (session end)
- **Done:** blog pushed (070de18). Industry-readiness audit: framing 9, method 8.5, ₹ 9, trust 9, model strength 6 (data-limited, ROC-AUC 0.62), reproducibility 6, visibility 1, original data 4. Fixed README "6 pages" → 7 (ed70ae2, local, NOT pushed).
- **Decision (Claude, Raj agreed to stop here):** leave Project 01 analysis as is. Only 3 things: (1) reproducibility: requirements.txt + root README (~2 hr); (2) visibility: website page + English LinkedIn post once hosting is chosen; (3) interview practice 20 min/day. WoE/IV + PSI only if a BFSI risk-role interview comes up.
- **Open for Raj:** hosting choice (Wix vs Netlify/Vercel); review blog/blog.md; push approval for ed70ae2; check Kaggle licence before any public repo.
- **Next session:** reproducibility (2 hr) → Project 2 (Telco Churn) Day 1.

## 2026-12-12 | Project 01 · Reproducibility
- **Done:** root requirements.txt (pinned, Python 3.12); root README.md (English, project table, reproduce steps); 01-vehicle-loan-early-default/run_all.py (12 steps: notebooks 01–09 → trust section → PDF → check_readme; notebooks executed to a temp folder so committed .ipynb are not rewritten); .gitignore broken comment fixed; P01 README reproduce section points to run_all.py.
- **Verified:** full re-run from raw data passed all 12 steps in 5.7 min; every result file byte-identical (git showed no change except PDF timestamp); README 62/62, golden 40/40.
- **Pushed** with Raj's OK (includes ed70ae2 + session-log commit).
- **Next:** Project 2 (Telco Churn) Day 1. Open: hosting choice, blog review, Kaggle licence check before any public repo.

## 2026-12-12 | Repo public + hygiene
- Raj made GitHub repo Rajsharma005/ba-portfolio PUBLIC. Scan: no secrets/keys in tree or history, no raw L&T data, no .pbix; commit emails are GitHub noreply. Gmail appears only as the intended website contact link.
- Commit f4d0ef3 (pushed): MIT LICENSE added (GitHub detects "MIT License"); README states datasets keep their owners' licences and are not MIT; archive Dream Housing loan_clean.csv untracked + gitignored (kept locally; still in old commits, history rewrite judged not needed).
- Open: hosting choice, blog review. Next: Project 2 (Telco Churn) Day 1.
