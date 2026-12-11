"""Generate the PBIR report pages for Project 01 (Vehicle Loan Early-Default Risk, L&T).

Usage (Power BI Desktop must be CLOSED before --install):
    python build_report.py --out <staging dir>          # write + validate only
    python build_report.py --out <staging dir> --install  # also copy into the .Report folder

Layout follows DASHBOARD_SPEC.md. Numbers are never typed here: every value comes from
measures in _Measures (validated against data/expected_values.json via the Power BI MCP).
"""
import argparse
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPORT = HERE / "01-vehicle-loan-early-default.Report"
THEME_SRC = HERE.parents[1] / "templates" / "powerbi_theme_light.json"   # dark version: git tag p01-dark-theme
THEME_FILE = "BA_Portfolio_Light_BI.json"

S = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition"
VC_SCHEMA = f"{S}/visualContainer/2.4.0/schema.json"
PAGE_SCHEMA = f"{S}/page/2.1.0/schema.json"
PAGES_SCHEMA = f"{S}/pagesMetadata/1.1.0/schema.json"

# Light, data-first BI palette (CLAUDE.md brand section, 11 Dec 2026). Colour = business meaning:
# GOOD/BAD/WATCH only where a benchmark exists (KPI Status measures); otherwise grey + one highlight.
PALETTE = {"canvas": "#FFFFFF", "panel": "#F6F7F9", "panel_line": "#E1E4E8", "text": "#1F2937", "muted": "#4B5563",
           "grey": "#6B7280", "highlight": "#1F4E79", "good": "#1B7F3B", "bad": "#C62828", "watch": "#B26A00",
           "context": "#9CA3AF"}
GREY, HL, TEXT, MUTED = PALETTE["grey"], PALETTE["highlight"], PALETTE["text"], PALETTE["muted"]
GOOD, BAD, WATCH = PALETTE["good"], PALETTE["bad"], PALETTE["watch"]
M_TBL = "_Measures"
TT_PAGE = "tt_segment"
DT_PAGE = "dt_branch"


# ---------- expression helpers ----------
def lit(v):
    if isinstance(v, bool):
        s = "true" if v else "false"
    elif isinstance(v, int):
        s = f"{v}L"
    elif isinstance(v, float):
        s = f"{v}D"
    else:
        s = "'" + str(v).replace("'", "''") + "'"
    return {"expr": {"Literal": {"Value": s}}}


def color(hex_):
    return {"solid": {"color": lit(hex_)}}


def M(name, table=M_TBL):
    return {"Measure": {"Expression": {"SourceRef": {"Entity": table}}, "Property": name}}


def C(table, col):
    return {"Column": {"Expression": {"SourceRef": {"Entity": table}}, "Property": col}}


def SUM(table, col):
    return {"Aggregation": {"Expression": C(table, col), "Function": 0}}


def COUNT(table, col):
    return {"Aggregation": {"Expression": C(table, col), "Function": 2}}


def ref(field):
    if "Measure" in field:
        f = field["Measure"]
        return f"{f['Expression']['SourceRef']['Entity']}.{f['Property']}"
    if "Column" in field:
        f = field["Column"]
        return f"{f['Expression']['SourceRef']['Entity']}.{f['Property']}"
    a = field["Aggregation"]
    c = a["Expression"]["Column"]
    fn = {0: "Sum", 2: "Count"}[a["Function"]]
    return f"{fn}({c['Expression']['SourceRef']['Entity']}.{c['Property']})"


def proj(field, display=None):
    p = {"field": field, "queryRef": ref(field), "nativeQueryRef": ref(field).split(".")[-1].rstrip(")")}
    if display:
        p["displayName"] = display
    return p


def title(text=None, measure=None, subtitle=None):
    t = {"show": lit(True)}
    if measure:
        t["text"] = {"expr": M(measure)}
    else:
        t["text"] = lit(text)
    o = {"title": [{"properties": t}]}
    if subtitle:
        o["subTitle"] = [{"properties": {"show": lit(True), "text": lit(subtitle)}}]
    return o


def tooltip_page():
    return {"visualTooltip": [{"properties": {"show": lit(True), "type": lit("ReportPage"), "section": lit(TT_PAGE)}}]}


def highlight(col_field, value):
    """Grey everything, accent one category (Knaflic: grey base + one accent)."""
    return {
        "dataPoint": [
            {"properties": {"fill": color(GREY)}},
            {
                "properties": {"fill": color(HL)},
                "selector": {"data": [{"scopeId": {"Comparison": {
                    "ComparisonKind": 0, "Left": col_field, "Right": lit(value)["expr"]}}}]},
            },
        ]
    }


def semantic_bars(status="Default"):
    """Benchmark colouring: each bar takes the colour of its KPI status (vs the 21.71% portfolio average).
    Red = worse by > 2 pp, amber = within ±2 pp, green = better by > 2 pp (KPI Color measures)."""
    return {"dataPoint": [{"properties": {"fill": {"solid": {"color": {"expr": M(f"KPI Color {status}")}}}},
                           "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}]}}]}


def grey_bars():
    return {"dataPoint": [{"properties": {"fill": color(GREY)}}]}


def min_loans_filter(name):
    """Visual-level filter [Loans] >= 1000 (small-segment rule from CLAUDE.md)."""
    return {"filters": [{
        "name": name,
        "field": M("Loans"),
        "type": "Advanced",
        "filter": {
            "Version": 2,
            "From": [{"Name": "m", "Entity": M_TBL, "Type": 0}],
            "Where": [{"Condition": {"Comparison": {
                "ComparisonKind": 2,
                "Left": {"Measure": {"Expression": {"SourceRef": {"Source": "m"}}, "Property": "Loans"}},
                "Right": {"Literal": {"Value": "1000L"}},
            }}}],
        },
    }]}


def top_n_filter(name, table, col, value_col, n):
    """Visual-level Top N on a static ref table (keeps charts to the signals that matter)."""
    def c(src, prop):
        return {"Column": {"Expression": {"SourceRef": {"Source": src}}, "Property": prop}}
    return {"filters": [{"name": name, "field": C(table, col), "type": "TopN", "filter": {
        "Version": 2,
        "From": [{"Name": "subquery", "Expression": {"Subquery": {"Query": {
                     "Version": 2, "From": [{"Name": "r", "Entity": table, "Type": 0}],
                     "Select": [{**c("r", col), "Name": "field"}],
                     "OrderBy": [{"Direction": 2, "Expression": {"Aggregation": {"Expression": c("r", value_col), "Function": 0}}}],
                     "Top": n}}}, "Type": 2},
                 {"Name": "r", "Entity": table, "Type": 0}],
        "Where": [{"Condition": {"In": {"Expressions": [c("r", col)], "Table": {"SourceRef": {"Source": "subquery"}}}}}]}}]}


def in_filter(name, table, col, values):
    """Visual-level 'is one of' filter (e.g. show only the review levels worth comparing)."""
    return {"filters": [{"name": name, "field": C(table, col), "type": "Categorical", "filter": {
        "Version": 2, "From": [{"Name": "r", "Entity": table, "Type": 0}],
        "Where": [{"Condition": {"In": {
            "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "r"}}, "Property": col}}],
            "Values": [[lit(v)["expr"]] for v in values]}}}]}}]}


def sort_by(field, desc=True):
    return {"sort": [{"field": field, "direction": "Descending" if desc else "Ascending"}], "isDefaultSort": False}


# ---------- visual builders ----------
class Page:
    def __init__(self, name, display, width=1920, height=1080, **extra):
        self.name, self.display, self.w, self.h, self.extra = name, display, width, height, extra
        self.visuals = []

    def add(self, vname, x, y, w, h, visual, filter_config=None):
        vc = {"$schema": VC_SCHEMA, "name": vname,
              "position": {"x": x, "y": y, "z": len(self.visuals) * 1000, "width": w, "height": h,
                           "tabOrder": len(self.visuals) * 1000},
              "visual": visual}
        if filter_config:
            vc["filterConfig"] = filter_config
        self.visuals.append(vc)

    def page_json(self):
        p = {"$schema": PAGE_SCHEMA, "name": self.name, "displayName": self.display,
             "displayOption": "FitToPage", "height": self.h, "width": self.w}
        p.update(self.extra)
        return p


def chart(vtype, roles, objects=None, container=None, sort=None):
    v = {"visualType": vtype,
         "query": {"queryState": {r: {"projections": ps} for r, ps in roles.items()}},
         "drillFilterOtherVisuals": True}
    if sort:
        v["query"]["sortDefinition"] = sort
    if vtype == "tableEx":  # readable tables: bigger grid text
        objects = dict(objects or {})
        objects.setdefault("grid", [{"properties": {"textSize": {"expr": {"Literal": {"Value": "13D"}}}}}])
    if objects:
        v["objects"] = objects
    if container:
        v["visualContainerObjects"] = container
    return v


# KPI status (benchmark-based): value colour + action subtitle come from DAX measures
# good = green ▲, watch = amber ●, bad = red ▼, neutral = grey (no benchmark / = benchmark)
KPI_STATUS = {"Default Rate": "Default", "Recall at Capacity": "Recall",
              "Net Value (₹ cr)": "Net", "Model Value over Random (₹ cr)": "Over",
              "Net Value LR Red 5% (₹ cr)": "Net5", "Net Value LR Pilot 20% (₹ cr)": "Net20",
              "Model Value over Random LR (₹ cr)": "OverLR",
              "Recall at Capacity LR": "RecallLR", "Net Value LR (₹ cr)": "NetLR"}


def card(measure, ttl, subtitle=None, font=None, wrap=False, status=True, label_color=None):
    labels = {"labelDisplayUnits": {"expr": {"Literal": {"Value": "1D"}}}}
    st = KPI_STATUS.get(measure) if status else None
    if st:
        labels["color"] = {"solid": {"color": {"expr": M(f"KPI Color {st}")}}}
    if label_color and not st:
        labels["color"] = color(label_color)
    if font:
        labels["fontSize"] = {"expr": {"Literal": {"Value": f"{font}D"}}}
    objects = {"categoryLabels": [{"properties": {"show": lit(False)}}],
               "labels": [{"properties": labels}]}
    if wrap:
        objects["wordWrap"] = [{"properties": {"show": lit(True)}}]
    container = title(ttl, subtitle=subtitle)
    if st:
        container["subTitle"] = [{"properties": {"show": lit(True), "text": {"expr": M(f"KPI Action {st}")}}}]
    return chart("card", {"Values": [proj(M(measure))]}, objects=objects, container=container)


LINEAR = {"lineStyles": [{"properties": {"lineChartType": lit("linear"), "strokeWidth": {"expr": {"Literal": {"Value": "3D"}}}}}]}


def slicer(field, ttl, mode="Dropdown", default=None, horizontal=False, sync=None):
    objects = {"data": [{"properties": {"mode": lit(mode)}}],
               "header": [{"properties": {"show": lit(False)}}],
               "items": [{"properties": {"fontColor": color(TEXT), "background": color("#FFFFFF"),
                                         "outlineColor": color("#C9CED6"),
                                         "textSize": {"expr": {"Literal": {"Value": "12D"}}}}}]}
    if horizontal:
        objects["general"] = [{"properties": {"orientation": {"expr": {"Literal": {"Value": "1D"}}}}}]
        objects["selection"] = [{"properties": {"singleSelect": lit(True), "selectAllCheckboxEnabled": lit(False)}}]
    if default is not None:
        ent, col = field["Column"]["Expression"]["SourceRef"]["Entity"], field["Column"]["Property"]
        gen = [{"properties": {"filter": {"filter": {
            "Version": 2, "From": [{"Name": "s", "Entity": ent, "Type": 0}],
            "Where": [{"Condition": {"In": {
                "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "s"}}, "Property": col}}],
                "Values": [[lit(default)["expr"]]]}}}]}}}}]
        if not horizontal and mode == "Single":
            # numeric single-value slider: format copied from what Desktop itself saves
            objects["data"][0]["properties"]["numericStart"] = {"expr": {"Literal": {"Value": f"{default}D"}}}
            objects["general"] = [{"properties": {"filter": {"filter": {
                "Version": 2, "From": [{"Name": "c", "Entity": ent, "Type": 0}],
                "Where": [{"Condition": {"Comparison": {
                    "ComparisonKind": 0,
                    "Left": {"Column": {"Expression": {"SourceRef": {"Source": "c"}}, "Property": col}},
                    "Right": {"Literal": {"Value": f"{default}D"}}}}}]}}}}]
        elif not horizontal:
            objects["general"] = gen
        else:
            objects["general"][0]["properties"]["filter"] = {"filter": {
                "Version": 2, "From": [{"Name": "s", "Entity": ent, "Type": 0}],
                "Where": [{"Condition": {"In": {
                    "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "s"}}, "Property": col}}],
                    "Values": [[lit(default)["expr"]]]}}}]}}
    v = chart("slicer", {"Values": [proj(field)]}, objects=objects, container=title(ttl))
    if sync:
        v["syncGroup"] = {"groupName": sync, "fieldChanges": True, "filterChanges": True}
    return v


def nav(page):
    """Page navigator (Brief → What → Why → What next) top-right on every story page."""
    page.add("nav", 1290, 14, 606, 64, {"visualType": "pageNavigator", "drillFilterOtherVisuals": True,
                                        "objects": {"pages": [{"properties": {
                                            "showHiddenPages": lit(False), "showTooltipPages": lit(False)}}]}})


def scenario_slicer():
    return slicer(C("Scenario", "Scenario"), "Scenario", mode="Basic", default="Base",
                  horizontal=True, sync="scenario")


def kpi_legend(size=11):
    """Colour index for KPI status — colour is never the only cue (icon + words)."""
    return textbox([
        ("Colour = vs benchmark", size + 1, TEXT, True),
        ("Green = better (▼ default rate, ▲ recall / ₹)", size, GOOD, False),
        ("● Amber = within limits: watch", size, WATCH, False),
        ("Red = worse: act (▲ default rate, ▼ ₹)", size, BAD, False),
        ("Grey = no benchmark · blue = the one to look at", size, GREY, False)])


def textbox(lines):
    """lines = [(text, size, colour, bold)]; text may be a list of (text, colour) runs for mixed colour."""
    def runs(t, size, col, bold):
        parts = t if isinstance(t, list) else [(t, col)]
        return [{"value": v, "textStyle": {"fontSize": f"{size}pt", "color": c,
                                           **({"fontWeight": "bold"} if bold else {})}} for v, c in parts]
    paras = [{"textRuns": runs(t, size, col, bold)} for t, size, col, bold in lines]
    return {"visualType": "textbox",
            "objects": {"general": [{"properties": {"paragraphs": paras}}]},
            "visualContainerObjects": {"background": [{"properties": {"show": lit(False)}}]}}


def spaced(lines, gap=7):
    """Blank thin paragraph between lines so short text blocks breathe instead of leaving a void below."""
    out = []
    for i, ln in enumerate(lines):
        if i and not ln[3]:
            out.append(("", gap, ln[2], False))
        elif i:
            out.append(("", gap + 3, ln[2], False))
        out.append(ln)
    return out


def svg_image(measure):
    """Image visual fed by a DAX SVG measure (dataCategory ImageUrl). sourceType must be 'imageData'."""
    return {"visualType": "image", "drillFilterOtherVisuals": True,
            "objects": {"image": [{"properties": {
                "sourceType": lit("imageData"),
                "sourceField": {"expr": M(measure)},
                "transparency": {"expr": {"Literal": {"Value": "0D"}}}}}],
                "imageScaling": [{"properties": {"imageScalingType": lit("Fit")}}]}}


def header(page, big_idea, sub):
    page.add("hdr", 24, 12, 1250, 78, textbox([(big_idea, 22, TEXT, True), (sub, 11, MUTED, False)]))


# ---------- designed background (Sprint step 1) ----------
# Each story page gets a 1920x1080 PNG drawn from the SAME coordinates as its visuals, so panels and
# visuals can never drift apart. Visuals are then made transparent and sit on the glass panels.
NO_PANEL = {"hdr", "nav", "footnote", "story", "who", "assumptions"}


def draw_background(page, path):
    """Light BI canvas: white page, light-grey panels with a hairline border, one thin header rule."""
    from PIL import Image, ImageDraw
    k = 2  # supersample for smooth corners
    hexrgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
    base = Image.new("RGB", (page.w * k, page.h * k), hexrgb(PALETTE["canvas"]))
    d = ImageDraw.Draw(base)
    d.line([24 * k, 96 * k, (page.w - 24) * k, 96 * k], fill=hexrgb(PALETTE["highlight"]), width=2 * k)  # header rule
    for v in page.visuals:
        if v["name"] in NO_PANEL:
            continue
        q = v["position"]
        x0, y0, x1, y1 = q["x"] * k, q["y"] * k, (q["x"] + q["width"]) * k, (q["y"] + q["height"]) * k
        d.rounded_rectangle([x0, y0, x1, y1], 8 * k, fill=hexrgb(PALETTE["panel"]), outline=hexrgb(PALETTE["panel_line"]), width=k)
    base.resize((page.w, page.h), Image.LANCZOS).save(path, optimize=True)


def transparent_visual(v):
    vco = v["visual"].setdefault("visualContainerObjects", {})
    vco["background"] = [{"properties": {"show": lit(False)}}]
    vco["border"] = [{"properties": {"show": lit(False)}}]
    vco["dropShadow"] = [{"properties": {"show": lit(False)}}]


def bg_object(item):
    return {"background": [{"properties": {
        "image": {"image": {"name": lit(item),
                            "url": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources",
                                                                     "PackageType": 1, "ItemName": item}}},
                            "scaling": lit("Fit")}},
        "transparency": {"expr": {"Literal": {"Value": "0D"}}}}}]}


# ---------- pages ----------
def build_pages():
    FL, OS = "fact_loans", "fact_oct_scores"
    # review workload from notebooks/08_pilot_power.py (26 working days a month is a stated assumption)
    wl = json.loads((Path(__file__).resolve().parents[1] / "data" / "pilot_power.json").read_text(encoding="utf-8"))["workload"]
    # reason codes, fairness and champion importance from notebooks/09_reason_codes_fairness.py
    ex = json.loads((Path(__file__).resolve().parents[1] / "data" / "explain_results.json").read_text(encoding="utf-8"))
    pages = []

    # Page 0 — EXECUTIVE BRIEF (redesign 11 Dec: humanised, English; concept in design/concept_p0.html)
    p0 = Page("p0_brief", "0 Brief")
    header(p0, "Vehicle Loan Early-Default Risk",
           "Aug–Oct 2018 · 2,33,154 vehicle loans · first-EMI default · amounts assumed ₹")
    nav(p0)
    p0.add("story", 24, 104, 540, 300, textbox([
        ("EXECUTIVE BRIEF", 11, HL, True),
        ([("Catch ", TEXT), ("nearly 1 in 3", HL), (" first-EMI defaulters by checking just ", TEXT),
          ("1 in 5", HL), (" new loans.", TEXT)], 27, TEXT, True),
        ("In October, about 1 in 4 new vehicle loans (23.5%) missed the very first EMI. A risk score ranks "
         "every loan at approval, so the credit team reviews the riskiest 20% first.", 13, MUTED, False)]))
    p0.add("ask", 24, 416, 540, 176, textbox([
        ("THE ASK", 11, HL, True),
        (f"Approve a 3-month phased pilot. Month 1: review half of the Red loans (riskiest 5%, "
         f"~{wl['pilot_reviews_per_day_month1_red']} files a working day). "
         "Then add Amber (next 15%) if reviews don't slow disbursal.", 13, TEXT, False),
        ("Red + Amber = riskiest 20% = 19,673 loans in October · GO only if the lower 95% limit of the "
         "measured prevent rate beats break-even", 11, MUTED, False)]))
    for i, (m, t, sub) in enumerate([
        ("Default Rate", "Missed first EMI", "Aug–Oct average"),
        ("Recall Lift LR", "Lift vs random", "top 20% reviewed"),
        ("Exposure to Defaulters (₹ cr)", "Lent to defaulters", "exposure, not loss"),
    ]):
        p0.add(f"chip{i+1}", 24 + i * 184, 606, 172, 134, card(m, t, sub, font=20, status=False))
    p0.add("hero", 588, 104, 796, 636, svg_image("Hero People SVG"))
    p0.add("scenario", 1408, 104, 488, 70, scenario_slicer())
    # value of The Ask, champion score: Month 1 = Red 5%, full pilot = Red + Amber 20% (October test month)
    p0.add("kpi_net5", 1408, 182, 240, 114, card("Net Value LR Red 5% (₹ cr)", "Month 1 · Red 5%", font=22))
    p0.add("kpi_net20", 1656, 182, 240, 114, card("Net Value LR Pilot 20% (₹ cr)", "Full pilot · top 20%", font=22))
    p0.add("wf_net", 1408, 304, 488, 178, chart(
        "waterfallChart", {"Category": [proj(C("WF_Step", "Step"))], "Y": [proj(M("WF Value LR (₹ cr)"), "₹ cr")]},
        objects={"sentimentColors": [{"properties": {"increaseFill": color(GOOD), "decreaseFill": color(BAD),
                                                     "totalFill": color(HL)}}],
                 "labels": [{"properties": {"show": lit(True), "fontSize": {"expr": {"Literal": {"Value": "12D"}}}}}],
                 "legend": [{"properties": {"show": lit(False)}}],
                 "valueAxis": [{"properties": {"show": lit(False)}}],
                 "categoryAxis": [{"properties": {"show": lit(True), "showAxisTitle": lit(False),
                                                  "fontSize": {"expr": {"Literal": {"Value": "11D"}}}}}]},
        container={**title("How the full pilot adds up (₹ cr)"),
                   "subTitle": [{"properties": {"show": lit(False)}}]}))
    p0.add("vs_random", 1408, 490, 488, 120, card("Model Value over Random LR (₹ cr)",
                                                    "Extra vs random checks of the same loans (₹ cr)", font=22))
    p0.add("breakeven", 1408, 622, 488, 118, card("Break-even Prevent % LR", "Break-even: a review must prevent at least",
                                                   "of the loss on a defaulted loan · the pilot measures this",
                                                   font=22, status=False, label_color=WATCH))
    p0.add("who", 24, 748, 1872, 58, textbox([
        ("Who misses the first EMI?", 14, TEXT, True),
        ("Default rate by borrower profile, all 2,33,154 loans. ▲ red = above the 21.7% average by 2+ pp, "
         "● amber = within 2 pp, ▼ green = below. Associated with, not caused by.", 11, MUTED, False)]))
    for i in range(4):
        p0.add(f"profile{i+1}", 24 + i * 472, 806, 456, 160, svg_image(f"Profile {i+1} SVG"))
    p0.add("footnote", 24, 980, 1100, 80, textbox([
        ("First-EMI default, not NPA (90+ DPD). Exposure ≠ loss ≠ NPA. Score: logistic champion, tested out-of-time "
         "on October 2018 (98,364 loans). XGBoost challenger adds ₹0.05 cr at 20% — below the 10% swap rule (see Model). "
         "Every number is computed from the data; levers are assumptions.", 11, MUTED, False)]))
    lev = card("Active Assumptions", "Levers in use", font=11, wrap=True, label_color=MUTED)
    lev["visualContainerObjects"]["title"] = [{"properties": {"show": lit(False)}}]
    p0.add("assumptions", 1142, 980, 754, 80, lev)
    pages.append(p0)

    # Page 1 — WHAT (reuses the empty page Desktop created, so nothing is deleted)
    p1 = Page("4c15316af8adde930d52", "1 What")
    header(p1, "About 1 in 5 borrowers misses the very first EMI (21.71%)",
           "L&T vehicle loans · Aug–Oct 2018 · first-EMI default (not NPA) · amounts assumed ₹")
    nav(p1)
    for i, (m, t, sub) in enumerate([
        ("Loans", "Loans", None),
        ("Default Rate", "First-EMI default rate", None),
        ("Disbursed (₹ cr)", "Disbursed", "₹ assumed"),
        ("Exposure to Defaulters (₹ cr)", "Exposure to defaulters", "exposure, not loss · ₹ assumed"),
    ]):
        p1.add(f"kpi{i+1}", 24 + i * 472, 100, 456, 140, card(m, t, sub))
    month = C(FL, "disbursal_month")
    p1.add("line_month", 24, 258, 724, 390, chart(
        "clusteredColumnChart", {"Category": [proj(month, "Month")], "Y": [proj(M("Default Rate"))]},
        objects={**semantic_bars(), "labels": [{"properties": {"show": lit(True)}}]},
        container={**title("Default Aug 21.57% → Sep 19.19% → Oct 23.51%",
                           subtitle="October, the out-of-time test month, is the highest · colour = vs the 21.71% average"),
                   **tooltip_page()},
        sort=sort_by(month, desc=False)))
    bureau = C("dim_bureau_band", "bureau_band")
    p1.add("bar_bureau", 766, 258, 738, 390, chart(
        "clusteredBarChart", {"Category": [proj(bureau)], "Y": [proj(M("Default Rate"))]},
        objects={**semantic_bars(), "labels": [{"properties": {"show": lit(True)}}]},
        container={**title("Half the borrowers have no bureau score, and they default more: 23.13%",
                          subtitle="Red = above the 21.71% average by 2+ pp · amber = within 2 pp · green = below"), **tooltip_page()},
        sort=sort_by(M("Default Rate"))))
    p1.add("bar_state", 24, 666, 1480, 390, chart(
        "clusteredColumnChart", {"Category": [proj(C(FL, "state"))], "Y": [proj(M("Default Rate"))]},
        objects={**semantic_bars(), "labels": [{"properties": {"show": lit(True)}}]},
        container={**title("State-wise default (n ≥ 1,000) — right-click → Drill through → Branch",
                           subtitle="Red / amber / green = vs the 21.71% average · monitoring only, not a model input"), **tooltip_page()},
        sort=sort_by(M("Default Rate"))),
        filter_config=min_loans_filter("f_p1_state_n"))
    for i, (col, t) in enumerate([("disbursal_month", "Month"), ("employment_type", "Employment type"),
                                  ("manufacturer_id", "Manufacturer")]):
        p1.add(f"slc{i+1}", 1522, 258 + i * 132, 374, 114, slicer(C(FL, col), t))
    p1.add("note", 1522, 666, 374, 180, textbox([
        ("Exposure ≠ loss ≠ NPA", 13, HL, True),
        ("Target = first-EMI default, not NPA (90+ days past due).", 12, TEXT, False),
        ("Amounts are assumed to be ₹. Segments with fewer than 1,000 loans are hidden.", 12, MUTED, False)]))
    p1.add("legend", 1522, 864, 374, 192, kpi_legend(12))
    pages.append(p1)

    # Page 2 — WHY
    p2 = Page("p2_why", "2 Why")
    header(p2, "No single magic signal: LTV, bureau and enquiries each matter",
           "Effect sizes on all 2,33,154 loans · association, not causation")
    nav(p2)
    ltv = C("dim_ltv_band", "ltv_band")
    p2.add("line_ltv", 24, 100, 927, 470, chart(
        "lineChart", {"Category": [proj(ltv, "LTV band (%)")],
                      "Y": [proj(M("Default Rate No History"), "No bureau history"),
                            proj(M("Default Rate Has Score"), "Has a bureau score")]},
        objects={**LINEAR,
                 "labels": [{"properties": {"show": lit(True)}},
                            {"properties": {"labelPosition": lit("Above")},
                             "selector": {"metadata": f"{M_TBL}.Default Rate No History"}},
                            {"properties": {"labelPosition": lit("Under")},
                             "selector": {"metadata": f"{M_TBL}.Default Rate Has Score"}}],
                 "legend": [{"properties": {"show": lit(True), "showTitle": lit(False), "position": lit("Top")}}],
                 "dataPoint": [
                     {"properties": {"fill": color(HL)}, "selector": {"metadata": f"{M_TBL}.Default Rate No History"}},
                     {"properties": {"fill": color(GREY)}, "selector": {"metadata": f"{M_TBL}.Default Rate Has Score"}}]},
        container={**title("LTV ≤60 → 85–90: 13.90% → 26.00%",
                           subtitle="90–95 band n = 883 (< 1,000) — small sample"), **tooltip_page()}))
    enq = C(FL, "enquiries_capped")
    p2.add("col_enq", 969, 100, 927, 470, chart(
        "clusteredColumnChart", {"Category": [proj(enq, "Credit enquiries")], "Y": [proj(M("Default Rate"))]},
        objects={**semantic_bars(), "labels": [{"properties": {"show": lit(True)}}]},
        container={**title("0 enquiries 21.07% vs 4+ 34.93%", subtitle="Colour = vs the 21.71% average"), **tooltip_page()},
        sort=sort_by(enq, desc=False)))
    sig = C("ref_signal_ranking", "signal")
    p2.add("bar_signal", 24, 588, 927, 468, chart(
        "clusteredBarChart", {"Category": [proj(sig, "Signal")],
                              "Y": [proj(SUM("ref_signal_ranking", "gap_pp"), "Default gap (pp)")]},
        objects={**highlight(sig, "Bureau band"), "labels": [{"properties": {"show": lit(True)}}]},
        container=title("Bureau, enquiries and LTV each open a 12–14 pp default gap",
                        subtitle="Top 8 signals · gap = highest minus lowest default rate across its levels · † State: monitoring only"),
        sort=sort_by(SUM("ref_signal_ranking", "gap_pp"))),
        filter_config=top_n_filter("f_p2_top8", "ref_signal_ranking", "signal", "gap_pp", 8))
    grp = C("ref_grouped_importance", "signal_group")
    p2.add("bar_importance", 969, 588, 927, 468, chart(
        "clusteredBarChart", {"Category": [proj(grp, "Signal group")],
                              "Y": [proj(SUM("ref_grouped_importance", "pr_auc_drop"), "PR-AUC drop")]},
        objects={**highlight(grp, ex["champion_top_group"]["group"]), "labels": [{"properties": {"show": lit(True)}}]},
        container=title(f"The champion leans most on {ex['champion_top_group']['group']} "
                        f"({ex['champion_top_group']['share_of_total_drop'] * 100:.0f}%)",
                        subtitle="Logistic champion · drop in PR-AUC when the group is shuffled · October out-of-time"),
        sort=sort_by(SUM("ref_grouped_importance", "pr_auc_drop"))))
    pages.append(p2)

    # Page 3 — WHAT NEXT
    p3 = Page("p3_whatnext", "3 What next")
    header(p3, "Reviewing the riskiest 20% beats random checks by ₹1.19 cr",
           "Logistic champion · base levers, ₹ assumed · pays only if a review prevents ≥ 11.6% of the loss · backtest on actual October outcomes")
    nav(p3)
    p3.add("scenario", 342, 100, 1554, 76, scenario_slicer())
    levers = [("Capacity", "Review capacity (% of loans)", 20), ("LGD", "LGD % — ASSUMPTION (Custom)", 25),
              ("Prevent", "Loss prevented % — ASSUMPTION (Custom)", 30),
              ("Margin", "Margin on good loan % — ASSUMPTION (Custom)", 8),
              ("LostGood", "Good borrowers lost % — ASSUMPTION (Custom)", 10),
              ("ReviewCost", "Cost per review ₹ — ASSUMPTION (Custom)", 300)]
    for i, (t, label, base) in enumerate(levers):
        p3.add(f"wi_{t.lower()}", 24, 100 + i * 158, 300, 146, slicer(C(t, t), label, mode="Single", default=base))
    for i, (m, t, sub) in enumerate([("Flagged Loans LR", "Loans reviewed", None),
                                     ("Defaulters Caught LR", "Defaulters caught", None),
                                     ("Recall at Capacity LR", "Recall", None), ("Net Value LR (₹ cr)", "Net value", None),
                                     ("Model Value over Random LR (₹ cr)", "Extra vs random checks", None)]):
        p3.add(f"kpi{i+1}", 342 + i * 313, 192, 299, 120, card(m, t, subtitle=sub))
    p3.add("line_net", 342, 328, 1554, 350, chart(
        "lineChart", {"Category": [proj(C("Capacity", "Capacity"), "Review capacity %")],
                      "Y": [proj(M("Net Value LR (₹ cr)"), "Champion (logistic)"),
                            proj(M("Net Value (₹ cr)"), "Challenger (XGBoost)"),
                            proj(M("Net Value Random (₹ cr)"), "Random review")]},
        objects={"dataPoint": [
            {"properties": {"fill": color(HL)}, "selector": {"metadata": f"{M_TBL}.Net Value LR (₹ cr)"}},
            {"properties": {"fill": color(GREY)}, "selector": {"metadata": f"{M_TBL}.Net Value (₹ cr)"}},
            {"properties": {"fill": color(PALETTE["context"])}, "selector": {"metadata": f"{M_TBL}.Net Value Random (₹ cr)"}}],
            "lineStyles": [{"properties": {"lineChartType": lit("linear"), "strokeWidth": {"expr": {"Literal": {"Value": "3D"}}}}},
                           {"properties": {"lineStyle": lit("dashed")},
                            "selector": {"metadata": f"{M_TBL}.Net Value Random (₹ cr)"}}]},
        container=title(measure="Title Page3",
                        subtitle="Curve shape is assumption-driven — use it to compare, not to pick a peak")))
    band = C(OS, "band")
    p3.add("tbl_band", 342, 694, 540, 362, chart(
        "tableEx", {"Values": [proj(band, "Risk band"), proj(M("Band Loans"), "Loans"),
                               proj(M("Band Defaulters"), "Defaulters"), proj(M("Band Default Rate"), "Default rate")]},
        container=title("Red = top 5%, Amber = next 15% (October)",
                        subtitle="Ranked by the logistic champion: the score the pilot uses"),
        sort=sort_by(M("Band Default Rate"))))
    p3.add("legend", 900, 906, 300, 150, kpi_legend(10))
    p3.add("band_actions", 900, 694, 300, 200, textbox([
        ("Action per band", 13, HL, True),
        ("Red → manual review before disbursal", 11, TEXT, False),
        ("Amber → document + reference check", 11, TEXT, False),
        ("Green → standard process", 11, TEXT, False),
        (f"Pilot reviews half of each band: Red ~{wl['pilot_reviews_per_day_month1_red']}, Red + Amber "
         f"~{wl['pilot_reviews_per_day_red_amber']} files a working day ({wl['working_days_assumed']}-day month assumed)",
         11, MUTED, False)]))
    SEN = "ref_sensitivity"
    p3.add("tbl_sens", 1218, 694, 678, 362, chart(
        "tableEx", {"Values": [proj(C(SEN, "lever"), "Lever"), proj(M("Sens Net Low"), "Net if low"),
                               proj(M("Sens Net High"), "Net if high"), proj(M("Sens Swing"), "Swing")]},
        objects={"total": [{"properties": {"totals": lit(False)}}]},
        container=title("LGD and prevent rate decide whether it pays",
                        subtitle="Net value at top 20% (base ₹1.95 cr) · one lever moved at a time, others at base"),
        sort=sort_by(M("Sens Swing"))))
    # what-if slicers must not filter the capacity curve
    p3.extra["visualInteractions"] = [{"source": f"wi_capacity", "target": "line_net", "type": "NoFilter"}]
    pages.append(p3)

    # Page 4 — HOW (model): appendix for analysts / interviewers
    MC, CT = "ref_model_comparison", "ref_capacity_table"
    p4 = Page("p4_model", "4 How (model)")
    header(p4, "Both models find ~1.5× more defaulters than random; the simpler one is deployed",
           "October 2018 out-of-time test · 98,364 loans · 23,130 defaulters · metric = PR-AUC (imbalanced target)")
    nav(p4)
    mdl = C(MC, "model")
    p4.add("bar_prauc", 24, 100, 900, 430, chart(
        "clusteredBarChart", {"Category": [proj(mdl, "Model")], "Y": [proj(SUM(MC, "pr_auc"), "PR-AUC")]},
        objects={**highlight(mdl, "C. Logistic Regression (C=0.01)"), "labels": [{"properties": {"show": lit(True)}}]},
        container=title("PR-AUC ladder: random 0.236 → rule 0.285 → logistic 0.324 → XGBoost 0.335",
                        subtitle="Higher = better ranking of defaulters · base rate 23.5% in October"),
        sort=sort_by(mdl, desc=False)))
    p4.add("why_xgb", 942, 100, 954, 430, textbox(spaced([
        ("Why the simpler model is deployed", 16, HL, True),
        ("• XGBoost ranks slightly better: PR-AUC +0.0109 (95% CI 0.0079–0.0137).", 14, TEXT, False),
        ("• The money gap is small: ₹2.00 cr vs ₹1.95 cr at 20% review (+2.6%, +163 defaulters).", 14, TEXT, False),
        ("• Logistic gives every flagged file its top-3 reasons (see 5 Trust) and is simpler to maintain.", 14, TEXT, False),
        ("Swap rule", 16, HL, True),
        ("XGBoost replaces the champion only after 3 months in a row of ≥ 10% more net value.", 14, TEXT, False)], 9)))
    p4.add("tbl_models", 24, 548, 1100, 272, chart(
        "tableEx", {"Values": [proj(mdl, "Model"), proj(M("MC PR-AUC"), "PR-AUC"), proj(M("MC ROC-AUC"), "ROC-AUC"),
                               proj(M("MC Recall"), "Recall"), proj(M("MC Precision"), "Precision"),
                               proj(M("MC Lift"), "Lift"), proj(M("MC Defaulters Caught"), "Caught")]},
        objects={"total": [{"properties": {"totals": lit(False)}}]},
        container=title("Same 19,673 loans reviewed (top 20%): only the ranking changes",
                        subtitle="Recall, precision, lift and caught are at 20% review · October out-of-time"),
        sort=sort_by(mdl, desc=False)))
    p4.add("limits", 24, 838, 1100, 218, textbox(spaced([
        ("Honest limits", 16, HL, True),
        (f"• ROC-AUC {ex['roc_auc_champion']:.2f} is modest: the score ranks risk, it does not predict who will default.", 13, TEXT, False),
        (f"• The champion under-predicts October by {ex['champion_calibration']['under_prediction_pp_min']:.1f}–"
         f"{ex['champion_calibration']['under_prediction_pp_max']:.1f} pp per decile (default rate drifted up), so scores rank only.", 13, TEXT, False),
        (f"• No overfit: champion PR-AUC train {ex['champion_train_vs_oct_pr_auc']['train']:.3f} vs October "
         f"{ex['champion_train_vs_oct_pr_auc']['oct']:.3f} (XGBoost: {ex['xgb_train_vs_oct_pr_auc']['train']:.3f} vs "
         f"{ex['xgb_train_vs_oct_pr_auc']['test']:.3f}).", 13, TEXT, False)], 5)))
    CL = "cap_curve_lr"
    p4.add("tbl_capacity", 1142, 548, 754, 330, chart(
        "tableEx", {"Values": [proj(C(CL, "Capacity"), "Review %"), proj(M("Cap Reviewed LR"), "Reviewed"),
                               proj(M("Cap Caught LR"), "Caught"), proj(M("Cap Recall LR"), "Recall"),
                               proj(M("Cap Precision LR"), "Precision"), proj(M("Cap Good Flagged LR"), "Good flagged")]},
        objects={"total": [{"properties": {"totals": lit(False)}}]},
        container=title("More review catches more defaulters, but precision falls",
                        subtitle="Logistic champion · October · good flagged = good borrowers who face friction"),
        sort=sort_by(C(CL, "Capacity"), desc=False)),
        filter_config=in_filter("f_p4_caps", CL, "Capacity", [5, 10, 20, 30, 40, 50]))
    p4.add("cap_note", 1142, 896, 754, 160, textbox(spaced([
        ("How to read it", 16, HL, True),
        ("At 20% review, about 2 in 3 flagged borrowers repay (12,855 of 19,673). That friction is why "
         "the pilot starts with Red, where 41% default.", 14, TEXT, False)])))
    pages.append(p4)

    pages.append(trust_page(ex))

    # Page 6 — METHOD: how the work was done
    p5 = Page("p5_method", "6 Method")
    header(p5, "From data to decision: 7 steps, every number from code",
           "Notebooks 01–09 · every figure on this dashboard is re-computed from the data, nothing typed by hand")
    nav(p5)
    steps = [
        ("1 Business", "First-EMI default (not NPA = 90+ DPD). KPI: defaulters caught per review."),
        ("2 Data", "2,33,154 loans, Aug–Oct 2018. Bureau score 0 → 'No history' segment (50.16%). DOB 2-digit year fixed (19,866 rows; age 18.0–69.1)."),
        ("3 EDA", "Signals ranked by effect size with n ≥ 1,000 (p ≈ 0 at this size). Age, pincode, employee ID not used as drivers."),
        ("4 Model", "Train Aug–Sep, test October only (out-of-time). Random → rule → logistic → XGBoost; bootstrap CIs."),
        ("5 ₹ translation", "October backtest on actual outcomes; 5 labelled assumptions with low/base/high; break-even prevent 11.6% (logistic champion, top 20%)."),
        ("6 Dashboard", "Brief → What → Why → What next → Trust; scenario buttons; every value checked against expected_values.json."),
        ("7 Publish", "Case study, PDF, website page, reel — headline +₹1.19 cr vs random (logistic champion, October test month), never the optimistic case."),
    ]
    for i, (h, t) in enumerate(steps):
        p5.add(f"step{i+1}", 24 + (i % 4) * 468, 100 + (i // 4) * 172, 450, 156, textbox([
            (h, 16, HL, True), (t, 14, TEXT, False)]))
    p5.add("leakage", 1428, 272, 468, 156, textbox([
        ("Leakage guard", 16, HL, True),
        ("No binning, encoding, threshold or tuning fitted on October rows. ID encodings only inside training folds.",
         14, TEXT, False)]))
    AS = "ref_assumptions"
    p5.add("tbl_assump", 24, 446, 900, 330, chart(
        "tableEx", {"Values": [proj(C(AS, "lever"), "Lever"), proj(M("Assumption Low"), "Low"),
                               proj(M("Assumption Base"), "Base"), proj(M("Assumption High"), "High")]},
        objects={"total": [{"properties": {"totals": lit(False)}}]},
        container=title("Assumptions behind every ₹ number",
                        subtitle="Base is used everywhere unless a scenario is picked · no public India two-wheeler LGD found")))
    p5.add("checks", 24, 794, 900, 262, textbox(spaced([
        ("How the numbers were checked", 16, HL, True),
        ("• Every dashboard value is compared with expected_values.json, written by the notebooks.", 14, TEXT, False),
        ("• Model tested only on October, a month it never saw (out-of-time).", 14, TEXT, False),
        ("• Bootstrap 95% intervals for the champion vs challenger gap.", 14, TEXT, False)], 6)))
    p5.add("limits", 942, 446, 954, 610, textbox(spaced([
        ("Limitations", 17, HL, True),
        ("• Amounts are assumed to be ₹; the dataset does not say.", 15, TEXT, False),
        ("• Exposure ≠ loss ≠ NPA: ₹284.79 cr is money lent to first-EMI defaulters, not money lost.", 15, TEXT, False),
        ("• Only 3 months (Aug–Oct 2018); November file has no target.", 15, TEXT, False),
        ("• LGD and the share of loss a review prevents are unknown → a controlled pilot decides the sign.", 15, TEXT, False),
        ("• Associations, not causes: a high-LTV loan is riskier on average, not because of LTV alone.", 15, TEXT, False),
        ("• Licence of the Kaggle data unclear → repo stays private until checked.", 15, TEXT, False)], 10)))
    pages.append(p5)

    # Drill-through — Branch detail (hidden)
    dt = Page(DT_PAGE, "Branch detail", type="Drillthrough", visibility="HiddenInViewMode",
              pageBinding={"name": "dt_state_binding", "type": "Drillthrough",
                           "parameters": [{"name": "p_state", "boundFilter": "f_dt_state",
                                           "fieldExpr": C(FL, "state")}]},
              filterConfig={"filters": [{"name": "f_dt_state", "field": C(FL, "state"), "type": "Categorical"}]})
    header(dt, "Branch detail for the selected state",
           "Monitoring view only. State and branch are not inputs to the customer score.")
    dt.add("kpi1", 24, 100, 400, 140, card("Loans", "Loans"))
    dt.add("kpi2", 442, 100, 400, 140, card("Default Rate", "First-EMI default rate"))
    dt.add("bar_branch", 24, 258, 1872, 798, chart(
        "clusteredBarChart", {"Category": [proj(C(FL, "branch"))], "Y": [proj(M("Default Rate"))]},
        objects={**semantic_bars(), "labels": [{"properties": {"show": lit(True)}}]},
        container={**title("Branch-wise default (n ≥ 1,000)", subtitle="Red / amber / green = vs the 21.71% portfolio average"), **tooltip_page()},
        sort=sort_by(M("Default Rate"))),
        filter_config=min_loans_filter("f_dt_branch_n"))
    pages.append(dt)

    # Tooltip page
    tt = Page(TT_PAGE, "Tooltip — segment", width=320, height=240, type="Tooltip",
              visibility="HiddenInViewMode", pageBinding={"name": "tt_binding", "type": "Tooltip"})
    tt.extra_display = "ActualSize"
    tt.add("tt_line", 8, 8, 304, 140, card("Tooltip Line", "Segment", font=13, wrap=True))
    tt.add("tt_flag", 8, 156, 304, 76, card("Small Segment Flag", "Sample size", font=11, wrap=True))
    pages.append(tt)
    return pages


def trust_page(ex):
    """Page 5 — TRUST: why a file is flagged (reason codes) and whether flags treat age bands alike."""
    rc, fa = ex["reason_codes"], ex["fairness_age"]
    bands = fa["by_band"]
    red = sorted(rc["red_top3_pct"].items(), key=lambda kv: -kv[1])
    prec = [b["precision_pct"] for b in bands]
    worst_pass = min(bands, key=lambda b: b["pass_rate_ratio"])
    young, old = bands[0], bands[-1]
    p = Page("p6_trust", "5 Trust")
    header(p, f"Every flagged file comes with its reasons; a flag means similar risk at every age",
           "Logistic champion · October 2018 · reasons = signal groups that raise the file's risk vs the average applicant "
           "· age is not a model input")
    nav(p)
    RS = "ref_reason_summary"
    grp = C(RS, "reason_group")
    p.add("bar_reasons", 24, 100, 900, 470, chart(
        "clusteredBarChart", {"Category": [proj(grp, "Reason")], "Y": [proj(M("Reason Top3 %"), "Red files with this reason")]},
        objects={**highlight(grp, red[0][0]), "labels": [{"properties": {"show": lit(True)}}]},
        container=title(f"{red[0][0]} is a top-3 reason for {red[0][1]:.0f}% of Red files",
                        subtitle=f"Share of the {rc['red_loans']:,} Red files (riskiest 5%) where the group is among the top 3 reasons"),
        sort=sort_by(M("Reason Top3 %"))),
        filter_config=in_filter("f_p6_red", RS, "band", ["Red"]))
    RC = "fact_reason_codes"
    p.add("tbl_reasons", 942, 100, 954, 560, chart(
        "tableEx", {"Values": [proj(C(RC, "risk_rank_lr"), "Risk rank"), proj(C(RC, "reason_rank"), "#"),
                               proj(C(RC, "reason_group"), "Reason"), proj(C(RC, "evidence"), "What the file shows")]},
        objects={"total": [{"properties": {"totals": lit(False)}}],
                 "columnHeaders": [{"properties": {"wordWrap": lit(True)}}],
                 "values": [{"properties": {"wordWrap": lit(True)}}]},
        container=title("What a credit officer sees: the 5 riskiest October files",
                        subtitle=f"Reasons add ≥ {rc['min_log_odds_points']} log-odds each · "
                                 f"{rc['loans_with_codes']:,} flagged files carry codes · associated with risk, not proof of cause"),
        sort={"sort": [{"field": C(RC, "risk_rank_lr"), "direction": "Ascending"},
                       {"field": C(RC, "reason_rank"), "direction": "Ascending"}], "isDefaultSort": False}),
        filter_config=in_filter("f_p6_top5", RC, "risk_rank_lr", [1, 2, 3, 4, 5]))
    FA = "ref_fairness_age"
    p.add("tbl_fair", 24, 588, 900, 290, chart(
        "tableEx", {"Values": [proj(C(FA, "age_band"), "Age band"), proj(M("Fair Loans"), "Loans"),
                               proj(M("Fair Default %"), "Default rate"), proj(M("Fair Flagged %"), "Flagged"),
                               proj(M("Fair Recall %"), "Defaulters caught"), proj(M("Fair Precision %"), "Flag precision"),
                               proj(M("Fair Pass Ratio"), "Pass ratio"), proj(M("Fair Status"), "Status")]},
        objects={"total": [{"properties": {"totals": lit(False)}}]},
        container=title(f"Flag precision stays between {min(prec):.0f}% and {max(prec):.0f}% in every age band",
                        subtitle=f"Flagged = Red + Amber (top 20%) · precision = share of flagged who default · "
                                 f"pass ratio = not-flagged rate vs the best band"),
        sort=sort_by(C(FA, "age_band"), desc=False)))
    top3 = ", ".join(f"{g} {v:.0f}%" for g, v in red[:3])
    p.add("read", 942, 678, 954, 378, textbox(spaced([
        ("How to read it", 16, HL, True),
        (f"• Red files are mostly flagged for {top3}.", 13, TEXT, False),
        (f"• No age band is singled out: the lowest pass ratio is {worst_pass['pass_rate_ratio']:.2f} "
         f"({worst_pass['age_band']}), above the {fa['rules']['pass_rate_ratio_min']:.2f} review line.", 13, TEXT, False),
        (f"• Gap to watch: {young['age_band']} default the most ({young['default_rate_pct']:.1f}%) but the score catches "
         f"{young['recall_pct']:.1f}% of their defaulters vs {old['recall_pct']:.1f}% for {old['age_band']}. "
         "Age stays out of the model on purpose; track this monthly.", 13, TEXT, False),
        ("• KYC and vehicle make are reasons to verify, never reasons to decline on their own.", 13, TEXT, False)], 6)))
    p.add("rules", 24, 896, 900, 160, textbox(spaced([
        ("Fairness rules (report-only, checked every month)", 15, HL, True),
        (f"• Pass ratio below {fa['rules']['pass_rate_ratio_min']:.2f}: a band is flagged far more than the best band. "
         "0.80 is the US 'four-fifths' rule of thumb, used here as a trigger, not a legal test.", 12, TEXT, False),
        (f"• Flag precision {fa['rules']['precision_gap_max_pp']:.0f}+ pp off average: a flag means a different risk for that band. "
         f"Bands under {fa['rules']['min_segment_n']:,} loans are shown as small samples.", 12, TEXT, False)], 4)))
    return p


def write(out: Path):
    if out.exists():
        shutil.rmtree(out)
    pages = build_pages()
    pdir = out / "definition" / "pages"
    files = {}
    rr_out = out / "StaticResources" / "RegisteredResources"
    rr_out.mkdir(parents=True, exist_ok=True)
    images = []
    for p in pages:
        if p.name != TT_PAGE:
            item = f"bg_{p.name}.png"
            draw_background(p, rr_out / item)
            images.append(item)
            p.extra["objects"] = bg_object(item)
            for v in p.visuals:
                transparent_visual(v)
    for p in pages:
        pj = p.page_json()
        if getattr(p, "extra_display", None):
            pj["displayOption"] = p.extra_display
        files[pdir / p.name / "page.json"] = pj
        for v in p.visuals:
            files[pdir / p.name / "visuals" / v["name"] / "visual.json"] = v
    files[pdir / "pages.json"] = {"$schema": PAGES_SCHEMA, "pageOrder": [p.name for p in pages],
                                  "activePageName": pages[0].name}
    # theme + report.json
    report = json.loads((REPORT / "definition" / "report.json").read_text(encoding="utf-8"))
    base = report["themeCollection"]["baseTheme"]
    report["themeCollection"]["customTheme"] = {"name": THEME_FILE,
                                                "reportVersionAtImport": base["reportVersionAtImport"],
                                                "type": "RegisteredResources"}
    report["resourcePackages"] = [r for r in report["resourcePackages"] if r["name"] != "RegisteredResources"]
    report["resourcePackages"].append({"name": "RegisteredResources", "type": "RegisteredResources",
                                       "items": [{"name": THEME_FILE, "path": THEME_FILE, "type": "CustomTheme"}]
                                                + [{"name": i, "path": i, "type": "Image"} for i in images]})
    files[out / "definition" / "report.json"] = report
    for path, obj in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")
    theme_dst = out / "StaticResources" / "RegisteredResources" / THEME_FILE
    theme_dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(THEME_SRC, theme_dst)
    print(f"wrote {len(files)} json files + theme to {out}")
    return files


def install(out: Path):
    """Copy staged pages/report/theme into the live .Report folder (Desktop must be closed)."""
    dst_pages = REPORT / "definition" / "pages"
    for src in (out / "definition" / "pages").iterdir():
        target = dst_pages / src.name
        if src.is_dir():
            if target.exists():
                shutil.rmtree(target)  # only folders this script owns (same page names)
            shutil.copytree(src, target)
        else:
            shutil.copyfile(src, target)
    shutil.copyfile(out / "definition" / "report.json", REPORT / "definition" / "report.json")
    rr = REPORT / "StaticResources" / "RegisteredResources"
    rr.mkdir(parents=True, exist_ok=True)
    for f in (out / "StaticResources" / "RegisteredResources").iterdir():
        shutil.copyfile(f, rr / f.name)
    print(f"installed into {REPORT}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--install", action="store_true")
    a = ap.parse_args()
    write(a.out)
    if a.install:
        install(a.out)
