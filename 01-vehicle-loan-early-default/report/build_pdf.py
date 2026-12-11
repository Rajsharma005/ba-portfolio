"""Project 01 — Day 7: 6-page PDF report (Exec summary → Problem & KPIs → Insights → Model & ₹ → Action plan → Trust & method).

Every number is read from the project's result files or recomputed here from powerbi/data/*.csv; nothing is typed in.
Run from the repo root:  .venv\\Scripts\\python.exe 01-vehicle-loan-early-default\\report\\build_pdf.py
Output: report/Project01_Vehicle_Loan_Early_Default_Report.pdf  (+ report/figures/pdf_*.png)
"""
import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "templates"))
import pdf_report as R  # noqa: E402

FIG = ROOT / "report" / "figures"
OUT = ROOT / "report" / "Project01_Vehicle_Loan_Early_Default_Report.pdf"
J = lambda n: json.loads((ROOT / "data" / n).read_text(encoding="utf-8"))
prof, eda, model, imp, pilot = J("profile.json"), J("eda_results.json"), J("model_results.json"), J("impact_results.json"), J("pilot_power.json")
ex = J("explain_results.json")   # notebooks/09_reason_codes_fairness.py
A = imp["assumptions"]; a = {k: v["base"] for k, v in A.items()}


# ---------------- formatting ----------------
def inr(x):
    """Indian digit grouping: 233154 → 2,33,154."""
    s = str(int(round(x))); neg = s.startswith("-"); s = s.lstrip("-")
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        head = ",".join([head[max(0, i - 2):i] for i in range(len(head), 0, -2)][::-1])
        s = head + "," + tail
    return ("−" if neg else "") + s


pct = lambda x, d=2: f"{x * 100:.{d}f}%"
def cr(x):
    """₹ crore with Indian grouping: 1267.36 → ₹1,267.36 cr."""
    whole, frac = f"{abs(x):.2f}".split(".")
    return ("−" if x < 0 else "") + f"₹{inr(int(whole))}.{frac} cr"

# ---------------- recompute from the scored October file ----------------
o = pd.read_csv(ROOT / "powerbi" / "data" / "fact_oct_scores.csv")
f = pd.read_csv(ROOT / "powerbi" / "data" / "fact_loans.csv", usecols=["uniqueid", "ltv", "bureau_band"])
o = o.merge(f, on="uniqueid", how="left")
n, D = len(o), int(o["loan_default"].sum())
exp_def = (o["disbursed_amount"] * o["loan_default"]).sum()


def parts(g):
    la = (g["disbursed_amount"] * g["loan_default"]).sum() * a["lgd"] * a["prevent"] / 1e7
    gm = (g["disbursed_amount"] * (1 - g["loan_default"])).sum() * a["margin"] * a["lost_good"] / 1e7
    rc = len(g) * a["review_cost"] / 1e7
    return la, gm, rc, la - gm - rc


def top(rank_col, cap): return o[o[rank_col] <= round(n * cap)]


caps = np.arange(0, 101)
net_lr = [0.0] + [parts(top("risk_rank_lr", c / 100))[3] for c in caps[1:]]
net_xgb = [0.0] + [parts(top("risk_rank", c / 100))[3] for c in caps[1:]]
# Random review: expected value (same as the dashboard) = capacity share of every ₹ term
tot = parts(o)
net_rand = [(c / 100) * (tot[0] - tot[1]) - round(n * c / 100) * a["review_cost"] / 1e7 for c in caps]

lr20, lr5, xgb20 = parts(top("risk_rank_lr", 0.20)), parts(top("risk_rank_lr", 0.05)), parts(top("risk_rank", 0.20))
caught20 = int(top("risk_rank_lr", 0.20)["loan_default"].sum()); caught5 = int(top("risk_rank_lr", 0.05)["loan_default"].sum())
recall20, recall_x20 = caught20 / D, int(top("risk_rank", 0.20)["loan_default"].sum()) / D
k20, k5 = round(n * 0.20), round(n * 0.05)
lift20 = recall20 / (k20 / n)
over_rand = lr20[3] - net_rand[20]
be20 = pilot["pilots"]["Red + Amber 20% (full pilot)"]["break_even_prevent"]
be5 = pilot["pilots"]["Red 5% (month 1)"]["break_even_prevent"]

bands = []
for b in ["Red", "Amber", "Green"]:
    g = o[o["band"] == b]
    bands.append(dict(band=b, n=len(g), rate=g["loan_default"].mean(), ltv=g["ltv"].median(),
                      nohist=(g["bureau_band"] == "No history").mean(), d=int(g["loan_default"].sum())))
assert bands[0]["d"] == caught5 and bands[0]["d"] + bands[1]["d"] == caught20   # band = champion rank cut

# Facts from the profile / EDA
N_all = prof["train_shape"][0]
def_all = prof["target_counts"]["1"] if "1" in prof["target_counts"] else prof["target_counts"][1]
rate_all = eda["overall_default_pct"]
exp_cr = prof["exposure"]["disbursed_to_defaulters"] / 1e7
tot_cr = prof["exposure"]["total_disbursed"] / 1e7
nohist_pct, noscore_pct = prof["bureau"]["no_bureau_history_pct"], prof["bureau"]["not_scored_total_pct"]
bb = {r["bureau_band"]: r for r in eda["segments"]["bureau_band"]}
ltv_all = {r["ltv_band"]: r for r in eda["ltv_all"]}; ltv_nh = {r["ltv_band"]: r for r in eda["ltv_no_history"]}
enq = {r["enquiries_capped"]: r for r in eda["enquiries"]}
months = eda["by_month"]
oot = {r["model"][0]: r for r in model["oot_results"]}   # A random, B rule, C LR, D XGB
boot = model["bootstrap_xgb_minus_lr"]["pr_auc"]
sens = pilot["champion_sensitivity_20pct_cr"]
pp = pilot["pilots"]
ph = pilot["phased_pilot"]["power_by_true_prevent"]["3_months_total"]
cal_gap = [J("explain_results.json")["champion_calibration"][k] for k in ("under_prediction_pp_min", "under_prediction_pp_max")]  # champion

# ---------------- charts ----------------
R.mpl_style()

# C1 bureau band
order = ["Very Low", "Low", "Medium", "High", "Very High", "Not scored", "No history"]
fig, ax = plt.subplots(figsize=(4.6, 2.9))
vals = [bb[k]["default_pct"] for k in order]
cols = [R.status_color(v, rate_all) for v in vals]   # red = 2+ pp above average, amber = within 2 pp, green = below
ax.barh(order[::-1], vals[::-1], color=cols[::-1], height=0.62)
for i, (k, v) in enumerate(zip(order[::-1], vals[::-1])):
    ax.text(v + 0.4, i, f"{v:.2f}%  (n={inr(bb[k]['n'])})", va="center", fontsize=7.2, color=R.TEXT)
ax.axvline(rate_all, color=R.GREY, lw=0.9, ls=":")
ax.text(rate_all + 0.4, -0.9, f"average {rate_all:.2f}%", color=R.MUTED, fontsize=7)
ax.set_ylim(-1.3, 6.5); ax.set_xlim(0, 44); ax.set_xlabel("First-EMI default rate (%)\nred = 2+ pp above average · amber = within 2 pp · green = below", fontsize=7.5)
ax.grid(axis="y", visible=False)
ax.set_title(f"No bureau history ({nohist_pct:.0f}% of applicants) defaults above\naverage: a score of 0 is not a low score")
c1 = R.save_fig(fig, FIG / "pdf_c1_bureau.png")

# C2 LTV
lb = [k for k in ltv_all if not ltv_all[k]["small_sample"] and k in ltv_nh]
fig, ax = plt.subplots(figsize=(4.6, 2.9))
ax.plot(lb, [ltv_all[k]["default_pct"] for k in lb], color=R.GREY, lw=2, marker="o", ms=4, label="All borrowers")
ax.plot(lb, [ltv_nh[k]["default_pct"] for k in lb], color=R.ACCENT, lw=2.2, marker="o", ms=4, label="No bureau history")
ax.set_ylim(0, 34); ax.set_ylabel("First-EMI default rate (%)"); ax.set_xlabel("Loan-to-value band (%)")
ax.legend(loc="lower right")
ax.set_title(f"Higher LTV, higher default: {ltv_all['≤60']['default_pct']:.1f}% → {ltv_all['85–90']['default_pct']:.1f}%\n"
             f"(no history: {ltv_nh['≤60']['default_pct']:.2f}% → {ltv_nh['85–90']['default_pct']:.2f}%)")
c2 = R.save_fig(fig, FIG / "pdf_c2_ltv.png")

# C5 enquiries
eo = ["0", "1", "2", "3", "4+"]
fig, ax = plt.subplots(figsize=(4.6, 2.5))
ax.bar(eo, [enq[k]["default_pct"] for k in eo], color=[R.status_color(enq[k]["default_pct"], rate_all) for k in eo], width=0.6)
for i, k in enumerate(eo):
    ax.text(i, enq[k]["default_pct"] + 1.6, f"{enq[k]['default_pct']:.1f}%\nn={inr(enq[k]['n'])}", ha="center", fontsize=6.8, color=R.TEXT)
ax.axhline(rate_all, color=R.GREY, lw=0.9, ls=":")
ax.set_ylim(0, 45); ax.set_xlabel("Credit enquiries in recent months"); ax.set_ylabel("Default rate (%)"); ax.grid(axis="x", visible=False)
ax.set_title(f"More recent enquiries, more default: {enq['0']['default_pct']:.1f}% → {enq['4+']['default_pct']:.1f}%")
c5 = R.save_fig(fig, FIG / "pdf_c5_enquiries.png")

# C6 signal ranking (effect size)
sr = sorted(eda["signal_ranking"], key=lambda r: r["gap_pp"])[-9:]
fig, ax = plt.subplots(figsize=(4.6, 2.5))
lab = [r["signal"].rstrip("*†") + (" (monitor only)" if r["signal"].endswith(("*", "†")) else "") for r in sr]
ax.barh(lab, [r["gap_pp"] for r in sr], height=0.6,
        color=[R.CONTEXT if r["signal"].endswith(("*", "†")) else (R.HL if r is sr[-1] else R.GREY) for r in sr])
for i, r in enumerate(sr):
    ax.text(r["gap_pp"] + 0.2, i, f"{r['gap_pp']:.1f}", va="center", fontsize=6.6, color=R.MUTED)
ax.set_xlabel("Default-rate gap, highest vs lowest level (pp, levels n ≥ 1,000)"); ax.grid(axis="y", visible=False)
ax.tick_params(axis="y", labelsize=7); ax.set_xlim(0, 17)
ax.set_title("Bureau band, enquiries and LTV separate risk most")
c6 = R.save_fig(fig, FIG / "pdf_c6_signals.png")

# C3 net by capacity
fig, ax = plt.subplots(figsize=(7.4, 2.9))
ax.plot(caps, net_rand, color=R.CONTEXT, lw=1.8, ls="--", label="Random review (expected value)")
ax.plot(caps, net_xgb, color=R.GREY, lw=1.6, label="Challenger: XGBoost")
ax.plot(caps, net_lr, color=R.ACCENT, lw=2.4, label="Champion: logistic")
for c, v in [(5, net_lr[5]), (20, net_lr[20])]:
    ax.scatter([c], [v], color=R.ACCENT, s=22, zorder=5)
    ax.annotate(f"top {c}%: {cr(v)}", (c, v), xytext=(8, -4 if c == 5 else -12), textcoords="offset points",
                color=R.ACCENT, fontsize=7.5)
ax.axhline(0, color=R.LINE, lw=0.8); ax.set_xlabel("% of October loans reviewed (riskiest first)")
ax.set_ylabel("Net ₹ crore / month"); ax.legend(loc="upper left")
ax.set_title(f"Top 20% review: champion nets {cr(lr20[3])}, {cr(over_rand)} more than random checks (base assumptions)")
c3 = R.save_fig(fig, FIG / "pdf_c3_net_capacity.png")

# C4 tornado (champion, 20%)
lev = sorted([k for k in A], key=lambda k: abs(sens[k][1] - sens[k][0]))
names = {"lgd": "LGD", "prevent": "Prevent", "margin": "Margin", "lost_good": "Lost good", "review_cost": "Review cost"}
fig, ax = plt.subplots(figsize=(3.6, 2.5))
for i, k in enumerate(lev):
    lo, hi = sens[k]
    ax.barh(i, max(lo, hi) - min(lo, hi), left=min(lo, hi), color=R.ACCENT if k in ("lgd", "prevent") else R.GREY, height=0.55)
    ax.text(max(lo, hi) + 0.08, i, f"{min(lo, hi):.2f} – {max(lo, hi):.2f}", va="center", fontsize=7, color=R.MUTED)
ax.axvline(sens["base"], color=R.GREY, lw=0.9, ls=":")
ax.set_yticks(range(len(lev)), [names[k] for k in lev]); ax.set_xlim(-0.2, 5.4)
ax.set_xlabel("Net ₹ cr at top 20% (low ↔ high lever)"); ax.grid(axis="y", visible=False)
ax.set_title("LGD and prevent decide the answer")
c4 = R.save_fig(fig, FIG / "pdf_c4_tornado.png")

# C7 why Red files are flagged (reason codes, champion)
rc, fa = ex["reason_codes"], ex["fairness_age"]
red = sorted(rc["red_top3_pct"].items(), key=lambda kv: kv[1])
red = [(g, v) for g, v in red if v >= 1]
fig, ax = plt.subplots(figsize=(3.9, 2.6))
ax.barh([g for g, _ in red], [v for _, v in red], height=0.6, color=[R.HL if i == len(red) - 1 else R.GREY for i in range(len(red))])
for i, (g, v) in enumerate(red):
    ax.text(v + 1, i, f"{v:.0f}%", va="center", fontsize=7, color=R.TEXT)
ax.set_xlim(0, 85); ax.tick_params(axis="y", labelsize=7); ax.grid(axis="y", visible=False)
ax.set_xlabel(f"% of the {inr(rc['red_loans'])} Red files with the group in their top 3 reasons", fontsize=7)
ax.set_title(f"{red[-1][0]} is a top-3 reason\nfor {red[-1][1]:.0f}% of Red files")
c7 = R.save_fig(fig, FIG / "pdf_c7_reasons.png")

# ---------------- document ----------------
doc = R.Doc(OUT, title="Vehicle Loan Early-Default Risk — Project 01",
            footer="Project 01 · Vehicle Loan Early-Default Risk (L&T data, Kaggle) · Raj Sharma · datatrenddynamics.com")
st = []

# Page 1 — Executive summary
st += [R.kicker("Project 01 · Credit risk · Executive summary"),
       R.h1("Review the riskiest 20% of new two-wheeler loans, but prove it pays with a 3-month pilot first"),
       R.p(f"<b>Big idea:</b> a simple, explainable score ranks each month's new loans. Reviewing the top 20% catches "
           f"{pct(recall20, 1)} of first-EMI defaulters ({lift20:.2f}× random) and, under stated assumptions, is worth "
           f"{cr(over_rand)} a month more than random checks. Whether review pays <i>at all</i> depends on one number "
           f"nobody has measured yet, so the ask is a pilot, not a rollout.", "big"),
       R.kpis([(pct(rate_all / 100), f"of {inr(N_all)} borrowers missed the first EMI"),
               (f"{lift20:.2f}×", f"recall lift at top 20% ({inr(caught20)} of {inr(D)} Oct defaulters)"),
               (cr(lr20[3]), "net / month at top 20% (base assumptions)"),
               (f"≥ {pct(be20, 1)}", "share of loss a review must prevent to break even")]),
       R.gap(4), R.h2("SCQA"),
       *R.bullets([
           f"<b>Situation.</b> {inr(N_all)} two-wheeler loans disbursed Aug–Oct 2018, {cr(tot_cr)} in total (₹ assumed). "
           f"{pct(rate_all / 100)} of borrowers ({inr(def_all)}) missed their very first EMI.",
           f"<b>Complication.</b> {noscore_pct:.2f}% of applicants have no usable bureau score ({nohist_pct:.2f}% have no history at all), "
           f"so a bureau-score rule cannot screen most of the book. The model's signal is real but modest (Oct ROC-AUC {oot['C']['roc_auc']:.4f}).",
           "<b>Question.</b> Using only information available at disbursal, which loans should underwriting review, and is it worth the cost?",
           f"<b>Answer.</b> Score every month's loans with the logistic champion. Start the review with the Red band (top 5%, "
           f"{cr(lr5[3])} / month), add Amber (top 20%, {cr(lr20[3])}), and run it as a 3-month randomised pilot. "
           f"Scale up only if the pilot shows that review prevents more than {pct(be20, 1)} of a defaulter's loss."]),
       R.gap(2), R.h2("The ask"),
       R.callout(f"<b>Approve a 3-month phased, randomised pilot:</b> month 1 on Red files, months 2–3 on Red + Amber, half of each "
                 f"band reviewed and half left as today. <b>GO</b> only if the lower 95% confidence limit of the measured prevent rate "
                 f"is above break-even ({pct(be20, 1)}). Decision at the end of month 4, because first-EMI outcomes arrive about a month after disbursal."),
       R.gap(3),
       R.table([["Step", "Files / month (Oct volume)", "Value if every file is reviewed", "Gate to the next step"],
                ["Month 1 · Red (top 5%)", inr(k5), f"{cr(lr5[3])} / month", "Process works; interim read in month 2"],
                ["Months 2–3 · Red + Amber (top 20%)", inr(k20), f"{cr(lr20[3])} / month", f"Power {ph['15pct']:.2f} if the true prevent is 15%"],
                ["Month 4 · decision", "—", "—", f"Lower 95% CL of prevent > {pct(be20, 1)} → GO"]],
               col_widths_mm=[50, 38, 42, 48], highlight_rows=(3,)),
       R.gap(3),
       R.small("Exposure ≠ loss ≠ NPA. Target = missed first EMI (an early-warning signal), not NPA (90+ days past due). "
               "All ₹ figures are one-month backtests on October 2018 actual outcomes under labelled assumptions (page 6); amounts are assumed to be ₹."),
       R.PageBreak()]

# Page 2 — Problem & KPIs
st += [R.kicker("1 · Problem and KPIs"), R.h1("An early-default problem the bureau score cannot see"),
       R.p(f"L&amp;T Financial Services lends for two-wheelers through dealers and branches. The data has {inr(N_all)} loans, "
           f"one row per loan, with the borrower's bureau record, loan terms (LTV, amount) and KYC flags at disbursal. "
           f"The label <font face='Mono'>loan_default</font> = 1 when the borrower missed the first EMI. "
           f"Loans to those borrowers total {cr(exp_cr)} ({prof['exposure']['disbursed_to_defaulters_pct']:.2f}% of the amount disbursed): "
           "this is exposure, not loss, because recoveries and later repayments are unknown."),
       R.h2("Data and split"),
       R.table([["Month", "Loans", "First-EMI defaults", "Default rate", "Role"]] +
               [[m["disbursal_month"], inr(m["n"]), inr(m["defaults"]), f"{m['default_pct']:.2f}%",
                 "Out-of-time test (touched once)" if m["disbursal_month"] == "2018-10" else "Train / tune"] for m in months],
               col_widths_mm=[25, 28, 36, 28, 61], highlight_rows=(3,)),
       R.small("Out-of-time split: the model is trained on Aug–Sep and tested on October, the way it would be used. "
               "October's default rate is the highest of the three months, so the test is a realistic stress test."),
       R.h2("KPI tree"),
       R.table([["Level", "KPI", "Baseline / how measured"],
                ["North star", "₹ lost to early default ↓ while good-loan volume is protected", "Needs lender LGD; proxied by the ₹ model on page 4"],
                ["Risk", "First-EMI default rate", f"{rate_all:.2f}% (all 3 months)"],
                ["Risk", "₹ exposure to first-EMI defaulters", f"{cr(exp_cr)} (≠ loss ≠ NPA)"],
                ["Model", "Recall at review capacity (top 20%)", "Out-of-time, October; never accuracy as headline"],
                ["Model", "PR-AUC (random = default rate) and ROC-AUC", f"Random PR-AUC {oot['A']['pr_auc']:.4f} in October"],
                ["Business", "Net ₹ of review = loss avoided − good margin lost − review cost", "Base assumptions, with sensitivity"],
                ["Business", "Share of good borrowers flagged", f"{inr(k20 - caught20)} good loans in the top 20% (Oct)"]],
               col_widths_mm=[22, 82, 74]),
       R.h2("Who uses it"),
       R.table([["Stakeholder", "Needs", "Gets"],
                ["Chief Risk Officer / credit policy", "Fewer early defaults without choking volume", "Ranked queue, ₹ trade-off, pilot rule"],
                ["Underwriters", "Which files need extra checks", "Red / Amber bands with actions"],
                ["Collections", "Whom to call before the first EMI", "Amber pre-EMI reminder list"],
                ["Compliance", "Explainable, non-discriminatory decisions", "Logistic scorecard; age, pincode, employee ID excluded"]],
               col_widths_mm=[50, 62, 66]),
       R.PageBreak()]

# Page 3 — Insights
st += [R.kicker("2 · Insights (all three months)"), R.h1("Missing credit history and high LTV mark the riskiest borrowers"),
       R.side_by_side(R.fig(c1, width_mm=88), R.fig(c2, width_mm=88)), R.gap(1),
       R.side_by_side(R.fig(c5, width_mm=88), R.fig(c6, width_mm=88)), R.gap(2),
       *R.bullets([
           f"<b>No bureau history is its own risk group.</b> {inr(bb['No history']['n'])} applicants ({nohist_pct:.2f}%) have a bureau score of 0, "
           f"which means \"no history\", not \"low score\". They default at {bb['No history']['default_pct']:.2f}%, above Very Low / Low bands "
           f"({bb['Very Low']['default_pct']:.2f}% / {bb['Low']['default_pct']:.2f}%). The model therefore gets a has-score flag, not a raw 0.",
           f"<b>LTV is the lever where the bureau is blind.</b> Default rises from {ltv_all['≤60']['default_pct']:.2f}% at LTV ≤ 60 to "
           f"{ltv_all['85–90']['default_pct']:.2f}% at 85–90, and from {ltv_nh['≤60']['default_pct']:.2f}% to {ltv_nh['85–90']['default_pct']:.2f}% "
           "for applicants with no history. (The 90–95 band is small and shown only in the notebook.)",
           f"<b>Credit hunger signals risk.</b> Applicants with 4+ recent enquiries default at {enq['4+']['default_pct']:.2f}% "
           f"vs {enq['0']['default_pct']:.2f}% with none (n = {inr(enq['4+']['n'])}, a small group).",
           f"<b>Signals are ranked by effect size, not p-values.</b> With {inr(N_all)} rows almost every gap is \"significant\", "
           "so segments with n < 1,000 are flagged and the ranking uses the default-rate gap. State and age separate risk too, "
           "but they stay out of the model (monitoring and fairness only)."]),
       R.callout("All findings are associations. High LTV is <i>associated with</i> higher default; only the pilot's "
                 "LTV-cap arm can show whether lowering LTV causes fewer defaults.", R.AMBER),
       R.PageBreak()]

# Page 4 — Model & ₹ impact
mrows = [["Approach (Oct, out-of-time)", "ROC-AUC", "PR-AUC", "Recall @ top 20%", "Lift", "Net ₹ @ 20%"]]
for key, name, net in [("A", "Random review", net_rand[20]), ("B", "Rule: bureau band × LTV", imp["approach_comparison"][1]["net_cr_at_20pct"]),
                       ("C", "Logistic regression (champion)", lr20[3]), ("D", "XGBoost (challenger)", xgb20[3])]:
    r = oot[key]
    mrows.append([name, f"{r['roc_auc']:.4f}", f"{r['pr_auc']:.4f}", pct(r["recall_top20"]), f"{r['lift_top20']:.2f}×", cr(net)])
st += [R.kicker("3 · Model and ₹ impact"), R.h1(f"The champion catches {inr(caught20)} defaulters in a 20% queue; random checks catch {inr(oot['A']['defaulters_caught'])}"),
       R.table(mrows, col_widths_mm=[58, 20, 20, 30, 18, 32], highlight_rows=(3,)),
       R.small(f"Random net = expected value. Rule net from the Day 5 notebook. XGBoost beats logistic by +{boot['mean']:.4f} PR-AUC "
               f"(bootstrap 95% CI {boot['ci95'][0]:.4f}–{boot['ci95'][1]:.4f}) and +{cr(xgb20[3] - lr20[3])} at 20%: real, but far below "
               "the swap rule (≥ 10% more net value for 3 consecutive months). So the explainable logistic scorecard is deployed and XGBoost stays the challenger."),
       R.gap(2), R.fig(c3),
       R.side_by_side(
           [R.h2("How the 20% net adds up"),
            R.table([["Step (top 20%, champion)", "₹ cr"],
                     ["Loss avoided  (defaulter exposure × LGD × prevent)", f"{lr20[0]:.2f}"],
                     ["− Good-borrower margin lost", f"−{lr20[1]:.2f}"],
                     [f"− Review cost ({inr(k20)} files × ₹{a['review_cost']:.0f})", f"−{lr20[2]:.2f}"],
                     ["= Net value / month", f"{lr20[3]:.2f}"],
                     ["Red only (top 5%) net", f"{lr5[3]:.2f}"]],
                    col_widths_mm=[70, 16], highlight_rows=(4,)),
            R.small(f"Pessimistic levers: {cr(sens['all_pessimistic'])}. Review pays only if prevent ≥ {pct(be20, 1)} (20%) or ≥ {pct(be5, 1)} (Red).")],
           R.fig(c4, width_mm=84), left_frac=0.52),
       R.PageBreak()]

# Page 5 — Recommendations & action plan
r_pp, r5 = pp["Red + Amber 20% (full pilot)"], pp["Red 5% (month 1)"]
st += [R.kicker("4 · Recommendations and action plan"), R.h1("A monthly ranked queue, tested by a randomised pilot with a pre-set go / no-go rule"),
       R.table([["Band (champion rank)", "Oct loans", "Default rate", "Median LTV", "No bureau history", "Action"],
                *[[b["band"] + (" · top 5%" if b["band"] == "Red" else " · next 15%" if b["band"] == "Amber" else " · rest"), inr(b["n"]),
                   pct(b["rate"]), f"{b['ltv']:.1f}", pct(b["nohist"]), act] for b, act in zip(bands, [
                    "Senior underwriter review; higher down payment / lower LTV; verify income and address",
                    "Document check + pre-EMI reminder call before the first due date",
                    "Standard process"])]],
               col_widths_mm=[30, 18, 20, 18, 24, 68]),
       R.small(f"Bands are cut on each month's rank, not on a score threshold, so the review workload stays fixed when the default rate drifts. "
               f"Amber is mostly new-to-credit ({pct(bands[1]['nohist'])}) with high LTV."),
       R.h2("Pilot design"),
       *R.bullets([
           "Month 1: Red only. Months 2–3: Red + Amber. Each month, randomise the band's files 50/50 into <b>reviewed</b> vs <b>standard</b>; "
           "count every randomised file (intention-to-treat).",
           "Primary outcome: first-EMI default. Second outcome: ₹ loss per file (a review may cut loss without stopping the default).",
           "Inside the pilot, test an LTV cap (≤ 80) for no-history applicants as a separate arm: it is association-based today."]),
       R.callout(f"<b>GO rule (set before the pilot):</b> scale review only if the <b>lower 95% confidence limit</b> of the measured prevent rate "
                 f"is above break-even: {pct(be20, 1)} for Red + Amber ({pct(be5, 1)} for Red alone). \"Some effect\" is not enough."),
       R.gap(2),
       R.side_by_side(
           [R.h2("How many files the GO rule needs"),
            R.table([["True prevent", "Files per arm", "Months of cohorts"],
                     *[[f"{t}%", inr(r_pp["go_rule_n_per_arm"][f"true_prevent_{t}pct"]),
                        f"{r_pp['go_rule_months_of_cohorts'][f'true_prevent_{t}pct']:.2f}"] for t in (15, 20, 30)]],
                    col_widths_mm=[24, 26, 30], highlight_rows=(1,)),
            R.small(f"If every month were Red + Amber (≈ {inr(r_pp['files_per_month'] // 2)} files per arm per month); α 0.025 one-sided (= 95% CI), "
                    f"power 80%. The phased plan (Red, then Red + Amber twice) has simulated power {ph['15pct']:.2f} at a true 15%, "
                    f"{ph['20pct']:.2f} at 20%, and only {ph['break_even']:.2f} if review just breaks even.")],
           [R.h2("Timeline (outcome lag ≈ 1 month)"),
            R.table([["Month", "What happens"], ["1", "Cohort 1 (Red) randomised"], ["2", "Cohort 2 (Red + Amber) · interim read of cohort 1"],
                     ["3", "Cohort 3 (Red + Amber) · read cohort 2"], ["4 (end)", "Cohort 3 outcomes → GO / no-go"]],
                    col_widths_mm=[16, 68], highlight_rows=(4,)),
            R.small("The lag is an assumption: the data has no EMI due dates, so confirm it with the lender.")], left_frac=0.5),
       R.h2("After the decision"),
       *R.bullets([
           "<b>GO:</b> keep Red + Amber review and re-set capacity from the measured prevent rate and the lender's own LGD.",
           "<b>No-go:</b> keep the ranked queue for monitoring only and test a different action (e.g. the LTV cap).",
           f"<b>Either way:</b> track default rate, score drift and calibration monthly (October was under-predicted by "
           f"{min(cal_gap):.1f}–{max(cal_gap):.1f} pp per decile); retrain quarterly; report flag and default rates by age band (fairness guardrail)."]),
       R.PageBreak()]

# Page 6 — Method, assumptions, limitations
bands_f = fa["by_band"]
prec = [b["precision_pct"] for b in bands_f]
worst = min(bands_f, key=lambda b: b["pass_rate_ratio"])
ex1 = rc["example_riskiest"]
st += [R.kicker("5 · Trust, methodology and limitations"), R.h1("Every flagged file has its reasons, and a flag means similar risk at every age"),
       R.side_by_side(
           [R.fig(c7, width_mm=78)],
           [R.h2("Why a file is flagged"),
            R.small(f"For each of the {inr(rc['flagged_loans'])} Red + Amber files, the signal groups that raise its log-odds most "
                    f"versus the average Aug–Sep applicant (each ≥ {rc['min_log_odds_points']}). The logistic score is additive, so the reasons "
                    "sum exactly to the score: the credit officer sees what drove the flag, not a black box."),
            R.small("<b>Riskiest October file:</b> " + "; ".join(f"{r['reason_group']} ({r['evidence']})" for r in ex1) + "."),
            R.small("KYC and vehicle make are reasons to verify, never reasons to decline on their own.")], left_frac=0.46),
       R.h2("Fairness by age band (report-only; age is not a model input)"),
       R.table([["Age band", "Loans", "Default rate", "Flagged (top 20%)", "Defaulters caught", "Flag precision", "Pass ratio"]] +
               [[b["age_band"], inr(b["loans"]), f"{b['default_rate_pct']:.1f}%", f"{b['flag_rate_pct']:.1f}%",
                 f"{b['recall_pct']:.1f}%", f"{b['precision_pct']:.1f}%", f"{b['pass_rate_ratio']:.2f}"] for b in bands_f],
               col_widths_mm=[20, 20, 24, 30, 30, 26, 20]),
       R.small(f"Flag precision is {min(prec):.0f}–{max(prec):.0f}% in every band, so a flag means similar risk at every age. The lowest pass ratio "
               f"(not-flagged rate vs the best band) is {worst['pass_rate_ratio']:.2f} ({worst['age_band']}), above a "
               f"{fa['rules']['pass_rate_ratio_min']:.2f} review line (the US four-fifths rule of thumb, used as a trigger, not a legal test). "
               f"<b>Gap to watch:</b> {bands_f[0]['age_band']} default most ({bands_f[0]['default_rate_pct']:.1f}%) but only "
               f"{bands_f[0]['recall_pct']:.1f}% of their defaulters are caught, vs {bands_f[-1]['recall_pct']:.1f}% for {bands_f[-1]['age_band']}."),
       R.side_by_side(
           [R.h2("Method"),
            *R.bullets([
                "Cleaning: score 0 → \"no history\" flag; 2-digit birth years fixed; durations parsed; every decision logged with its reason.",
                f"Features: pre-disbursal fields only (32 numeric + 3 categorical). Age, pincode and employee ID excluded (fairness / process).",
                "Tuning on Aug → Sep; refit on Aug–Sep; October tested once. Logistic regression (C = 0.01) and tuned XGBoost.",
                "Scores used for ranking only: probabilities under-predict October because the base rate drifted.",
                "₹ impact backtested on October actual outcomes, not on model probabilities."], "small")],
           [R.h2("Assumptions (illustrative, replace with lender data)"),
            R.table([["Lever", "Low", "Base", "High"]] +
                    [[names[k], *[(f"₹{A[k][s]:.0f}" if k == "review_cost" else f"{A[k][s] * 100:.0f}%") for s in ("low", "base", "high")]]
                     for k in ["lgd", "prevent", "margin", "lost_good", "review_cost"]],
                    col_widths_mm=[30, 18, 18, 18]),
            R.small("LGD = share of a first-EMI defaulter's amount finally lost. Prevent = share of that loss a review avoids. "
                    "No public India two-wheeler LGD was found, so every range is a judgement call.")], left_frac=0.52),
       R.h2("Limitations"),
       *R.bullets([
           f"Ranking power is modest (ROC-AUC {oot['C']['roc_auc']:.4f}): {pct(1 - recall20, 0)} of defaulters fall outside a 20% queue.",
           "Only three months of 2018 data: no seasonality, and nothing after 2018. Amount units are not labelled (₹ assumed).",
           "The target is a missed first EMI, not NPA. Some of these borrowers catch up later.",
           "All findings are associations. Only the randomised pilot can show the causal effect of a review.",
           "The data licence is unclear, so raw data stays out of the repository."], "small"),
       R.small("Dashboard (Power BI, 7 pages): Brief · What · Why · What next · Model · Trust · Method. "
               "Reproduce: notebooks 01–09 → data/*.json; report/build_pdf.py builds this PDF. Every number is read from those files or recomputed from the scored October data.")]

doc.build(st)
print("PDF →", OUT)
print({"recall20": round(recall20, 4), "lift": round(lift20, 3), "net20": round(lr20[3], 4), "net5": round(lr5[3], 4),
       "over_rand": round(over_rand, 4), "rand20": round(net_rand[20], 4), "parts20": [round(x, 2) for x in lr20],
       "bands": [(b["band"], b["n"], round(b["rate"], 4), b["ltv"], round(b["nohist"], 4)) for b in bands], "cal_gap": (min(cal_gap), max(cal_gap))})
