# Power BI Dashboard Spec — Project 01 (Vehicle Loan Early-Default Risk, L&T)

> **The dashboard is code-generated; nothing is built by hand.** This file describes what the code produces (updated 11 Dec 2026).
> - Report pages and visuals: `build_report.py` (PBIR) → `01-vehicle-loan-early-default.Report/`
> - Measures: `model_brief_measures.py` upserts DAX into `01-vehicle-loan-early-default.SemanticModel/` (run only while Desktop is closed)
> - Data: `notebooks/07_export_powerbi.py` → `powerbi/data/*.csv` + `expected_values.json`; workload and pilot numbers from `notebooks/08_pilot_power.py`; reason codes, fairness and champion importance from `notebooks/09_reason_codes_fairness.py`
> - Theme: `templates/powerbi_theme_light.json` (light BI theme; the dark website theme is not used here)
> - `measures.dax` is the Day 6 hand-build reference and is kept for history only; the TMDL is the source of truth.

## Rebuild
```text
# Power BI Desktop closed
python 01-vehicle-loan-early-default/notebooks/07_export_powerbi.py
python 01-vehicle-loan-early-default/notebooks/09_reason_codes_fairness.py   # rewrites ref_grouped_importance (champion)
python 01-vehicle-loan-early-default/powerbi/model_brief_measures.py
python 01-vehicle-loan-early-default/powerbi/build_report.py --out <stage folder> --install
# open 01-vehicle-loan-early-default.pbip and press Refresh once (Desktop does not reload changed CSVs on open)
```

## Design rules
- White canvas, light-grey panels, dark text. Labels ≥ 12 pt, axes ≥ 11 pt, titles ≥ 14 pt, lines 3 px.
- Colour = vs a benchmark: red = 2+ pp above the 21.71% average, amber = within 2 pp, green = below. KPI cards follow the "KPI Status" measures (direction-aware). Charts without a benchmark are grey with **one** dark-blue (#1F4E79) highlight.
- Colour is never the only cue: ▲ ● ▼ + words.
- Chart titles state the insight. Segments with fewer than 1,000 loans are hidden.
- **Deployed score = logistic champion.** XGBoost appears only as the challenger (the grey line on page 3 and the model page).

## Pages
| Page | Purpose | Main visuals |
|---|---|---|
| 0 Brief | The ask, its value, who misses the first EMI | Story + ask text, 100-person picture (SVG), Month 1 / full-pilot net cards, waterfall, vs-random card, break-even card, 4 borrower profiles |
| 1 What | Size of the problem | 4 KPI cards; default by month, bureau band, state (benchmark colours); slicers month / employment / manufacturer |
| 2 Why | What separates risk | LTV × bureau history lines, enquiries (benchmark colours), top 8 signals by gap, grouped importance |
| 3 What next | Capacity and ₹ what-if | Scenario buttons, 6 what-if sliders, 5 champion KPI cards, net curve (champion / challenger / random), band table, champion sensitivity table |
| 4 How (model) | Model ladder, champion vs challenger | PR-AUC bars, model table, champion capacity table, limits (champion calibration, no overfit) |
| 5 Trust | Why a file is flagged; is it fair by age | Red reason-frequency bar, 5 riskiest files with reasons (fact_reason_codes), fairness table by age band, how-to-read, fairness rules |
| 6 Method | Steps, assumptions, checks | 7 step cards, leakage guard, assumptions table, checks, limitations |
| Branch detail (hidden) | Drill-through from state | Branch default bars + 2 cards |
| Tooltip — segment (hidden) | Report-page tooltip | Segment n and default rate |

## Interactions (CLAUDE.md asks for ≥ 3)
- [x] Scenario buttons (Base / Pessimistic / Optimistic / Custom), synced across pages 0 and 3
- [x] What-if parameters: capacity + 5 levers
- [x] Drill-through: state → branch
- [x] Report-page tooltip on segment charts
- [x] Slicers (page 1) and page navigator

## Validation — must match `data/expected_values.json` (capacity 20, Base scenario)
| Where | Value |
|---|---|
| Page 1 loans · default · exposure | 2,33,154 · 21.71% · ₹284.79 cr |
| Page 1 default by month | 21.57% / 19.19% / 23.51% |
| Page 2 no-history default; LTV ≤60 / 85–90 | 23.13%; 13.90% / 26.00% |
| Page 3 reviewed · caught · recall (champion) | 19,673 · 6,818 · 29.48% |
| Page 3 net (champion) · random (expected value) | ₹1.95 cr · ₹0.76 cr |
| Page 3 bands Red / Amber / Green | 4,918 · 40.89% / 14,755 · 32.58% / 78,691 · 20.73% |
| Page 3 challenger caught (comparison only) | 6,981 |
| Page 5 reason rows · Red LTV top-3 share · 18–25 flag precision | 58,838 · 70% · 36.3% |
