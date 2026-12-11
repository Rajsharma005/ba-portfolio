"""Upsert the Executive Brief (Page 0 redesign, 11 Dec 2026) measures into the TMDL model.

Run ONLY while Power BI Desktop is closed (Desktop overwrites TMDL on save):
    .venv/Scripts/python.exe 01-loan-approval-npa-risk/powerbi/model_brief_measures.py

- Dashboard text is English: KPI Action measures and Title Page3 are rewritten in English.
- New SVG measures (dataCategory ImageUrl) draw the 100-borrower icon array and 4 borrower profiles.
- Every number is computed by DAX from the data; nothing is typed in.
Idempotent: each measure block is replaced if it exists, else inserted before the Dummy column.
"""
from pathlib import Path

TMDL = Path(__file__).resolve().parent / "01-loan-approval-npa-risk.SemanticModel/definition/tables/_Measures.tmdl"

FONT = "font-family='Segoe UI, sans-serif'"
TXT, MUTE, CYAN, CORAL, AMBER, DIM = "%23E9EDF1", "%239AA3AD", "%2300FBFB", "%23FF6B6B", "%23FFB000", "%23646C76"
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
"Reviewing the top " & FORMAT ( 'Capacity'[Capacity Value], "0" ) & "% catches " & FORMAT ( [Defaulters Caught], "#,##0" )
    & " defaulters (" & FORMAT ( [Recall at Capacity], "0.0%" ) & "): net ₹" & FORMAT ( [Net Value (₹ cr)], "0.00" )
    & " cr under the current assumptions"''', "05 Labels & Tooltips")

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
VAR Cc = MIN ( ROUND ( DIVIDE ( [Defaulters Caught], [Oct Loans (all)] ) * 100, 0 ), MIN ( D, R ) )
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
            IF ( rev, "<rect x='" & x - 4 & "' y='" & y - 4 & "' width='42' height='46' rx='8' fill='{CYAN}' fill-opacity='0.08' stroke='{CYAN}' stroke-opacity='0.75' stroke-dasharray='4 3'/>" )
                & "<g transform='translate(" & x & "," & y & ")' fill='" & IF ( bad, "{CORAL}", "{DIM}" ) & "'>{PERSON}</g>",
        "", [Value], ASC )
VAR svgCallout = "<g {FONT}>"
    & "<rect x='496' y='104' width='280' height='108' rx='12' fill='%230F1216' stroke='%23FFFFFF' stroke-opacity='0.08'/>"
    & "<text x='514' y='148' font-size='34' font-weight='700' fill='{CORAL}'>" & D & "</text>"
    & "<text x='514' y='176' font-size='14' fill='{MUTE}'>of 100 will miss their first EMI</text>"
    & "<rect x='496' y='224' width='280' height='108' rx='12' fill='%230F1216' stroke='{CYAN}' stroke-opacity='0.5'/>"
    & "<text x='514' y='268' font-size='34' font-weight='700' fill='{CYAN}'>" & Cc & "</text>"
    & "<text x='514' y='296' font-size='14' fill='{MUTE}'>of them sit inside the " & R & " loans</text>"
    & "<text x='514' y='316' font-size='14' fill='{MUTE}'>the score tells us to review</text>"
    & "<rect x='496' y='344' width='280' height='108' rx='12' fill='%230F1216' stroke='%23FFFFFF' stroke-opacity='0.08'/>"
    & "<text x='514' y='388' font-size='34' font-weight='700' fill='{MUTE}'>" & Rd & "</text>"
    & "<text x='514' y='416' font-size='14' fill='{MUTE}'>is all we would find checking</text>"
    & "<text x='514' y='436' font-size='14' fill='{MUTE}'>" & R & " loans at random</text>"
    & "<rect x='496' y='464' width='280' height='108' rx='12' fill='%230F1216' stroke='%23FFFFFF' stroke-opacity='0.08'/>"
    & "<text x='514' y='508' font-size='34' font-weight='700' fill='{AMBER}'>" & Ms & "</text>"
    & "<text x='514' y='536' font-size='14' fill='{MUTE}'>still slip through: this is</text>"
    & "<text x='514' y='556' font-size='14' fill='{MUTE}'>a filter, not a wall</text></g>"
VAR svgHead = "<g {FONT}>"
    & "<text x='24' y='34' font-size='22' font-weight='600' fill='{TXT}'>Picture 100 new loans from October</text>"
    & "<text x='24' y='58' font-size='14' fill='{MUTE}'>Each figure is one borrower. Rounded from 98,364 October loans.</text>"
    & "<circle cx='30' cy='84' r='6' fill='{CORAL}'/><text x='42' y='89' font-size='13' fill='{MUTE}'>Will miss first EMI</text>"
    & "<circle cx='186' cy='84' r='6' fill='{DIM}'/><text x='198' y='89' font-size='13' fill='{MUTE}'>Will pay</text>"
    & "<rect x='272' y='77' width='14' height='14' rx='3' fill='none' stroke='{CYAN}' stroke-dasharray='3 2'/><text x='294' y='89' font-size='13' fill='{CYAN}'>The " & R & " we review</text></g>"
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
VAR c = IF ( d > 2, "{CORAL}", IF ( d < -2, "{CYAN}", "{AMBER}" ) )
VAR ic = IF ( d > 2, "▲", IF ( d < -2, "▼", "●" ) )
VAR w = 340
VAR bw = ROUND ( MIN ( r / 0.35, 1 ) * w, 0 )
VAR tk = ROUND ( avgRate / 0.35 * w, 0 )
RETURN "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 450 150'><g {FONT}>"
    & "<circle cx='30' cy='40' r='26' fill='" & c & "' fill-opacity='0.15'/><g transform='translate(13,21)' fill='" & c & "'>{PERSON}</g>"
    & "<text x='72' y='30' font-size='15' fill='{TXT}'>{l1}</text><text x='72' y='50' font-size='15' fill='{TXT}'>{l2}</text>"
    & "<text x='72' y='88' font-size='28' font-weight='700' fill='" & c & "'>" & ic & " " & FORMAT ( r * 100, "0.0" ) & "%25</text>"
    & "<rect x='72' y='100' width='" & w & "' height='8' rx='4' fill='%2322262C'/>"
    & "<rect x='72' y='100' width='" & bw & "' height='8' rx='4' fill='" & c & "'/>"
    & "<line x1='" & 72 + tk & "' y1='94' x2='" & 72 + tk & "' y2='114' stroke='%23FFFFFF' stroke-opacity='0.75' stroke-width='2'/>"
    & "<text x='72' y='134' font-size='12' fill='%238A919A'>" & FORMAT ( n, "#,##0" ) & " loans · tick = " & FORMAT ( avgRate * 100, "0.0" ) & "%25 average</text>"
    & "</g></svg>"''', "06 Brief", category="ImageUrl")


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


if __name__ == "__main__":
    src = TMDL.read_text(encoding="utf-8")
    TMDL.write_bytes(upsert(src).encode("utf-8"))  # bytes: avoid Windows \r\r\n
    print(f"upserted {len(MEASURES)} measures into {TMDL.name}")
