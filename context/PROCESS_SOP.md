# Process SOP — How Raj + Claude (chat) + Claude Code (VS Code) work
Written from the claude.ai chat, 7 Dec 2026. Reference for every future session. Update when the process changes.

## 1. Roles
| Who | Role |
|---|---|
| Raj | Decides, validates insights, builds Power BI visuals, records OBS, posts reels, rehearses interview answers |
| Claude Code (VS Code) | Executes: code, notebooks, docs, Excel/PDF, git, trackers, blog drafts, skill updates |
| Claude (claude.ai chat) | Plans, reviews as senior BA, catches overclaims, writes CHAT_HANDOFF, reads SESSION_LOG via device bridge |

## 2. Files that carry memory
| File | Purpose | Writer |
|---|---|---|
| CLAUDE.md | Permanent rules (pipeline, quality gates, brand, routine) | Both, on Raj's ask |
| context/CHAT_HANDOFF.md | Chat decisions + review notes → Claude Code | Chat Claude (append-only) |
| context/SESSION_LOG.md | Each Code session: done / decisions / verified numbers / open Qs / next | Claude Code (append-only) |
| context/PROCESS_SOP.md | This file — how we work | Either, on Raj's ask |
| NN-project/golden_tests.md + skills/<skill>/evals/ | Verified facts = eval set for skills | Claude Code |
| trackers/*.xlsx | Project status + daily plan (Done = Yes/Partial/No) | Claude Code |

## 3. Daily loop
1. Claude Code session start → read CLAUDE.md, CHAT_HANDOFF (newest entry), last SESSION_LOG entry, today's tracker row; say plan in 3 lines.
2. Work the pipeline step (≈2.5 hr). Every number from code. Every decision → cleaning_log.md with reason.
3. End: blog/dayN.md draft → skill loop (test → compare → rule → version) → git commit → tracker → SESSION_LOG entry.
4. Raj says in chat "log padho" → chat Claude reviews via device bridge → writes review notes into CHAT_HANDOFF.
5. Evening: reel from today's VERIFIED number (logic check + concept check).
6. Claude Code near auto-compact → write SESSION_LOG, then /clear (continuity lives in files, not chat).

## 4. Per-project pipeline (7 steps) and deliverables
Business understanding → Data understanding → EDA → Model → Business translation (₹ + assumptions) → Power BI (What/Why/What next) → Publish.
Deliverables: Excel workbook (live formulas), Power BI (.pbix/.pbip), 5–6 page PDF, README case study, golden tests, daily blogs, reel(s), YouTube long video (Flagship/Core), INTERVIEW_PREP.md.

## 5. Review checklist (chat Claude applies; Claude Code self-checks)
- Target meaning correct? (approval ≠ default; first-EMI default ≠ NPA)
- Exposure ≠ loss ≠ NPA; ₹ unit stated as assumption
- Time-based split when data has dates; no leakage; imputation inside pipeline
- Imbalanced → PR-AUC / recall@capacity, never accuracy headline
- Baselines (random + simple rule) before any model claim; CIs for model gains
- Small segments flagged (n < 1,000 here); association ≠ causation
- Sensitive fields (age, gender, pincode, employee) not drivers; fairness reported
- Headline = conservative base-case number, never optimistic/peak
- Raj can explain every decision (INTERVIEW_PREP.md)

## 6. Lessons learned (history)
- 2 Dec: idea from CodeWithHarry AI video → 25-project plan, tiers, trackers.
- 3 Dec: CLAUDE.md paste got truncated mid-file → always check `tail CLAUDE.md` after pasting long text.
- 7 Dec: Dream Housing (614 rows, approval target) too small + no default label → swapped to L&T (2,33,154 rows, first-EMI default). Old work archived, reused as reel + eval content.
- 7 Dec: Project 01 Days 1–6 done in one night; ahead of plan. Band-count off-by-one (floor vs round) caught and fixed → rule: one convention shared by Python and DAX.
- 7 Dec: no public India two-wheeler LGD found → ₹ ranges stay judgement; recommend pilot.
- 7 Dec: Claude Code 5-hour usage limit hit at ~1:30 AM → keep heavy steps earlier in the day.

## 7. Dashboard Design SOP (added 11 Dec 2026, Raj-approved)
Applies to every Power BI dashboard in the 25 projects. Text ON the dashboard is in English; chat stays Hinglish.

### 7.1 Steps (do not skip; each has an output)
| # | Step | Output |
|---|---|---|
| 1 | Audience + decision: who looks, which ONE decision, what they must get in 5 seconds | 3 lines at top of `powerbi/design/brief.md` |
| 2 | Story first: Big Idea sentence → 3 questions (What / Why / What next) → one hero visual per question | Story outline |
| 3 | Mockup before build: HTML/PNG concept of Page 0 in `powerbi/design/`, all numbers computed by code | `concept_p0.html` + `.png` |
| 4 | Stakeholder test: (a) AI red-team review in a "VP of Risk / CEO" role (e.g. Gemini) — log pushbacks and answer each with numbers; (b) 10-second test on at least 1 non-expert human (family/friend): "what is this saying?" / "what would you do?"; (c) after publishing, LinkedIn/Reddit comments feed the next version. Log answers verbatim | Test log in `brief.md` |
| 5 | Design system: brand tokens only (bg #0A0A0A, panel #14171C, cyan #00FBFB good, amber #FFB000 watch, coral #FF6B6B bad, IBM Plex Sans / JetBrains Mono, 24 px grid, radius 14–16) | No new colours per project |
| 6 | Build: generated by `build_report.py` from a config (titles, measures, colours) — never hand-placed | PBIP |
| 7 | QA gate (checklist 7.3) | Screenshots in `report/figures/dashboard_*.png` |
| 8 | Iterate + log: every change → SESSION_LOG decision with reason | Log entry |

### 7.2 Humanising patterns (pick what fits the story)
- **Natural frequencies** ("7 out of 100") instead of only % — icon arrays / unit charts for risk (Gigerenzer).
- **Profiles / personas** built from real segments with n shown, compared with the average.
- **"The ask"** box: decision, size, success measure — first thing on Page 0.
- **₹ bridge** (waterfall) + **break-even** line: what has to be true for the decision to pay.
- **Honest limits on the page**: "a filter, not a wall", "associated with, not caused by".
- Avoid: decorative images with no data, smoothed curves on few points, donuts with > 3 parts, rounded "2K" numbers, 3D.

### 7.3 QA checklist (all must pass before screenshots / publishing)
- [ ] Every number traceable to code output; re-checked against `expected_values.json`.
- [ ] One base per statement: never mix overall (Aug–Oct) and October rates without labels.
- [ ] Period words are exact ("October test month", not "per month") unless proven across months.
- [ ] ₹ figures state unit + assumptions; exposure ≠ loss ≠ NPA.
- [ ] Contrast: text ≥ 4.5:1, graphic marks ≥ 3:1 (WCAG 2.1); no text below 12 px; colour never the only cue (icon/label too).
- [ ] No text box over 4 lines; each title is the insight.
- [ ] Interactions work: scenario buttons, slicers, drill-through, tooltips.
- [ ] Mobile layout for Page 0.
- [ ] Small segments flagged (n < 1,000).
