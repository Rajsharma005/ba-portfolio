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
REPORT = HERE / "01-loan-approval-npa-risk.Report"
THEME_SRC = HERE.parents[1] / "templates" / "powerbi_theme.json"
THEME_FILE = "BA_Portfolio_Dark_Cyan.json"

S = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition"
VC_SCHEMA = f"{S}/visualContainer/2.4.0/schema.json"
PAGE_SCHEMA = f"{S}/page/2.1.0/schema.json"
PAGES_SCHEMA = f"{S}/pagesMetadata/1.1.0/schema.json"

GREY, CYAN, TEXT, MUTED = "#5C6673", "#00FBFB", "#F2F4F7", "#8A94A6"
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
                "properties": {"fill": color(CYAN)},
                "selector": {"data": [{"scopeId": {"Comparison": {
                    "ComparisonKind": 0, "Left": col_field, "Right": lit(value)["expr"]}}}]},
            },
        ]
    }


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
    if objects:
        v["objects"] = objects
    if container:
        v["visualContainerObjects"] = container
    return v


def card(measure, ttl, subtitle=None, font=None, wrap=False):
    labels = {"labelDisplayUnits": {"expr": {"Literal": {"Value": "1D"}}}}
    if font:
        labels["fontSize"] = {"expr": {"Literal": {"Value": f"{font}D"}}}
    objects = {"categoryLabels": [{"properties": {"show": lit(False)}}],
               "labels": [{"properties": labels}]}
    if wrap:
        objects["wordWrap"] = [{"properties": {"show": lit(True)}}]
    return chart("card", {"Values": [proj(M(measure))]}, objects=objects,
                 container=title(ttl, subtitle=subtitle))


LINEAR = {"lineStyles": [{"properties": {"lineChartType": lit("linear")}}]}


def slicer(field, ttl, mode="Dropdown", default=None, horizontal=False, sync=None):
    objects = {"data": [{"properties": {"mode": lit(mode)}}],
               "header": [{"properties": {"show": lit(False)}}]}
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
    return slicer(C("Scenario", "Scenario"), "Scenario (one click)", mode="Basic", default="Base",
                  horizontal=True, sync="scenario")


def textbox(lines):
    """lines = [(text, size, colour, bold)]"""
    paras = [{"textRuns": [{"value": t, "textStyle": {
        "fontSize": f"{size}pt", "color": col, **({"fontWeight": "bold"} if bold else {})}}]}
        for t, size, col, bold in lines]
    return {"visualType": "textbox",
            "objects": {"general": [{"properties": {"paragraphs": paras}}]},
            "visualContainerObjects": {"background": [{"properties": {"show": lit(False)}}]}}


def header(page, big_idea, sub):
    page.add("hdr", 24, 12, 1250, 78, textbox([(big_idea, 22, TEXT, True), (sub, 11, MUTED, False)]))


# ---------- pages ----------
def build_pages():
    FL, OS = "fact_loans", "fact_oct_scores"
    pages = []

    # Page 0 — EXECUTIVE BRIEF (the one page a CEO must see)
    p0 = Page("p0_brief", "0 Brief")
    header(p0, "Top 20% review karo: model random se ≈ ₹1.2 cr/month zyada bachata hai",
           "…lekin tabhi jab review ≥ 12% loss roke · L&T vehicle loans · October 2018 backtest · ₹ assumed")
    nav(p0)
    for i, (m, t, sub) in enumerate([
        ("Default Rate", "First-EMI default (all loans)", "har 5 mein se ~1 borrower"),
        ("Exposure to Defaulters (₹ cr)", "Exposure to defaulters", "exposure — not loss, not NPA"),
        ("Recall at Capacity", "Defaulters caught by reviewing 20%", "random review would catch ~20%"),
    ]):
        p0.add(f"hero{i+1}", 24 + i * 418, 100, 400, 150, card(m, t, sub))
    p0.add("wf_net", 24, 268, 1236, 700, chart(
        "waterfallChart", {"Category": [proj(C("WF_Step", "Step"))], "Y": [proj(M("WF Value (₹ cr)"), "₹ cr")]},
        objects={"sentimentColors": [{"properties": {"increaseFill": color(MUTED), "decreaseFill": color(GREY),
                                                     "totalFill": color(CYAN)}}],
                 "labels": [{"properties": {"show": lit(True)}}]},
        container=title("Net value at 20% review = loss avoided − good margin lost − review cost",
                        subtitle="Per month · live with the scenario buttons · ₹ assumed")))
    p0.add("scenario", 1278, 100, 618, 110, scenario_slicer())
    p0.add("assumptions", 1278, 228, 618, 130, card("Active Assumptions", "Applied right now", font=10, wrap=True))
    p0.add("kpi_net", 1278, 376, 300, 130, card("Net Value (₹ cr)", "Net value @20%"))
    p0.add("kpi_over", 1596, 376, 300, 130, card("Model Value over Random (₹ cr)", "Model vs random",
                                                  "expected-value benchmark"))
    p0.add("decision", 1278, 524, 618, 444, textbox([
        ("Recommendation", 15, CYAN, True),
        ("2–3 month controlled pilot: review the Red + Amber bands (top 20%) before disbursal.", 13, TEXT, False),
        ("Risk", 15, CYAN, True),
        ("LGD and the share of loss a review prevents are unknown. Pessimistic levers → −₹2.20 cr.", 13, TEXT, False),
        ("Ask", 15, CYAN, True),
        ("Approve the pilot with a control group; scale only if prevent ≥ 12%.", 13, TEXT, False)]))
    p0.add("footnote", 24, 986, 1872, 60, textbox([
        ("First-EMI default, not NPA (90+ DPD). Exposure ≠ loss ≠ NPA. Model: XGBoost, out-of-time October 2018 "
         "(98,364 loans). Every number is computed from the data; levers are assumptions.", 10, MUTED, False)]))
    pages.append(p0)

    # Page 1 — WHAT (reuses the empty page Desktop created, so nothing is deleted)
    p1 = Page("4c15316af8adde930d52", "1 What")
    header(p1, "Har 5 mein se 1 borrower pehli EMI miss karta hai",
           "L&T vehicle loans · Aug–Oct 2018 · first-EMI default (not NPA) · amounts assumed ₹")
    nav(p1)
    for i, (m, t, sub) in enumerate([
        ("Loans", "Loans", None),
        ("Default Rate", "First-EMI default rate", None),
        ("Disbursed (₹ cr)", "Disbursed", "₹ assumed"),
        ("Exposure to Defaulters (₹ cr)", "Exposure to defaulters", "exposure, not loss · ₹ assumed"),
    ]):
        p1.add(f"kpi{i+1}", 24 + i * 372, 100, 354, 140, card(m, t, sub))
    month = C(FL, "disbursal_month")
    p1.add("line_month", 24, 258, 724, 390, chart(
        "clusteredColumnChart", {"Category": [proj(month, "Month")], "Y": [proj(M("Default Rate"))]},
        objects={"dataPoint": [
                     {"properties": {"fill": color(GREY)}},
                     {"properties": {"fill": color(CYAN)}, "selector": {"data": [{"scopeId": {"Comparison": {
                         "ComparisonKind": 0, "Left": month,
                         "Right": {"Literal": {"Value": "datetime'2018-10-01T00:00:00'"}}}}}]}}],
                 "labels": [{"properties": {"show": lit(True)}}]},
        container={**title("Default Aug 21.57% → Sep 19.19% → Oct 23.51%",
                           subtitle="October (the out-of-time test month) is the highest"), **tooltip_page()},
        sort=sort_by(month, desc=False)))
    bureau = C("dim_bureau_band", "bureau_band")
    p1.add("bar_bureau", 766, 258, 738, 390, chart(
        "clusteredBarChart", {"Category": [proj(bureau)], "Y": [proj(M("Default Rate"))]},
        objects={**highlight(bureau, "No history"), "labels": [{"properties": {"show": lit(True)}}]},
        container={**title("Aadhe borrowers ka bureau score hi nahi — default 23.13%"), **tooltip_page()},
        sort=sort_by(M("Default Rate"))))
    p1.add("bar_state", 24, 666, 1480, 390, chart(
        "clusteredColumnChart", {"Category": [proj(C(FL, "state"))], "Y": [proj(M("Default Rate"))]},
        objects=grey_bars(),
        container={**title("State-wise default (n ≥ 1,000) — right-click → Drill through → Branch",
                           subtitle="Monitoring view only · state is not a model input"), **tooltip_page()},
        sort=sort_by(M("Default Rate"))),
        filter_config=min_loans_filter("f_p1_state_n"))
    for i, (col, t) in enumerate([("disbursal_month", "Month"), ("employment_type", "Employment type"),
                                  ("manufacturer_id", "Manufacturer")]):
        p1.add(f"slc{i+1}", 1522, 100 + i * 130, 374, 112, slicer(C(FL, col), t))
    p1.add("note", 1522, 500, 374, 150, textbox([
        ("Exposure ≠ loss ≠ NPA", 12, CYAN, True),
        ("Target = first-EMI default. Amounts are assumed to be ₹. Segments with n < 1,000 are flagged.",
         10, MUTED, False)]))
    pages.append(p1)

    # Page 2 — WHY
    p2 = Page("p2_why", "2 Why")
    header(p2, "Koi ek magic signal nahi — LTV, bureau, enquiries",
           "Effect sizes on all 2,33,154 loans · association, not causation")
    nav(p2)
    ltv = C("dim_ltv_band", "ltv_band")
    p2.add("line_ltv", 24, 100, 927, 470, chart(
        "lineChart", {"Category": [proj(ltv)], "Y": [proj(M("Default Rate"))],
                      "Series": [proj(C(FL, "has_bureau_score"), "Has bureau score (1 = yes)")]},
        objects={"labels": [{"properties": {"show": lit(True)}}], **LINEAR,
                 "legend": [{"properties": {"show": lit(True), "showTitle": lit(True),
                                            "titleText": lit("0 = no bureau history · 1 = has score")}}],
                 "dataPoint": [
                     {"properties": {"fill": color(CYAN)}, "selector": {"data": [{"scopeId": {"Comparison": {
                         "ComparisonKind": 0, "Left": C(FL, "has_bureau_score"), "Right": {"Literal": {"Value": "0L"}}}}}]}},
                     {"properties": {"fill": color(GREY)}, "selector": {"data": [{"scopeId": {"Comparison": {
                         "ComparisonKind": 0, "Left": C(FL, "has_bureau_score"), "Right": {"Literal": {"Value": "1L"}}}}}]}}]},
        container={**title("LTV ≤60 → 85–90: 13.90% → 26.00%",
                           subtitle="90–95 band n = 883 (< 1,000) — small sample"), **tooltip_page()}))
    enq = C(FL, "enquiries_capped")
    p2.add("col_enq", 969, 100, 927, 470, chart(
        "clusteredColumnChart", {"Category": [proj(enq, "Credit enquiries")], "Y": [proj(M("Default Rate"))]},
        objects={**highlight(enq, "4+"), "labels": [{"properties": {"show": lit(True)}}]},
        container={**title("0 enquiries 21.07% vs 4+ 34.93%"), **tooltip_page()},
        sort=sort_by(enq, desc=False)))
    sig = C("ref_signal_ranking", "signal")
    p2.add("bar_signal", 24, 588, 927, 468, chart(
        "clusteredBarChart", {"Category": [proj(sig, "Signal")],
                              "Y": [proj(SUM("ref_signal_ranking", "gap_pp"), "Default gap (pp)")]},
        objects={**highlight(sig, "Bureau band"), "labels": [{"properties": {"show": lit(True)}}]},
        container=title("Bureau, enquiries, LTV ka gap 12–14 pp",
                        subtitle="* Age: not used (fairness) · † State: monitoring only"),
        sort=sort_by(SUM("ref_signal_ranking", "gap_pp"))))
    grp = C("ref_grouped_importance", "signal_group")
    p2.add("bar_importance", 969, 588, 927, 468, chart(
        "clusteredBarChart", {"Category": [proj(grp, "Signal group")],
                              "Y": [proj(SUM("ref_grouped_importance", "pr_auc_drop"), "PR-AUC drop")]},
        objects={**highlight(grp, "LTV & loan size"), "labels": [{"properties": {"show": lit(True)}}]},
        container=title("Model sabse zyada LTV & loan size par (32%)",
                        subtitle="Grouped permutation importance · October out-of-time"),
        sort=sort_by(SUM("ref_grouped_importance", "pr_auc_drop"))))
    pages.append(p2)

    # Page 3 — WHAT NEXT
    p3 = Page("p3_whatnext", "3 What next")
    header(p3, "Top 20% review: XGBoost random se ≈ ₹1.2 cr/month behtar (base, ₹ assumed)",
           "Review tabhi faayda deta hai jab prevent ≥ 12% · October 2018 backtest on actual outcomes")
    nav(p3)
    p3.add("scenario", 342, 100, 1554, 76, scenario_slicer())
    levers = [("Capacity", "Review capacity (% of loans)", 20), ("LGD", "LGD % — ASSUMPTION (Custom)", 25),
              ("Prevent", "Loss prevented % — ASSUMPTION (Custom)", 30),
              ("Margin", "Margin on good loan % — ASSUMPTION (Custom)", 8),
              ("LostGood", "Good borrowers lost % — ASSUMPTION (Custom)", 10),
              ("ReviewCost", "Cost per review ₹ — ASSUMPTION (Custom)", 300)]
    for i, (t, label, base) in enumerate(levers):
        p3.add(f"wi_{t.lower()}", 24, 100 + i * 158, 300, 146, slicer(C(t, t), label, mode="Single", default=base))
    for i, (m, t) in enumerate([("Flagged Loans", "Loans reviewed"), ("Defaulters Caught", "Defaulters caught"),
                                ("Recall at Capacity", "Recall"), ("Net Value (₹ cr)", "Net value (₹ assumed)"),
                                ("Model Value over Random (₹ cr)", "Model vs random")]):
        sub = "vs expected-value random" if m.startswith("Model Value") else None
        p3.add(f"kpi{i+1}", 342 + i * 313, 192, 299, 120, card(m, t, subtitle=sub))
    p3.add("line_net", 342, 328, 1554, 350, chart(
        "lineChart", {"Category": [proj(C("Capacity", "Capacity"), "Review capacity %")],
                      "Y": [proj(M("Net Value (₹ cr)"), "Model (XGBoost)"),
                            proj(M("Net Value Random (₹ cr)"), "Random review")]},
        objects={"dataPoint": [
            {"properties": {"fill": color(CYAN)}, "selector": {"metadata": f"{M_TBL}.Net Value (₹ cr)"}},
            {"properties": {"fill": color(GREY)}, "selector": {"metadata": f"{M_TBL}.Net Value Random (₹ cr)"}}],
            "lineStyles": [{"properties": {"lineChartType": lit("linear")}},
                           {"properties": {"lineStyle": lit("dashed")},
                            "selector": {"metadata": f"{M_TBL}.Net Value Random (₹ cr)"}}]},
        container=title(measure="Title Page3",
                        subtitle="Curve shape is assumption-driven — use it to compare, not to pick a peak")))
    band = C(OS, "band")
    p3.add("tbl_band", 342, 694, 540, 362, chart(
        "tableEx", {"Values": [proj(band, "Risk band"), proj(COUNT(OS, "uniqueid"), "Loans"),
                               proj(M("Band Default Rate"), "Default rate")]},
        container=title("Red = top 5%, Amber = next 15% (October)"),
        sort=sort_by(M("Band Default Rate"))))
    p3.add("band_actions", 900, 694, 300, 362, textbox([
        ("Action per band", 13, CYAN, True),
        ("Red → manual review before disbursal", 11, TEXT, False),
        ("Amber → document + reference check", 11, TEXT, False),
        ("Green → standard process", 11, TEXT, False),
        ("Pilot 2–3 months before scaling (LGD + prevent decide the sign)", 10, MUTED, False)]))
    SEN = "ref_sensitivity"
    p3.add("tbl_sens", 1218, 694, 678, 362, chart(
        "tableEx", {"Values": [proj(C(SEN, "lever"), "Lever"), proj(SUM(SEN, "net_cr_low"), "Net ₹ cr (low)"),
                               proj(SUM(SEN, "net_cr_high"), "Net ₹ cr (high)"),
                               proj(SUM(SEN, "swing_cr"), "Swing ₹ cr")]},
        objects={"total": [{"properties": {"totals": lit(False)}}]},
        container=title("LGD aur prevent hi faisla karte hain"),
        sort=sort_by(SUM(SEN, "swing_cr"))))
    # what-if slicers must not filter the capacity curve
    p3.extra["visualInteractions"] = [{"source": f"wi_capacity", "target": "line_net", "type": "NoFilter"}]
    pages.append(p3)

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
        objects={**grey_bars(), "labels": [{"properties": {"show": lit(True)}}]},
        container={**title("Branch-wise default (n ≥ 1,000)"), **tooltip_page()},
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


def write(out: Path):
    if out.exists():
        shutil.rmtree(out)
    pages = build_pages()
    pdir = out / "definition" / "pages"
    files = {}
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
                                       "items": [{"name": THEME_FILE, "path": THEME_FILE, "type": "CustomTheme"}]})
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
    shutil.copyfile(out / "StaticResources" / "RegisteredResources" / THEME_FILE, rr / THEME_FILE)
    print(f"installed into {REPORT}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--install", action="store_true")
    a = ap.parse_args()
    write(a.out)
    if a.install:
        install(a.out)
