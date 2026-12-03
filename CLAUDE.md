# BA Portfolio — Master Instructions (CLAUDE.md)

## 👤 Owner
Raj Sharma — Business Analyst (target role) & AI Product Developer. MBA Business Analytics.
Website: datatrenddynamics.com | Product: InsightTree (formerly ReportAI) | Signature project: Hostwise

## 🎯 Mission
Build an end-to-end, world-class BA portfolio: 25 Kaggle-based projects + signature projects,
each with Excel workbook, Power BI dashboard, PDF report, case study, daily blog, evening reel,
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
└── NN-project-name/
    ├── data/ (raw/, clean/)   ├── notebooks/   ├── excel/   ├── powerbi/
    ├── report/ (PDF)          ├── blog/ (day1.md…)          ├── reel/
    ├── golden_tests.md        └── README.md (case study)

## 🗺️ The 25 projects (tier → days)
Flagship (7 days each):
1 Loan Approval & NPA Risk — Logistic + XGBoost — Loan Prediction (Dream Housing Finance)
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
- Every ₹ figure lists its
<!-- TODO: paste was cut off here — rest of "Quality gates" and any later sections still to be added -->
