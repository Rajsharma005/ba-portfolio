# Chat → VS Code Handoff (from claude.ai chat)
Append-only. Newest entry at the bottom. Claude Code: read this at session start.

## 2026-12-07 00:55 — Planning chat (2–7 Dec) summary
**Origin:** Portfolio idea came from CodeWithHarry "All AI Concepts in One Video" (Nov 2026). Its mini-project (loan demo) became Project 1.
**Tiers:** Flagship 5 (deep) / Core 10 / Quick 10. Top flagships must be highly impactful; rest show breadth ("vast journey").
**Signature section (above the 25):** InsightTree (AI BI platform; the "brain"), Hostwise (live on site), REA + artcraft (details pending from Raj).
**InsightTree role:** (1) signature project, (2) skill engine — every project upgrades an EXISTING skill, (3) finale: run InsightTree on the same datasets ("7 din vs 7 minute").
**Skills reality:** skills are not "trained"; they are tested + fixed daily. Pro-level = decision rules, guardrails, verification by code, theory refs, anti-examples. Golden tests per project → eval set (~100 by end). Use skill-creator for benchmarks.
**Deliverables per project:** Excel workbook + Power BI + PDF report (5–6 pages) + README case study + daily blog + evening reel; YouTube long video for Flagship/Core.
**Time rule:** portfolio first until 7 Jan; InsightTree new dev max 1 day/week.

### Review notes on Project 1 (L&T) — apply these
1. `disbursed_to_defaulters` (12,673,550,469 total; 2,847,904,953 = 22.47% to first-EMI defaulters, ₹ assumed) is EXPOSURE, not loss, not NPA. Never write "₹284 cr NPA/loss".
2. Validation: time-based split — train Aug–Sep 2018, validate Oct 2018 (out-of-time). Test file (Nov) has no target.
3. Bureau score 0 (50.16%) = "No bureau history / new-to-credit" segment — analyse separately; not a real score.
4. After DOB 2-digit-year fix: sanity check age min/max, counts <18 and >75.
5. Rename Project 1 everywhere: "Vehicle Loan Early-Default Risk (L&T)" (CLAUDE.md done; update both trackers).
6. Copy Dream Housing golden tests → skills/risk-scorer/evals/.
7. Licence "Other" — check Kaggle page before making repo public.

### Free content from the archive (Dream Housing, verified)
- Reel: "Income badhne se approval nahi badhta" — approval by income quartile 67.53–71.24% (p=0.890) vs credit history fail 7.87% (7/89) vs meets 79.58% (378/475).

### Open items
- REA and artcraft: what they are + status (ask Raj).
- Website hosting: Wix vs Netlify/Vercel (decide before viewer build).
- Is artcraft MCP connected in Claude Code? (`claude mcp list`)
- Folder lives in OneDrive — consider moving to C:\Users\rajlo\ba-portfolio (sync locks with .venv).

## 2026-12-07 01:30 — Chat review of Day 1–6 (Project 01)
Verdict: work quality is senior-level (OOT split, bootstrap CIs, honest "assumptions set the how-much", pilot recommendation). Apply:
1. **Raj must own every decision.** Before Day 7, create `01-loan-approval-npa-risk/INTERVIEW_PREP.md`: 12 likely interview questions (why OOT split, why PR-AUC not accuracy, why XGB over LR at +0.0109 PR-AUC, why AUC 0.63 is still useful, exposure vs loss vs NPA, why pilot, what LGD means, why age/pincode excluded, calibration drift, band logic, break-even 12%, limitations) with short Hinglish answers grounded in our numbers. Raj will rehearse these.
2. **Pilot power calculation:** add to impact.md — how many reviewed vs standard files per arm (and months) are needed to detect the break-even prevent rate (12%) on first-EMI default with 80% power, α=0.05. Compute in code; state assumptions.
3. **Headline discipline:** lead with "XGBoost vs random +₹1.22 cr/month (base, ₹ assumed)" + "review pays only if prevent ≥12%". Do NOT lead with the 76% peak or ₹8.18 cr optimistic number anywhere (case study, PDF, reel, LinkedIn).
4. **Day 7 must include** the Excel workbook (Raw sample → KPI calc with live formulas → capacity what-if → assumptions) and the 5–6 page PDF — both still missing.
5. **Context window:** Claude Code is near auto-compact. After writing SESSION_LOG, start a fresh session (/clear) — CLAUDE.md + context/ files carry continuity.
6. **Schedule:** Project 01 is now AHEAD of plan (Days 1–6 done 7 Dec vs planned 4–10 Dec). No tracker date shift needed.

## 2026-12-07 14:25 — Power BI model script (written by chat Claude)
- Created `01-loan-approval-npa-risk/powerbi/model_setup.tmdl` (createOrReplace): `_Measures` table (all measures.dax measures, display folders 01–05, format strings), 6 what-if tables (GENERATESERIES + `<Name> Value` measure with defaults), `dim_ltv_band` + `dim_bureau_band` (sort order), relationships (fact_oct_scores↔fact_loans 1:1 both; fact_loans → dims). Existing fact/ref tables NOT touched.
- Raj loads the 8 CSVs from powerbi/data, pastes this script in TMDL view → Apply. If it errors, fix the script (keep it safe: never createOrReplace an existing fact/ref table). Visual axes must use dim_ltv_band[ltv_band] / dim_bureau_band[bureau_band] for correct sort.
- Please commit this file + the CHAT_HANDOFF change.

## 2026-12-07 14:30 — Power BI automation decision
- Raj wants zero manual Power BI modeling. Use Microsoft's **Power BI Modeling MCP server** (public preview) from Claude Code:
  `claude mcp add powerbi-modeling -- npx -y @microsoft/powerbi-modeling-mcp@latest --start` (Windows: may need `cmd /c npx ...`). Needs Node.js + Power BI Desktop open with the file saved.
- First tasks via MCP: (1) list relationships, delete every auto-detected relationship involving ref_* tables; keep only fact_oct_scores↔fact_loans (1:1, both) + fact_loans→dim_ltv_band + fact_loans→dim_bureau_band. (2) Run DAX queries to validate expected_values.json (Loans 233154, Default Rate 21.71%, Exposure 284.79, Flagged 19673, Net 2.00 at defaults) and report pass/fail.
- MCP edits the semantic model only — not visuals. Visual automation later via PBIP/PBIR files.
- Future projects: Raj turns off File → Options → Current file → Data Load → "Autodetect new relationships" (and in Global options).

## 2026-12-07 15:10 — Dashboard review (chat Claude) + CEO-level redesign brief
Raj's goal: CEO-grade, creative, story-led, interactive. Current PBIP report (5 pages) is a strong base. Fix bugs FIRST, then redesign.

### A. Bugs (must fix — a CEO will spot these)
1. **Page 3 sliders all show 0.** Set each what-if slicer's default selection to the base value (Capacity 20, LGD 25, Prevent 30, Margin 8, LostGood 10, ReviewCost 300). Cards currently show base only because SELECTEDVALUE falls back.
2. **Page 3 net-value curve is empty.** The Capacity slicer filters 'Capacity' to one value. Edit interactions: Capacity slicer → curve = None (other 5 sliders still filter it). Add a vertical reference marker at the selected capacity if possible.
3. **Title vs card mismatch on Page 3:** title says "+₹1.22 cr", card shows 1.24 (DAX random = expected value 0.76; notebook single draw 0.78). Use ONE number everywhere: make the title dynamic from [Model Value over Random (₹ cr)] (or state "≈ ₹1.2 cr"). Update impact.md/README note explaining 1.22 vs 1.24.
4. **Number display:** cards show "233K", "1.27K", "20K". Set display units = None; report locale English (India) so 2,33,154 / 19,673; Disbursed as "₹1,267 cr" (format string). Every ₹ card label says "₹ cr (assumed)".
5. **Page 1 trend:** 3 monthly points drawn as a smoothed curve with a truncated y-axis (19–24%) → visually exaggerates and invents shape. Use columns (or straight line with markers), y-axis from 0, label each point.
6. **Page 2 LTV chart legend "0 / 1"** → rename to "Has bureau score" / "No bureau history"; straight lines, not smoothed.
7. **Tooltip page:** text truncated ("21.71% defau…") and "Sample size (Blank)". Split into separate measures/cards (Default rate, n, pp vs overall); fix the n measure.
8. Bookmarks Base / Pessimistic / Optimistic from the spec are not visible on Page 3 — add as buttons.

### B. CEO redesign (story first, then detail)
1. **New Page 0 — "Executive Brief" (the only page a CEO must see):**
   - Headline (Big Idea, one sentence): "Top 20% ko review karo — model random se ~₹1.2 cr/month zyada bachata hai, lekin tabhi jab review ≥12% loss rokta ho."
   - 3 hero numbers: 21.71% first-EMI default · ₹284.79 cr exposure to defaulters (not loss) · 30.18% defaulters caught by reviewing 20%.
   - **₹ waterfall** for the 20% scenario: Loss avoided → − Good margin lost → − Review cost → = Net value (live with sliders).
   - Decision box: Recommendation (2–3 month controlled pilot), Risk (LGD/prevent unknown), Ask (approve pilot on Red+Amber).
   - Scenario toggle buttons (Base / Pessimistic / Optimistic) right on this page.
2. **Narrative navigation:** top nav buttons on every page: Brief → What → Why → What next; each page title = insight sentence (keep current Hinglish style), subtitle = "so what".
3. **Hero highlight discipline (Knaflic):** one cyan element per visual; everything else grey; remove gridlines; data labels only where needed.
4. **KPI cards with context:** each card shows vs-overall or vs-random delta and a tiny sparkline/band where meaningful.
5. **Page 3 upgrade:** model vs random vs rule lines on the capacity curve (rule from ref_capacity_table if available), break-even annotation "prevent ≥ 12%".
6. **Mobile layout** for Page 0 (recruiters open on phones).
7. Re-validate every number against expected_values.json after changes; screenshot all pages to report/figures/dashboard_*.png for the case study + website.

## 2026-12-07 19:35 — Chat check-in (design sprint)
- Design sprint timebox (Raj-approved: 1 day) ENDS TONIGHT. Finish steps 2–5 tonight or drop what's left. 8 Dec = Day 7 no matter what: INTERVIEW_PREP.md → pilot power calc → Excel workbook → PDF report → case study.
- Do NOT commit the .pbix (contains ~36 MB of Kaggle data; licence unclear). Add `*.pbix` to .gitignore — the PBIP folders are the source of truth.
- 21 local commits unpushed. Before pushing, confirm with Raj that github.com/Rajsharma005/ba-portfolio is PRIVATE (licence "Other"); then push for backup.
- Template rule: whatever design lands on Project 1 becomes build_report.py defaults for all 25 projects — keep it parameterised (titles, measures, colours from a config), not hard-coded to L&T.

## 2026-12-11 16:40 — Page 0 fixes (spec written by chat Claude; Raj asked chat Claude to handle it)
Already done by chat Claude: `*.pbix` appended to .gitignore (not committed — commit it). Repo visibility checked: github.com/Rajsharma005/ba-portfolio returns 404 to an unauthenticated request → PRIVATE → OK to push.
Verified numbers (chat Claude, from powerbi/data/fact_oct_scores.csv, October 98,364 loans, base levers LGD 25 / prevent 30 / margin 8 / lost-good 10 / ₹300):
| Model | Capacity | Flagged | Caught | Recall | Net ₹ cr |
|---|---|---|---|---|---|
| Logistic (champion) | 5% | 4,918 | 2,011 | 8.69% | 0.65 |
| Logistic (champion) | 20% | 19,673 | 6,818 | 29.48% | 1.95 |
| XGBoost (challenger) | 5% | 4,918 | 2,096 | 9.06% | 0.69 |
| XGBoost (challenger) | 20% | 19,673 | 6,981 | 30.18% | 2.00 |
Per 100 October loans, LR top 20 catches 6.93 → still "7" (picture unchanged).
Tasks for Claude Code:
1. Commit .gitignore + push (repo is private).
2. Page 0 must show the CHAMPION (logistic) — the model we ask to deploy. Add an LR rank (from score_lr, same round(N×cap) rule) and LR versions of Flagged/Caught/Recall/Net/vs-random measures (via MCP); point Page 0 cards, waterfall and hero text at them. Re-verify against the table above (DAX random = expected value, so LR vs random ≈ 1.95 − 0.76 = 1.19).
3. "What it is worth" card: show both "Month 1 · Red 5%: ₹0.65 cr" and "Full pilot · 20%: ₹1.95 cr" so the value matches The Ask.
4. Footnote: "Score: logistic champion. XGBoost challenger adds ₹0.05 cr at 20% — below the 10% swap rule."
5. Lift card: LR recall@20% 29.48% → 1.47× (verify in code). Keep Pages 3–4 showing both models.
6. Screenshot Page 0 → report/figures, SESSION_LOG, commit, push. Then Day 7 (Excel workbook).

## 2026-12-11 21:25 — Dashboard theme change (Raj's decision)
Raj: dark website theme makes bars/values small and hard to read. Dashboards must follow BI conventions, not the website brand. CLAUDE.md brand section updated (read it).
Tasks (Project 01 Power BI, then the template for all 25 projects via build_report.py config):
1. Switch to a light, data-first theme (new templates/powerbi_theme_light.json): white canvas, light-grey panels, dark text; remove glass/dark backgrounds.
2. Semantic KPI colours from the existing KPI Status measures: good = green #1B7F3B, bad = red #C62828, watch = amber #B26A00, neutral = grey #6B7280, highlight = #1F4E79. Direction-aware (default rate above average = red; recall/net value above benchmark = green). Keep ▲▼● icons + words.
3. Bars: grey by default, green/red only where a benchmark exists (e.g. segments above the 21.7% average = red, below = green); one highlight max per visual otherwise.
4. Readability: data labels ≥ 12 pt, axis ≥ 11 pt, titles ≥ 14 pt, bar inner padding ≤ 30%, thicker lines (3 px), contrast ≥ 4.5:1. Check at 100% zoom on a 1366×768 laptop.
5. Re-verify numbers (no change expected), new screenshots → report/figures, SESSION_LOG, commit, push. Keep the old dark version as a git tag `p01-dark-theme` for reference.
