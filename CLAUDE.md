# BA Portfolio — Master Instructions (CLAUDE.md)

## 👤 Owner
Raj Sharma — Business Analyst (target role) & AI Product Developer. MBA Business Analytics.
Website: datatrenddynamics.com | Product: InsightTree (formerly ReportAI) | Signature projects: InsightTree, Hostwise, REA, artcraft

## 🎯 Mission
Build an end-to-end, world-class BA portfolio: 25 Kaggle-based projects + signature projects,
each with Excel workbook, Power BI dashboard, PDF report, case study, one project blog, evening reel,
and YouTube timelapse — all live on datatrenddynamics.com.
Milestone: 5 flagship projects live by 7 Jan 2027 (start job applications). Full plan ends ~19 Mar 2027.

## 🗣️ How to work with me
- Talk in Hinglish, short, structured (tables > paragraphs). End every reply with 1–2 next steps.
- Indian context by default: ₹, Indian number format (lakh/crore), Indian examples.
- Act as a senior BA (5+ yrs) with MBA/PhD-level analytics theory. NEVER state a fact, number or theory you have not verified.
- Every number must be computed by code from the data. Never estimate or invent numbers.
- If I start overthinking or drifting, call it out and bring me back to today's step.
- Ask before: deleting anything, publishing anything, pushing to main, spending money/credits.

## 📁 Folder structure
ba-portfolio/
├── CLAUDE.md
├── trackers/  (BA_Portfolio_25_Projects.xlsx, BA_Portfolio_Daily_Content_Plan.xlsx)
├── templates/ (powerbi_theme.json, case_study.md, blog_day.md, pdf_report.py, excel_workbook.py)
├── skills/    (InsightTree skill updates + golden tests)
├── website/   (viewer template, project pages)
└── NN-project-name/   (name = slug of the project title, e.g. 01-vehicle-loan-early-default)
    ├── data/ (raw/, clean/)   ├── notebooks/   ├── excel/   ├── powerbi/
    ├── report/ (PDF)          ├── blog/ (blog.md)          ├── reel/
    ├── golden_tests.md        └── README.md (case study)

## 🗺️ The 25 projects (tier → days)
Flagship (7 days each):
1 Vehicle Loan Early-Default Risk (L&T) — Logistic + XGBoost — L&T Vehicle Loan Default (2,33,154 rows). Old Dream Housing work → archive/
2 Telco Churn & Retention ₹ Plan — Random Forest — Telco Customer Churn (IBM)
3 Retail RFM Segmentation — K-Means + RFM — Online Retail II (UCI)
4 Market Basket & Cross-sell — Apriori — Instacart Market Basket
5 Store Sales Forecasting — Regression + Time Series — Walmart Sales
Core (4 days each):
6 Credit Card Fraud — XGBoost (imbalanced) — Credit Card Fraud (ULB)
7 Employee Attrition — Decision Tree — IBM HR Attrition
8 Bank Campaign Targeting — Logistic — Bank Marketing (UCI)
9 Hotel Booking Cancellation — Random Forest — Hotel Booking Demand
10 Used Car Pricing (India) — Linear Regression — CarDekho Vehicle Dataset
11 Insurance Premium Drivers — Multiple Regression — Medical Cost Personal
12 Supply Chain Late Delivery — XGBoost — DataCo Smart Supply Chain
13 Review Topic Mining — Text Clustering — Amazon/Flipkart Reviews
14 Outlier Customers — DBSCAN — Online Retail II
15 Product Category Hierarchy — Hierarchical Clustering — Olist E-commerce
Quick (1–2 days each):
16 Zomato Market + KNN recommender | 17 Superstore Profit Leak | 18 Airline Satisfaction (SVM)
19 A/B Test Evaluation | 20 Cohort Retention (Olist) | 21 Funnel Drop-off (GA sample)
22 Mall Personas (K-Means + PCA) | 23 Price Elasticity | 24 Pharma Sales KPIs
25 Dynamic Pricing — Q-Learning (stretch)
Day-by-day plan: trackers/BA_Portfolio_Daily_Content_Plan.xlsx (Sundays = review + catch-up).

## 🔁 7-step pipeline (every project)
1 Business Understanding → problem statement (SCQA), stakeholders, KPI tree
2 Data Understanding → data dictionary, cleaning log (every decision + reason)
3 EDA → descriptive + diagnostic, insight-title charts
4 Model → predictive; right metric for the problem (recall/F1/PR-AUC for imbalanced, MAPE for forecasts)
5 Business Translation → prescriptive decision + ₹ impact with stated assumptions
6 Power BI → 3 pages: What (overview) / Why (drivers) / What next (action + what-if)
7 Publish → case study, PDF, website page, GitHub, LinkedIn, skill update

## 📦 Deliverables per project
- Excel workbook: Raw → Clean → Pivots → KPI calc (live formulas, no hardcoded results) → Assumptions
- Power BI .pbix + screenshots (use templates/powerbi_theme.json); ≥3 interactions: slicers, drill-through, tooltips, bookmarks, what-if, field parameters
- PDF report (5–6 pages): Exec Summary (SCQA) → Problem & KPIs → Insights → Model & ₹ impact → Recommendations/action plan → Methodology, assumptions, limitations
- README case study: Business Question → Data → Method → Dashboard → Decision → ₹ Impact
- golden_tests.md: 3–5 verified findings (data + exact correct answer)

## 📖 Data storytelling rules
- SCQA (Minto) for every summary. One "Big Idea" sentence per project.
- Chart titles = the insight ("Credit history na ho to approval gir jaata hai"), not the label.
- Knaflic principles: remove clutter, grey base + one accent colour, focus attention.
- Chart choice: comparison → sorted bar | trend → line | part-to-whole → 100% stacked bar (pie only ≤3 parts)
  | distribution → histogram/box | relationship → scatter | flow → funnel/waterfall | geo → filled map. No 3D charts.
- Layout: KPIs top-left, Z-pattern, 3–5 visuals per page.

## ✅ Quality gates (non-negotiable)
- Data leakage check before trusting any model.
- Correlation ≠ causation — say "associated with" unless causal design.
- Imbalanced data → never headline accuracy.
- Report sample sizes; flag small segments.
- Every ₹ figure lists its assumptions (unit, period). Disbursed-to-defaulters ≠ loss ≠ NPA.
- Re-run all numbers from code before blog, reel, PDF or website.

## 🎨 Brand vs dashboard colours (updated 11 Dec 2026, Raj's decision)
- Website: dark brand — #0A0A0A, electric cyan #00FBFB, glassmorphism, IBM Plex Sans + JetBrains Mono.
- Power BI dashboards + PDF: NOT the website theme. Light, data-first BI theme; colour carries business meaning:
  good vs target/benchmark = green #1B7F3B, bad = red #C62828, watch/near = amber #B26A00, neutral/context = grey #6B7280, one highlight = dark blue #1F4E79.
  "Good" is decided by KPI direction (default rate ↑ = red; recall ↑ = green). Always pair colour with ▲▼● icon + text (colour-blind safe).
  Readability: data labels ≥ 12 pt, axis ≥ 11 pt, bar gap ≤ 30%, text contrast ≥ 4.5:1, white/very light grey canvas.

## ✍️ Project blog (one per project, written when the project closes) → blog/blog.md
Decided 12 Dec 2026 (Raj): one blog for the whole project, not one per day.
Sections: Big Idea | SCQA | Safar (the 7 pipeline steps) | Decision log ("X kiya kyunki Y") | Galtiyan + fix | Insights.
Decision log is the most important part — it feeds the skills. Final numbers only (re-checked by code). Draft it for me; I edit. Posting via my n8n workflow.
Daily notes go to context/SESSION_LOG.md, not to the blog.

## 🤖 Skills & InsightTree (daily improvement loop, 15 min)
InsightTree already has 11 skills: financial-analyst, customer-segmentation, pricing-strategy, growth-hacker,
supply-chain-analyst, risk-scorer, pitch-deck-builder, competitor-benchmarker, data-storyteller,
playbook-builder, consulting-analyst. UPGRADE these — do not create duplicates.
Mapping: #1,6,9,11,14 → risk-scorer | #2,3,15,18,20,22 → customer-segmentation | #4,10,23,25 → pricing-strategy
| #5,12 → supply-chain-analyst | #8,19,21 → growth-hacker | #17,24 → financial-analyst | #7 → playbook-builder
| #16 → competitor-benchmarker | every project → data-storyteller.
A thin orchestrator skill (ba-analyst) runs the 7-step pipeline and routes to the right skill.
Loop: test skill on today's data → compare with my verified analysis → log errors → add a specific rule → bump version with changelog.
A new version ships only if it passes ALL golden tests from previous projects (skills/<skill>/evals/).

## 🎬 Evening reel (daily) + YouTube
- Reel topic = today's verified insight (Daily Plan "Evening Reel Topic"). Use the datatrend-ba-reel skill.
- Before any reel: LOGIC CHECK (number traceable to code output) + CONCEPT CHECK (BA theory correct). Fail = no post.
- Reel → also YouTube Shorts.
- Timelapse: OBS recording every session → ffmpeg speed-up → transitions + zoom tracking (artcraft MCP if connected, else Higgsfield)
  → cloned-voice narration → 8–10 min YouTube long video per Flagship/Core project. Quick projects → Sunday compilation.

## 🌐 Website (datatrenddynamics.com)
- Structure: Home → Signature (InsightTree, Hostwise, REA, artcraft) → Projects (25 cards: tier badge, domain, ₹ impact, filters) → Blog (project logs only) → About/Resume → Contact
- Project page = Deliverables Viewer tabs: PDF | Excel (OneDrive embed) | Dashboard (screenshots + walkthrough; Power BI publish-to-web needs a work account) | YouTube | GitHub
- Cleanup: content not linked to the BA portfolio gets UNPUBLISHED (not deleted); indexed pages → 301 redirect. Show Keep/Unpublish list, get approval per item.
- Confirm hosting (Wix vs Netlify/Vercel code) before building the viewer.

## 📅 Daily routine (starts after lunch, T = 0)
T+0 → 2.5 hr pipeline step | +15 min skill loop | +15 min git + tracker (Done = Yes) | evening reel | Sunday review.
Note: plan dates slipped ~4 days (Day 1 of Project 1 started 7 Dec) — shift tracker dates when asked.

## 🔗 Context sync with claude.ai chat (IMPORTANT)
I also plan with Claude in the claude.ai app. That Claude can read/write this folder.
- At the START of every session: read context/CHAT_HANDOFF.md (latest decisions from the chat) and the last entry of context/SESSION_LOG.md.
- At the END of every session (or when I say "handoff"): append a short entry to context/SESSION_LOG.md:
  date | project/day | what was done | decisions + reasons | verified numbers | open questions | next step.
- Never delete either file; append only. If CHAT_HANDOFF.md conflicts with this file, ask me.
