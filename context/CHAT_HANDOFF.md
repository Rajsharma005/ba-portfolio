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
