# Power BI Dashboard Spec — Project 01 (Vehicle Loan Early-Default Risk, L&T)

> Build in Power BI Desktop. Data and measures are code-generated; **every number on the dashboard must match `data/expected_values.json`** before screenshots or publishing.

## 0. Setup (≈15 min)
1. Run `..\.venv\Scripts\python.exe notebooks\07_export_powerbi.py` from the project folder. It (re)creates `powerbi/data/`.
2. Power BI Desktop → **Get data → Text/CSV** → load `fact_loans.csv`, `fact_oct_scores.csv` and all `ref_*.csv`.
   - Data types: `uniqueid` = Whole number; `loan_default` = Whole number; `disbursed_amount` = Decimal; `risk_rank` = Whole number.
   - Sort `ltv_band` by a helper column (≤60, 60–70, …) and `bureau_band` in the order Very Low → Very High → Not scored → No history.
3. **Model view:** relationship `fact_loans[uniqueid]` 1 — 1 `fact_oct_scores[uniqueid]`, cross-filter **Both**. The `ref_*` tables stay unrelated.
4. **View → Themes → Browse** → `templates/powerbi_theme.json`.
5. Create the 6 what-if parameters listed at the top of `measures.dax` (Modeling → New parameter → Numeric range), then paste the measures.
6. Knaflic rule: set bars to **grey `#5C6673`** and highlight **one** element in cyan `#00FBFB` (conditional formatting → rules). Titles = insights, not labels.

## Page 1 — WHAT: "Har 5 mein se 1 borrower pehli EMI miss karta hai"
| Position | Visual | Fields | Notes |
|---|---|---|---|
| Top-left row | 4 KPI cards | `[Loans]`, `[Default Rate]`, `[Disbursed (₹ cr)]`, `[Exposure to Defaulters (₹ cr)]` | Card subtitle on exposure: "exposure, not loss · ₹ assumed" |
| Middle-left | Line | x `disbursal_month`, y `[Default Rate]` | Title: "Default Aug 21.57% → Sep 19.19% → Oct 23.51%" |
| Middle-right | Sorted bar | `bureau_band` × `[Default Rate]`, highlight "No history" | Title: "Aadhe borrowers ka bureau score hi nahi — default 23.13%" |
| Bottom | Bar (sorted) | `state` × `[Default Rate]`, with a visual-level filter `[Loans] ≥ 1000` | **Drill-through** source → Branch page |
| Right rail | Slicers | `disbursal_month`, `employment_type`, `manufacturer_id` | |

## Page 2 — WHY: "Koi ek magic signal nahi — LTV, bureau, enquiries"
| Position | Visual | Fields | Notes |
|---|---|---|---|
| Top-left | Line (two series) | x `ltv_band`; y `[Default Rate]`; legend `has_bureau_score` | Title: "LTV ≤60 → 85–90: 13.90% → 26.00%"; flag the 90–95 band (n = 883) |
| Top-right | Column | `enquiries_capped` × `[Default Rate]`, highlight "4+" | Title: "0 enquiries 21.07% vs 4+ 34.93%" |
| Bottom-left | Sorted bar | `ref_signal_ranking[signal]` × `gap_pp` | Title: "Bureau, enquiries, LTV ka gap 12–14 pp" · mark Age* / State† footnotes |
| Bottom-right | Sorted bar | `ref_grouped_importance[signal_group]` × `pr_auc_drop` | Title: "Model sabse zyada LTV & loan size par (32%)" |
| Tooltip page | Report-page tooltip (size Tooltip) | `[Tooltip Line]`, `[Small Segment Flag]` | Assign to every bar/line on pages 1–2 |

## Page 3 — WHAT NEXT: capacity + ₹ what-if (October 2018 backtest)
| Position | Visual | Fields | Notes |
|---|---|---|---|
| Left rail | 6 what-if slicers | Capacity, LGD, Prevent, Margin, LostGood, ReviewCost | Label the 5 money levers "ASSUMPTION" |
| Top row | 5 KPI cards | `[Flagged Loans]`, `[Defaulters Caught]`, `[Recall at Capacity]`, `[Net Value (₹ cr)]`, `[Model Value over Random (₹ cr)]` | Visual title from `[Title Page3]` (fx) |
| Middle | Line | x `'Capacity'[Capacity]`, y `[Net Value (₹ cr)]` and `[Net Value Random (₹ cr)]` | Model line cyan, random line grey dashed; a constant line at 0 |
| Bottom-left | Table | `band` × `COUNTROWS`, `[Band Default Rate]` + action text | Red 4,918 · 40.89% / Amber 14,755 · 32.58% / Green 78,691 · 20.73% (logistic champion rank; XGBoost bands were 42.62 / 33.11 / 20.52) |
| Bottom-right | Table | `ref_sensitivity` | Title: "LGD aur prevent hi faisla karte hain" |
| Buttons | **Bookmarks** | "Base", "Pessimistic", "Optimistic" | Each bookmark stores the slicer values from `impact.md` (pessimistic = LGD 10, Prevent 15, Margin 12, LostGood 20, Cost 500; optimistic = 40/50/5/5/100) |

## Drill-through page — Branch detail (hidden)
- Drill-through field: `state`. Visuals: `branch` × `[Default Rate]` (bar, filter `[Loans] ≥ 1000`), `[Loans]` and `[Default Rate]` cards.
- Banner text: "Monitoring view only. State and branch are not inputs to the customer score."

## Interactions checklist (CLAUDE.md asks for ≥3)
- [ ] Slicers (page 1)
- [ ] Drill-through state → branch
- [ ] Report-page tooltips
- [ ] What-if parameters (page 3)
- [ ] Bookmarks (Base / Pessimistic / Optimistic)

## Validation — must match `data/expected_values.json`
| Where | Measure / setting | Expected |
|---|---|---|
| Page 1 | `[Loans]`, `[Default Rate]` | 233,154 · 21.71% |
| Page 1 | `[Exposure to Defaulters (₹ cr)]` | 284.79 |
| Page 1 | Default by month | 21.57% / 19.19% / 23.51% |
| Page 2 | No history default; LTV ≤60 / 85–90 | 23.13%; 13.90% / 26.00% |
| Page 3 (Capacity 20, base levers) | Flagged / Caught / Recall | 19,673 / 6,981 / 30.18% |
| Page 3 (Capacity 20, base levers) | `[Net Value (₹ cr)]` | 2.00 |
| Page 3 (Capacity 20, base levers) | `[Net Value Random (₹ cr)]` | 0.76 (expected value; the notebook's single random draw gave 0.78) |
| Page 3 (Pessimistic bookmark) | `[Net Value (₹ cr)]` | −2.20 |
| Page 3 | Band counts | 4,918 / 14,755 / 78,691 |

## Deliverables (save to `powerbi/`)
- `project01_vehicle_early_default.pbix` (do not commit if it is larger than about 50 MB)
- `screenshots/page1_what.png`, `page2_why.png`, `page3_whatnext.png`, `drillthrough_branch.png`
- A 60–90 s walkthrough recording for the website and the reel
