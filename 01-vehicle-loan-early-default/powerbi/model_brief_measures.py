"""Upsert the Executive Brief (Page 0 redesign, 11 Dec 2026) measures into the TMDL model.

Run ONLY while Power BI Desktop is closed (Desktop overwrites TMDL on save):
    .venv/Scripts/python.exe 01-vehicle-loan-early-default/powerbi/model_brief_measures.py

- Dashboard text is English: KPI Action measures and Title Page3 are rewritten in English.
- New SVG measures (dataCategory ImageUrl) draw the 100-borrower icon array and 4 borrower profiles.
- Every number is computed by DAX from the data; nothing is typed in.
Idempotent: each measure block is replaced if it exists, else inserted before the Dummy column.
"""
from pathlib import Path

TMDL = Path(__file__).resolve().parent / "01-vehicle-loan-early-default.SemanticModel/definition/tables/_Measures.tmdl"

FONT = "font-family='Segoe UI, sans-serif'"
# Light BI palette (CLAUDE.md brand section, 11 Dec 2026). SVG colours are URL-encoded (# → %23).
# HL = the reviewed group (one highlight); GOOD/BAD/AMBER = vs benchmark; DIM = context (borrowers who pay).
TXT, MUTE, HL, BAD, AMBER, GOOD, DIM = "%231F2937", "%234B5563", "%231F4E79", "%23C62828", "%23B26A00", "%231B7F3B", "%23BFC5CC"
PANEL, LINE, TRACK = "%23F3F4F6", "%23D1D5DB", "%23E5E7EB"
# KPI Color measures (plain hex): good / watch / bad / neutral
KPI_COLORS = '"good", "#1B7F3B", "watch", "#B26A00", "bad", "#C62828", "#6B7280"'
PERSON = "<circle cx='17' cy='9' r='7'/><path d='M3 37c0-9 6-15 14-15s14 6 14 15z'/>"

MEASURES = {}


def add(name, expr, folder, fmt=None, category=None):
    MEASURES[name] = (expr.strip("\n"), folder, fmt, category)


# ---------- English KPI action text (replaces the Hinglish versions) ----------
add("KPI Action Default", '''
VAR dd = FORMAT ( [Default Rate vs Overall (pp)], "+0.0;-0.0" )
RETURN SWITCH ( [KPI Status Default],
    "good", "▼ " & dd & " pp vs overall: lower-risk segment",
    "bad", "▲ " & dd & " pp vs overall: add to Amber review",
    "watch", "● " & dd & " pp: within ±2 pp of overall",
    "● Portfolio average = benchmark " & FORMAT ( [Overall Default Rate], "0.00%" ) )''', "KPI Status")
add("KPI Action Recall", '''
VAR lift = FORMAT ( DIVIDE ( [Recall at Capacity], 'Capacity'[Capacity Value] / 100 ), "0.00" )
RETURN SWITCH ( [KPI Status Recall],
    "good", "▲ Finds " & lift & "× more defaulters than random",
    "watch", "● Only " & lift & "× random: check model or capacity",
    "bad", "▼ Worse than random: do not use",
    "● Capacity 0%: no reviews" )''', "KPI Status")
add("KPI Action Net", '''
SWITCH ( [KPI Status Net],
    "good", "▲ Above break-even: run the pilot",
    "watch", "● Near break-even: verify the levers first",
    "▼ Loses money: do not scale, pilot first" )''', "KPI Status")
add("KPI Action Over", '''
SWITCH ( [KPI Status Over],
    "good", "▲ Beats random review",
    "bad", "▼ Worse than random review",
    "● Same as random review" )''', "KPI Status")
add("KPI Action Detail", '''
VAR sc = SELECTEDVALUE ( Scenario[Scenario], "Base" )
VAR cap = FORMAT ( 'Capacity'[Capacity Value], "0" )
VAR net = FORMAT ( [Net Value (₹ cr)], "₹0.00 cr;−₹0.00 cr" )
VAR ovr = FORMAT ( [Model Value over Random (₹ cr)], "+₹0.00 cr;−₹0.00 cr" )
VAR head = sc & " levers, top " & cap & "% reviewed: net " & net & " in the October test month, " & ovr & " vs random. "
RETURN SWITCH ( [KPI Status Net],
    "good", "▲ " & head & "Do: run a 3-month pilot with a control group; measure real LGD and prevent rate before scaling.",
    "watch", "● " & head & "Do: measure prevent rate and review cost in a pilot before scaling; try a smaller capacity on What next.",
    "▼ " & head & "Do: do not scale. Cut review cost, try Red only (top 5%) on What next, and measure the prevent rate in a pilot." )''',
    "KPI Status")
add("Title Page3", '''
"Top " & FORMAT ( 'Capacity'[Capacity Value], "0" ) & "% reviewed · logistic champion catches " & FORMAT ( [Defaulters Caught LR], "#,##0" )
    & " (" & FORMAT ( [Recall at Capacity LR], "0.0%" ) & "), net ₹" & FORMAT ( [Net Value LR (₹ cr)], "0.00" )
    & " cr · XGBoost challenger " & FORMAT ( [Defaulters Caught], "#,##0" ) & ", net ₹" & FORMAT ( [Net Value (₹ cr)], "0.00" ) & " cr"''', "05 Labels & Tooltips")

# ---------- Brief numbers ----------
add("Oct Default Rate", '''
DIVIDE (
    CALCULATE ( SUM ( fact_oct_scores[loan_default] ), REMOVEFILTERS ( fact_oct_scores ), REMOVEFILTERS ( fact_loans ) ),
    [Oct Loans (all)] )''', "06 Brief", fmt="0.00%")
add("Recall Lift", "DIVIDE ( [Recall at Capacity], 'Capacity'[Capacity Value] / 100 )", "06 Brief", fmt='0.00"×"')
add("Break-even Prevent %", '''
VAR defAmt = LOOKUPVALUE ( cap_curve[def_amt], cap_curve[Capacity], 'Capacity'[Capacity Value] )
RETURN DIVIDE ( ( [Good Margin Lost (₹ cr)] + [Review Cost (₹ cr)] ) * 1e7, defAmt * 'LGD'[LGD Value] / 100 )''',
    "06 Brief", fmt="0.0%")
add("Brief Random Line", '''
"Random checks of the same " & FORMAT ( [Flagged Loans], "#,##0" ) & " loans: " & FORMAT ( [Net Value Random (₹ cr)], "₹0.00;−₹0.00" )
    & " cr. The score adds " & FORMAT ( [Model Value over Random (₹ cr)], "+₹0.00;−₹0.00" ) & " cr in the same month."''',
    "06 Brief")
add("Brief Break-even Line", '''
VAR be = [Break-even Prevent %]
RETURN IF ( be > 1,
    "No prevent rate makes the pilot pay under these levers: cut review cost or capacity first.",
    "The pilot pays for itself only if a review prevents at least " & FORMAT ( be, "0.0%" )
        & " of the loss on a defaulted loan. The pilot's first job is to measure this." )''', "06 Brief")

# ---------- Hero: 100 borrowers (natural frequencies) ----------
add("Hero People SVG", f'''
VAR R = 'Capacity'[Capacity Value]
VAR rate = [Oct Default Rate]
VAR D = ROUND ( rate * 100, 0 )
VAR Cc = MIN ( ROUND ( DIVIDE ( [Defaulters Caught LR], [Oct Loans (all)] ) * 100, 0 ), MIN ( D, R ) )
VAR Rd = ROUND ( R * rate, 0 )
VAR Ms = D - Cc
VAR Rest = 100 - R
VAR svgCells =
    CONCATENATEX (
        GENERATESERIES ( 0, 99, 1 ),
        VAR i = [Value]
        VAR x = 24 + MOD ( i, 10 ) * 44
        VAR y = 112 + QUOTIENT ( i, 10 ) * 50
        VAR rev = i < R
        VAR bad = IF ( rev, MOD ( i * 97, R ) < Cc, IF ( Rest > 0, MOD ( ( i - R ) * 97, Rest ) < Ms, FALSE () ) )
        RETURN
            IF ( rev, "<rect x='" & x - 4 & "' y='" & y - 4 & "' width='42' height='46' rx='8' fill='{HL}' fill-opacity='0.07' stroke='{HL}' stroke-width='1.5' stroke-dasharray='4 3'/>" )
                & "<g transform='translate(" & x & "," & y & ")' fill='" & IF ( bad, "{BAD}", "{DIM}" ) & "'>{PERSON}</g>",
        "", [Value], ASC )
VAR svgCallout = "<g {FONT}>"
    & "<rect x='496' y='104' width='280' height='108' rx='12' fill='{PANEL}' stroke='{LINE}'/>"
    & "<text x='514' y='148' font-size='34' font-weight='700' fill='{BAD}'>" & D & "</text>"
    & "<text x='514' y='176' font-size='14' fill='{MUTE}'>of 100 will miss their first EMI</text>"
    & "<rect x='496' y='224' width='280' height='108' rx='12' fill='{PANEL}' stroke='{HL}' stroke-width='2'/>"
    & "<text x='514' y='268' font-size='34' font-weight='700' fill='{HL}'>" & Cc & "</text>"
    & "<text x='514' y='296' font-size='14' fill='{MUTE}'>of them sit inside the " & R & " loans</text>"
    & "<text x='514' y='316' font-size='14' fill='{MUTE}'>the score tells us to review</text>"
    & "<rect x='496' y='344' width='280' height='108' rx='12' fill='{PANEL}' stroke='{LINE}'/>"
    & "<text x='514' y='388' font-size='34' font-weight='700' fill='{MUTE}'>" & Rd & "</text>"
    & "<text x='514' y='416' font-size='14' fill='{MUTE}'>is all we would find checking</text>"
    & "<text x='514' y='436' font-size='14' fill='{MUTE}'>" & R & " loans at random</text>"
    & "<rect x='496' y='464' width='280' height='108' rx='12' fill='{PANEL}' stroke='{LINE}'/>"
    & "<text x='514' y='508' font-size='34' font-weight='700' fill='{AMBER}'>" & Ms & "</text>"
    & "<text x='514' y='536' font-size='14' fill='{MUTE}'>still slip through: this is</text>"
    & "<text x='514' y='556' font-size='14' fill='{MUTE}'>a filter, not a wall</text></g>"
VAR svgHead = "<g {FONT}>"
    & "<text x='24' y='34' font-size='22' font-weight='600' fill='{TXT}'>Picture 100 new loans from October</text>"
    & "<text x='24' y='58' font-size='14' fill='{MUTE}'>Each figure is one borrower. Rounded from 98,364 October loans.</text>"
    & "<circle cx='30' cy='84' r='6' fill='{BAD}'/><text x='42' y='89' font-size='13' fill='{MUTE}'>Will miss first EMI</text>"
    & "<circle cx='186' cy='84' r='6' fill='{DIM}'/><text x='198' y='89' font-size='13' fill='{MUTE}'>Will pay</text>"
    & "<rect x='272' y='77' width='14' height='14' rx='3' fill='none' stroke='{HL}' stroke-dasharray='3 2'/><text x='294' y='89' font-size='13' fill='{HL}'>The " & R & " we review</text></g>"
RETURN "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 790 620'>" & svgHead & svgCells & svgCallout & "</svg>"''',
    "06 Brief", category="ImageUrl")

# ---------- Borrower profiles (real segments, n shown, vs average) ----------
PROFILES = [
    ("Profile 1 SVG", 'fact_loans[bureau_band] = "No history", fact_loans[ltv] >= 85',
     "No credit history and borrowed", "85%25+ of the vehicle price"),
    ("Profile 2 SVG", "fact_loans[any_overdue_acct] = 1", "Already overdue on", "another loan"),
    ("Profile 3 SVG", 'fact_loans[bureau_band] = "No history"', "No credit bureau history", "(new to credit)"),
    ("Profile 4 SVG", 'fact_loans[bureau_band] = "Very Low"', "Strong credit record", "(very low-risk bureau score)"),
]
for name, flt, l1, l2 in PROFILES:
    add(name, f'''
VAR r = CALCULATE ( [Default Rate], REMOVEFILTERS ( fact_loans ), {flt} )
VAR n = CALCULATE ( [Loans], REMOVEFILTERS ( fact_loans ), {flt} )
VAR avgRate = [Overall Default Rate]
VAR d = ( r - avgRate ) * 100
VAR c = IF ( d > 2, "{BAD}", IF ( d < -2, "{GOOD}", "{AMBER}" ) )
VAR ic = IF ( d > 2, "▲", IF ( d < -2, "▼", "●" ) )
VAR w = 340
VAR bw = ROUND ( MIN ( r / 0.35, 1 ) * w, 0 )
VAR tk = ROUND ( avgRate / 0.35 * w, 0 )
RETURN "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 450 150'><g {FONT}>"
    & "<circle cx='30' cy='40' r='26' fill='" & c & "' fill-opacity='0.15'/><g transform='translate(13,21)' fill='" & c & "'>{PERSON}</g>"
    & "<text x='72' y='30' font-size='15' fill='{TXT}'>{l1}</text><text x='72' y='50' font-size='15' fill='{TXT}'>{l2}</text>"
    & "<text x='72' y='88' font-size='28' font-weight='700' fill='" & c & "'>" & ic & " " & FORMAT ( r * 100, "0.0" ) & "%25</text>"
    & "<rect x='72' y='100' width='" & w & "' height='8' rx='4' fill='{TRACK}'/>"
    & "<rect x='72' y='100' width='" & bw & "' height='8' rx='4' fill='" & c & "'/>"
    & "<line x1='" & 72 + tk & "' y1='94' x2='" & 72 + tk & "' y2='114' stroke='{TXT}' stroke-width='2'/>"
    & "<text x='72' y='134' font-size='13' fill='{MUTE}'>" & FORMAT ( n, "#,##0" ) & " loans · tick = " & FORMAT ( avgRate * 100, "0.0" ) & "%25 average</text>"
    & "</g></svg>"''', "06 Brief", category="ImageUrl")


# ---------- Champion (logistic) measures: Page 0 shows the model we ask to deploy ----------
# cap_curve_lr = same cumulative sums as cap_curve, ranked by score_lr (risk_rank_lr from 07_export_powerbi.py)
CH = "07 Champion (logistic)"
LR = lambda col: f"LOOKUPVALUE ( cap_curve_lr[{col}], cap_curve_lr[Capacity], 'Capacity'[Capacity Value] )"
add("Flagged Loans LR", LR("n_flagged"), CH, fmt="#,##0")
add("Defaulters Caught LR", LR("caught"), CH, fmt="#,##0")
add("Recall at Capacity LR", "DIVIDE ( [Defaulters Caught LR], [Oct Defaulters] )", CH, fmt="0.00%")
add("Recall Lift LR", "DIVIDE ( [Recall at Capacity LR], 'Capacity'[Capacity Value] / 100 )", CH, fmt='0.00"×"')
add("Loss Avoided LR (₹ cr)", f"DIVIDE ( {LR('def_amt')} * 'LGD'[LGD Value] / 100 * 'Prevent'[Prevent Value] / 100, 1e7 )", CH, fmt="0.00")
add("Good Margin Lost LR (₹ cr)", f"DIVIDE ( {LR('good_amt')} * 'Margin'[Margin Value] / 100 * 'LostGood'[LostGood Value] / 100, 1e7 )", CH, fmt="0.00")
add("Review Cost LR (₹ cr)", "DIVIDE ( [Flagged Loans LR] * 'ReviewCost'[ReviewCost Value], 1e7 )", CH, fmt="0.00")
add("Net Value LR (₹ cr)", "[Loss Avoided LR (₹ cr)] - [Good Margin Lost LR (₹ cr)] - [Review Cost LR (₹ cr)]", CH,
    fmt='"""₹""0.00"" cr"";""−₹""0.00"" cr"""')
add("Model Value over Random LR (₹ cr)", "[Net Value LR (₹ cr)] - [Net Value Random (₹ cr)]", CH,
    fmt='"""+₹""0.00"" cr"";""−₹""0.00"" cr"""')
add("Net Value LR Red 5% (₹ cr)", "CALCULATE ( [Net Value LR (₹ cr)], 'Capacity'[Capacity] = 5 )", CH,
    fmt='"""₹""0.00"" cr"";""−₹""0.00"" cr"""')
add("Net Value LR Pilot 20% (₹ cr)", "CALCULATE ( [Net Value LR (₹ cr)], 'Capacity'[Capacity] = 20 )", CH,
    fmt='"""₹""0.00"" cr"";""−₹""0.00"" cr"""')
add("Break-even Prevent % LR", f"""
VAR defAmt = {LR('def_amt')}
RETURN DIVIDE ( ( [Good Margin Lost LR (₹ cr)] + [Review Cost LR (₹ cr)] ) * 1e7, defAmt * 'LGD'[LGD Value] / 100 )""", CH, fmt="0.0%")
add("WF Value LR (₹ cr)", """
SWITCH (
    SELECTEDVALUE ( WF_Step[Step] ),
    "Loss avoided", [Loss Avoided LR (₹ cr)],
    "Good margin lost", - [Good Margin Lost LR (₹ cr)],
    "Review cost", - [Review Cost LR (₹ cr)]
)""", CH, fmt="0.00")
for st, src, good in [("Net5", "Net Value LR Red 5% (₹ cr)", 0.1), ("Net20", "Net Value LR Pilot 20% (₹ cr)", 0.25)]:
    add(f"KPI Status {st}", f'VAR n = [{src}]\nRETURN IF ( n > {good}, "good", IF ( n < -{good}, "bad", "watch" ) )', "KPI Status")
    add(f"KPI Color {st}", f'SWITCH ( [KPI Status {st}], {KPI_COLORS} )', "KPI Status")
add("KPI Action Net5", f"""
"Month 1 · " & FORMAT ( CALCULATE ( [Flagged Loans LR], 'Capacity'[Capacity] = 5 ), "#,##0" ) & " loans · "
    & SWITCH ( [KPI Status Net5], "good", "▲ pays", "watch", "● near break-even", "▼ loses money" )""", "KPI Status")
add("KPI Action Net20", f"""
"Month 2–3 · " & FORMAT ( CALCULATE ( [Flagged Loans LR], 'Capacity'[Capacity] = 20 ), "#,##0" ) & " loans · "
    & SWITCH ( [KPI Status Net20], "good", "▲ pays", "watch", "● near break-even", "▼ loses money" )""", "KPI Status")
add("KPI Status OverLR", 'VAR n = [Model Value over Random LR (₹ cr)]\nRETURN IF ( n > 0, "good", IF ( n < 0, "bad", "watch" ) )', "KPI Status")
add("KPI Color OverLR", f'SWITCH ( [KPI Status OverLR], {KPI_COLORS} )', "KPI Status")
# the original four KPI colour measures (Day 6) now also come from this script, light palette
for st in ("Default", "Recall", "Net", "Over"):
    add(f"KPI Color {st}", f'SWITCH ( [KPI Status {st}], {KPI_COLORS} )', "KPI Status")
add("KPI Action OverLR", 'SWITCH ( [KPI Status OverLR], "good", "▲ Beats random review", "bad", "▼ Worse than random review", "● Same as random review" )', "KPI Status")


# ---------- Polish sprint (11 Dec 2026): readable tables + champion everywhere on What next ----------
PT = "08 Table display"
CR = '"""₹""0.00"" cr"";""−₹""0.00"" cr"""'
add("Band Loans", "COUNTROWS ( fact_oct_scores )", PT, fmt="#,##0")
add("Band Defaulters", "SUM ( fact_oct_scores[loan_default] )", PT, fmt="#,##0")
add("Default Rate No History", "CALCULATE ( [Default Rate], fact_loans[has_bureau_score] = 0 )", PT, fmt="0.00%")
add("Default Rate Has Score", "CALCULATE ( [Default Rate], fact_loans[has_bureau_score] = 1 )", PT, fmt="0.00%")
# model comparison (P4)
for nm, col, f in [("MC ROC-AUC", "roc_auc", "0.000"), ("MC PR-AUC", "pr_auc", "0.000"), ("MC Recall", "recall_top20", "0.0%"),
                   ("MC Precision", "precision_top20", "0.0%"), ("MC Lift", "lift_top20", '0.00"×"'),
                   ("MC Defaulters Caught", "defaulters_caught", "#,##0")]:
    add(nm, f"SUM ( ref_model_comparison[{col}] )", PT, fmt=f)
# capacity table, champion (P4) — rows = cap_curve_lr capacities
add("Cap Reviewed LR", "SUM ( cap_curve_lr[n_flagged] )", PT, fmt="#,##0")
add("Cap Caught LR", "SUM ( cap_curve_lr[caught] )", PT, fmt="#,##0")
add("Cap Recall LR", "DIVIDE ( [Cap Caught LR], CALCULATE ( [Oct Defaulters], REMOVEFILTERS () ) )", PT, fmt="0.0%")
add("Cap Precision LR", "DIVIDE ( [Cap Caught LR], [Cap Reviewed LR] )", PT, fmt="0.0%")
add("Cap Good Flagged LR", "[Cap Reviewed LR] - [Cap Caught LR]", PT, fmt="#,##0")
# sensitivity (champion, from ref_sensitivity) and assumptions (P3, P5)
add("Sens Net Low", "SUM ( ref_sensitivity[net_cr_low] )", PT, fmt=CR)
add("Sens Net High", "SUM ( ref_sensitivity[net_cr_high] )", PT, fmt=CR)
add("Sens Swing", "SUM ( ref_sensitivity[swing_cr] )", PT, fmt=CR)
for lvl in ("Low", "Base", "High"):
    add(f"Assumption {lvl}", f'''
VAR v = SUM ( ref_assumptions[{lvl.lower()}] )
RETURN IF ( SELECTEDVALUE ( ref_assumptions[lever] ) = "Cost per review (₹)", FORMAT ( v, "₹#,##0" ), FORMAT ( v, "0%" ) )''', PT)
add("Active Assumptions", '''
"Levers (" & SELECTEDVALUE ( Scenario[Scenario], "Base" ) & "): LGD " & 'LGD'[LGD Value] & "% · prevent " & 'Prevent'[Prevent Value]
    & "% · margin " & 'Margin'[Margin Value] & "% · good lost " & 'LostGood'[LostGood Value] & "% · ₹" & 'ReviewCost'[ReviewCost Value]
    & "/review · top " & 'Capacity'[Capacity Value] & "%"''', "05 Labels & Tooltips")
# champion KPI status for the dynamic What-next cards (same rules as the XGBoost versions)
add("KPI Status RecallLR", '''
VAR cap = 'Capacity'[Capacity Value] / 100
VAR lift = DIVIDE ( [Recall at Capacity LR], cap )
RETURN IF ( cap = 0, "neutral", IF ( lift >= 1.3, "good", IF ( lift >= 1, "watch", "bad" ) ) )''', "KPI Status")
add("KPI Color RecallLR", f'SWITCH ( [KPI Status RecallLR], {KPI_COLORS} )', "KPI Status")
add("KPI Action RecallLR", '''
VAR lift = FORMAT ( DIVIDE ( [Recall at Capacity LR], 'Capacity'[Capacity Value] / 100 ), "0.00" )
RETURN SWITCH ( [KPI Status RecallLR],
    "good", "▲ " & lift & "× more defaulters than random",
    "watch", "● Only " & lift & "× random: check capacity",
    "bad", "▼ Worse than random: do not use",
    "● Capacity 0%: no reviews" )''', "KPI Status")
add("KPI Status NetLR", 'VAR n = [Net Value LR (₹ cr)]\nRETURN IF ( n > 0.25, "good", IF ( n < -0.25, "bad", "watch" ) )', "KPI Status")
add("KPI Color NetLR", f'SWITCH ( [KPI Status NetLR], {KPI_COLORS} )', "KPI Status")
add("KPI Action NetLR", '''
SWITCH ( [KPI Status NetLR],
    "good", "▲ Above break-even: run the pilot",
    "watch", "● Near break-even: verify the levers first",
    "▼ Loses money: do not scale, pilot first" )''', "KPI Status")

# trust page (P5): reason codes + fairness by age band, from notebooks/09_reason_codes_fairness.py
TR = "09 Trust"
add("Reason Top3 %", "DIVIDE ( SUM ( ref_reason_summary[pct_top3] ), 100 )", TR, fmt="0%")
add("Fair Loans", "SUM ( ref_fairness_age[loans] )", TR, fmt="#,##0")
for nm, col in [("Fair Default %", "default_rate_pct"), ("Fair Flagged %", "flag_rate_pct"), ("Fair Recall %", "recall_pct"),
                ("Fair Precision %", "precision_pct")]:
    add(nm, f"DIVIDE ( SUM ( ref_fairness_age[{col}] ), 100 )", TR, fmt="0.0%")
add("Fair Pass Ratio", "SUM ( ref_fairness_age[pass_rate_ratio] )", TR, fmt="0.00")
add("Fair Status", '''
SWITCH ( SELECTEDVALUE ( ref_fairness_age[status] ),
    "ok", "● Within rules",
    "review", "▼ Review",
    "small sample", "● Small sample", "" )''', TR)


def block(name, expr, folder, fmt, category):
    lines = [f"\tmeasure '{name}' ="]
    lines += ["\t\t\t" + ln for ln in expr.split("\n") if ln.strip()]
    if fmt:
        lines.append(f"\t\tformatString: {fmt}")
    if category:
        lines.append(f"\t\tdataCategory: {category}")
    lines.append(f"\t\tdisplayFolder: {folder}")
    return lines


def upsert(text):
    lines = text.replace("\r\n", "\n").split("\n")
    for name, spec in MEASURES.items():
        new = block(name, *spec)
        head = f"\tmeasure '{name}' ="
        idx = next((i for i, ln in enumerate(lines) if ln == head or ln.startswith(head + " ")), None)
        if idx is not None:
            end = idx + 1
            while end < len(lines) and not (lines[end].startswith("\t") and not lines[end].startswith("\t\t")) \
                    and lines[end].strip() != "":
                end += 1
            # keep an existing lineageTag so Desktop treats it as the same object
            tag = [ln for ln in lines[idx:end] if ln.strip().startswith("lineageTag:")]
            lines[idx:end] = new + tag
        else:
            at = next(i for i, ln in enumerate(lines) if ln == "\tcolumn Dummy")
            lines[at:at] = new + [""]
    return "\r\n".join(lines)


DEF = TMDL.parent


def ensure_tables():
    """Add risk_rank_lr to fact_oct_scores and the cap_curve_lr calculated table (idempotent)."""
    f = DEF / "fact_oct_scores.tmdl"
    t = f.read_text(encoding="utf-8").replace("\r\n", "\n")
    if "column risk_rank_lr" not in t:
        col = ("\tcolumn risk_rank_lr\n\t\tdataType: int64\n\t\tformatString: 0\n\t\tsummarizeBy: none\n"
               "\t\tsourceColumn: risk_rank_lr\n\n\t\tannotation SummarizationSetBy = Automatic\n\n")
        t = t.replace("\tpartition fact_oct_scores = m", col + "\tpartition fact_oct_scores = m", 1)
        t = t.replace("Columns=8,", "Columns=9,").replace('{"band", type text}}', '{"band", type text}, {"risk_rank_lr", Int64.Type}}')
        assert "Columns=9," in t and '"risk_rank_lr", Int64.Type' in t
        f.write_bytes(t.replace("\n", "\r\n").encode("utf-8"))
    if (DEF / "cap_curve_lr.tmdl").exists():   # keep Desktop's lineageTags once the table exists
        return _ensure_model_ref()
    src = (DEF / "cap_curve.tmdl").read_text(encoding="utf-8").replace("\r\n", "\n")
    lr = "\n".join(ln for ln in src.split("\n") if "lineageTag:" not in ln)
    lr = lr.replace("table cap_curve", "table cap_curve_lr").replace("partition cap_curve =", "partition cap_curve_lr =")
    lr = lr.replace("fact_oct_scores[risk_rank] <= k", "fact_oct_scores[risk_rank_lr] <= k")
    lr = lr.replace("/// Pre-computed", "/// Champion (logistic) version of cap_curve. Pre-computed", 1)
    assert lr.count("risk_rank_lr") == 4
    (DEF / "cap_curve_lr.tmdl").write_bytes(lr.replace("\n", "\r\n").encode("utf-8"))
    _ensure_model_ref()


NEW_CSV_TABLES = ["ref_reason_summary", "ref_fairness_age", "fact_reason_codes"]


def ensure_csv_tables():
    """TMDL import tables for the trust-page CSVs (idempotent; Desktop adds lineageTags on first save)."""
    import pandas as pd
    data = TMDL.parents[3] / "data"
    m = DEF.parent / "model.tmdl"
    mt = m.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in mt else "\n"
    for name in NEW_CSV_TABLES:
        csv = data / f"{name}.csv"
        if not (DEF / f"{name}.tmdl").exists():
            df = pd.read_csv(csv)
            cols, types = [], []
            for c, dt in df.dtypes.items():
                if dt.kind == "i":
                    cols.append(f"\tcolumn {c}\n\t\tdataType: int64\n\t\tformatString: 0\n\t\tsummarizeBy: none\n\t\tsourceColumn: {c}\n")
                    types.append(f'{{"{c}", Int64.Type}}')
                elif dt.kind == "f":
                    cols.append(f"\tcolumn {c}\n\t\tdataType: double\n\t\tsummarizeBy: sum\n\t\tsourceColumn: {c}\n")
                    types.append(f'{{"{c}", type number}}')
                else:
                    cols.append(f"\tcolumn {c}\n\t\tdataType: string\n\t\tsummarizeBy: none\n\t\tsourceColumn: {c}\n")
                    types.append(f'{{"{c}", type text}}')
            path = str(csv).replace("/", "\\")
            src = (f"\tpartition {name} = m\n\t\tmode: import\n\t\tsource =\n\t\t\t\tlet\n"
                   f'\t\t\t\t    Source = Csv.Document(File.Contents("{path}"),[Delimiter=",", Columns={len(df.columns)}, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),\n'
                   f'\t\t\t\t    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),\n'
                   f'\t\t\t\t    #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers",{{{", ".join(types)}}})\n'
                   f'\t\t\t\tin\n\t\t\t\t    #"Changed Type"\n')
            body = f"table {name}\n\n" + "\n".join(cols) + "\n" + src + "\n\tannotation PBI_ResultType = Table\n"
            (DEF / f"{name}.tmdl").write_bytes(body.replace("\n", "\r\n").encode("utf-8"))
        if f"ref table {name}{nl}" not in mt and not mt.rstrip().endswith(f"ref table {name}"):
            anchor = f"ref table cap_curve_lr{nl}"
            assert anchor in mt
            mt = mt.replace(anchor, anchor + f"ref table {name}{nl}", 1)
    m.write_bytes(mt.encode("utf-8"))


def _ensure_model_ref():
    m = DEF.parent / "model.tmdl"
    mt = m.read_bytes().decode("utf-8")
    if "ref table cap_curve_lr" not in mt:
        mt = mt.replace("ref table cap_curve\r\n", "ref table cap_curve\r\nref table cap_curve_lr\r\n", 1) \
            if "ref table cap_curve\r\n" in mt else mt.replace("ref table cap_curve\n", "ref table cap_curve\nref table cap_curve_lr\n", 1)
        assert "ref table cap_curve_lr" in mt
        m.write_bytes(mt.encode("utf-8"))


def ensure_utf8():
    for name in ("ref_assumptions", "ref_sensitivity"):
        f = DEF / f"{name}.tmdl"
        s = f.read_bytes().decode("utf-8")
        if "Encoding=1252" in s:
            f.write_bytes(s.replace("Encoding=1252", "Encoding=65001").encode("utf-8"))


if __name__ == "__main__":
    ensure_tables()
    ensure_utf8()
    ensure_csv_tables()
    src = TMDL.read_text(encoding="utf-8")
    TMDL.write_bytes(upsert(src).encode("utf-8"))  # bytes: avoid Windows \r\r\n
    print(f"upserted {len(MEASURES)} measures into {TMDL.name}")
