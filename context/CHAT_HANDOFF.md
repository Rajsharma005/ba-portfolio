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
