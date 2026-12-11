"""Project 01: re-check every headline number in README.md and golden_tests.md against the result files
and the scored October data.

Each expected string is computed here (never typed), then searched for in README.md. Exit code 1 if any is missing.
Run from the repo root:  .venv\\Scripts\\python.exe 01-vehicle-loan-early-default\\report\\check_readme.py
"""
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
J = lambda n: json.loads((ROOT / "data" / n).read_text(encoding="utf-8"))
prof, eda, model, imp, pilot = J("profile.json"), J("eda_results.json"), J("model_results.json"), J("impact_results.json"), J("pilot_power.json")
readme = (ROOT / "README.md").read_text(encoding="utf-8")


def inr(x):
    s = str(int(round(x)))
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        s = ",".join([head[max(0, i - 2):i] for i in range(len(head), 0, -2)][::-1]) + "," + tail
    return s


pct = lambda x, d=2: f"{x * 100:.{d}f}%"
f2 = lambda x: f"{x:.2f}"

# champion ₹ backtest, same formula as build_pdf.py / the dashboard
a = {k: v["base"] for k, v in imp["assumptions"].items()}
o = pd.read_csv(ROOT / "powerbi" / "data" / "fact_oct_scores.csv")
n, D = len(o), int(o["loan_default"].sum())


def parts(g):
    la = (g["disbursed_amount"] * g["loan_default"]).sum() * a["lgd"] * a["prevent"] / 1e7
    gm = (g["disbursed_amount"] * (1 - g["loan_default"])).sum() * a["margin"] * a["lost_good"] / 1e7
    rc = len(g) * a["review_cost"] / 1e7
    return la, gm, rc, la - gm - rc


top = lambda col, cap: o[o[col] <= round(n * cap)]
lr20, lr5, xgb20 = parts(top("risk_rank_lr", .20)), parts(top("risk_rank_lr", .05)), parts(top("risk_rank", .20))
tot = parts(o)
rand20 = 0.20 * (tot[0] - tot[1]) - round(n * .20) * a["review_cost"] / 1e7
caught20 = int(top("risk_rank_lr", .20)["loan_default"].sum())
rule20 = next(r for r in imp["approach_comparison"] if r["approach"].startswith("Rule"))["net_cr_at_20pct"]
oot = {r["model"][0]: r for r in model["oot_results"]}
sens = pilot["champion_sensitivity_20pct_cr"]
pp = pilot["pilots"]
bands = {b: o[o["band"] == b] for b in ["Red", "Amber", "Green"]}
gap = {r["signal"]: r["gap_pp"] for r in eda["signal_ranking"]}
boot = model["bootstrap_xgb_minus_lr"]["pr_auc"]
ex = json.loads((ROOT / "data" / "explain_results.json").read_text(encoding="utf-8"))
cal = [ex["champion_calibration"]["under_prediction_pp_min"], ex["champion_calibration"]["under_prediction_pp_max"]]

checks = {
    "loans": inr(prof["train_shape"][0]),
    "default rate": f"{eda['overall_default_pct']:.2f}%",
    "defaulters": inr(D and prof["target_counts"].get("1", prof["target_counts"].get(1))),
    "disbursed": f"₹{inr(int(prof['exposure']['total_disbursed'] / 1e7))}.{f'{prof['exposure']['total_disbursed'] / 1e7:.2f}'.split('.')[1]} cr",
    "exposure": f"₹{prof['exposure']['disbursed_to_defaulters'] / 1e7:.2f} cr",
    "no usable score %": f"{prof['bureau']['not_scored_total_pct']:.2f}%",
    "no history n": inr(prof["bureau"]["no_bureau_history"]),
    "no history %": f"{prof['bureau']['no_bureau_history_pct']:.2f}%",
    "dob fixed": inr(eda["dob_fixed_rows"]),
    "emp missing": inr(prof["missing"]["Employment.Type"]),
    "train rows": inr(model["rows"]["train_aug_sep"]),
    "oct rows": inr(n),
    "oct defaulters": inr(D),
    "gap bureau": f"{gap['Bureau band']:.2f} pp",
    "gap enquiries": f"{gap['Enquiries']:.2f} pp",
    "gap ltv": f"{gap['LTV band']:.1f} pp",
    **{f"ROC {k}": f"{oot[k]['roc_auc']:.4f}" for k in "ABCD"},
    **{f"PR {k}": f"{oot[k]['pr_auc']:.4f}" for k in "ABCD"},
    **{f"recall {k}": pct(oot[k]["recall_top20"]) for k in "ABCD"},
    **{f"caught {k}": inr(oot[k]["defaulters_caught"]) for k in "ABCD"},
    "champion caught = backtest": inr(caught20),
    "champion recall": pct(caught20 / D),
    "lift": f"{(caught20 / D) / (round(n * .2) / n):.2f}×",
    "boot": f"+{boot['mean']:.4f}, bootstrap 95% CI {boot['ci95'][0]:.4f}–{boot['ci95'][1]:.4f}",
    "xgb extra": f"₹{xgb20[3] - lr20[3]:.2f} cr",
    "calibration": f"{min(cal):.1f}–{max(cal):.1f} pp",
    **{f"{b} loans": inr(len(g)) for b, g in bands.items()},
    **{f"{b} rate": pct(g["loan_default"].mean()) for b, g in bands.items()},
    "break-even 20": pct(pp["Red + Amber 20% (full pilot)"]["break_even_prevent"], 1),
    "break-even 5": pct(pp["Red 5% (month 1)"]["break_even_prevent"], 1),
    "power 15%": f"{pilot['phased_pilot']['power_by_true_prevent']['3_months_total']['15pct']:.2f}",
    "files 20": inr(round(n * .2)),
    "loss avoided": f"| {lr20[0]:.2f} |",
    "margin lost": f"| −{lr20[1]:.2f} |",
    "review cost": f"| −{lr20[2]:.2f} |",
    "net 20": f"**{lr20[3]:.2f}**",
    "over random": f"₹{lr20[3] - rand20:.2f} cr",
    "over rule": f"₹{lr20[3] - rule20:.2f} cr",
    "net 5": f"₹{lr5[3]:.2f} cr",
    "lgd range": f"₹{sens['lgd'][0]:.2f} cr to ₹{sens['lgd'][1]:.2f} cr",
    "prevent range": f"₹{sens['prevent'][0]:.2f} cr to ₹{sens['prevent'][1]:.2f} cr",
    "pessimistic": f"−₹{abs(sens['all_pessimistic']):.2f} cr",
    "outside queue": f"about {round((1 - caught20 / D) * 100, -1):.0f}% of defaulters",
    **{f"month {m}": f"{v:.2f}%" for m, v in zip(["Aug", "Sep", "Oct"], [r["default_pct"] for r in eda["by_month"]])},
}

xgb_caught = int(top("risk_rank", .20)["loan_default"].sum())
golden = {k: checks[k] for k in ["default rate", "no history n", "no history %", "dob fixed", "oct rows", "oct defaulters",
                                 "champion recall", "lift", "Red loans", "Red rate", "Amber loans", "Amber rate", "Green loans",
                                 "Green rate", "break-even 20", "break-even 5", "power 15%", "files 20", "net 5"] if k != "net 5"}
golden.update({
    "recall rule / random": f"{pct(oot['B']['recall_top20'])} ({inr(oot['B']['defaulters_caught'])}). Random {pct(oot['A']['recall_top20'])} ({inr(oot['A']['defaulters_caught'])})",
    "xgb recall": f"XGBoost {pct(xgb_caught / D)} ({inr(xgb_caught)})",
    "champion caught": f"({inr(caught20)} caught",
    "boot": f"PR-AUC +{boot['mean']:.4f} (95% CI {boot['ci95'][0]:.4f}–{boot['ci95'][1]:.4f})",
    "xgb vs lr": f"net ₹{xgb20[3]:.2f} cr vs ₹{lr20[3]:.2f} cr = **+₹{xgb20[3] - lr20[3]:.2f} cr (+{(xgb20[3] / lr20[3] - 1) * 100:.1f}%)**, +{xgb_caught - caught20} defaulters",
    "waterfall": f"₹{lr20[0]:.2f} cr loss avoided − ₹{lr20[1]:.2f} cr good margin lost − ₹{lr20[2]:.2f} cr review cost = **₹{lr20[3]:.2f} cr / month**",
    "random": f"nets ₹{rand20:.2f} cr, so the score adds **₹{lr20[3] - rand20:.2f} cr**",
    "lgd": f"**₹{sens['lgd'][0]:.2f} cr → ₹{sens['lgd'][1]:.2f} cr**",
    "prevent": f"₹{sens['prevent'][0]:.2f} cr → ₹{sens['prevent'][1]:.2f} cr",
    "pessimistic": f"**−₹{abs(sens['all_pessimistic']):.2f} cr**",
    "oct base rate": f"({pct(D / n)} default in October)",
})
rcx, fax = ex["reason_codes"], ex["fairness_age"]
fb = {r["age_band"]: r for r in fax["by_band"]}
precs = [r["precision_pct"] for r in fax["by_band"]]
worst = min(fax["by_band"], key=lambda r: r["pass_rate_ratio"])
cc, tv = ex["champion_calibration"], ex["champion_train_vs_oct_pr_auc"]
golden.update({
    "red ltv": f"**{rcx['red_top3_pct']['LTV & loan size']:.2f}%** of the {inr(rcx['red_loans'])} Red files",
    "red bureau": f"bureau score / band **{rcx['red_top3_pct']['Bureau score / band']:.2f}%**",
    "red overdue": f"overdue & delinquency **{rcx['red_top3_pct']['Overdue & delinquency']:.2f}%**",
    "amber history": f"thin credit history **{rcx['amber_top3_pct']['Credit history depth']:.2f}%**",
    "min points": f"≥ {rcx['min_log_odds_points']} log-odds",
    "precision range": f"**{min(precs):.2f}–{max(precs):.2f}%**",
    "pass ratio": f"**{worst['pass_rate_ratio']:.3f}** ({worst['age_band']})",
    "young": f"(**{fb['18–25']['default_rate_pct']:.2f}%**) but recall is **{fb['18–25']['recall_pct']:.2f}%** vs **{fb['45+']['recall_pct']:.2f}%**",
    "train vs oct": f"train **{tv['train']:.4f}** vs October **{tv['oct']:.4f}**",
    "calibration lr": f"**{cc['under_prediction_pp_min']:.2f}–{cc['under_prediction_pp_max']:.2f} pp**",
    "rates": f"default rate {cc['train_default_pct']:.2f}% → {cc['oct_default_pct']:.2f}%",
})
golden_text = (ROOT / "golden_tests.md").read_text(encoding="utf-8")

bad = 0
for name, text, dct in [("README.md", readme, checks), ("golden_tests.md", golden_text, golden)]:
    missing = {k: v for k, v in dct.items() if v not in text}
    for k, v in dct.items():
        print(("OK  " if k not in missing else "MISS"), f"{k:28s} {v}")
    print(f"--> {name}: {len(dct) - len(missing)}/{len(dct)} numbers match the data\n")
    bad += len(missing)
sys.exit(1 if bad else 0)
