"""Write the reason-code + fairness section into README.md and impact.md (between <!-- trust:start/end --> markers).

Every number comes from data/explain_results.json (notebooks/09_reason_codes_fairness.py). Re-run after notebook 09.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ex = json.loads((ROOT / "data" / "explain_results.json").read_text(encoding="utf-8"))
rc, fa = ex["reason_codes"], ex["fairness_age"]
B = fa["by_band"]


def inr(x):
    s = str(int(x))
    if len(s) <= 3:
        return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:]); head = head[:-2]
    if head:
        parts.insert(0, head)
    return ",".join(parts) + "," + tail


red = sorted(rc["red_top3_pct"].items(), key=lambda kv: -kv[1])
prec = [b["precision_pct"] for b in B]
worst = min(B, key=lambda b: b["pass_rate_ratio"])
young, old = B[0], B[-1]

block = f"""**Why a file is flagged (reason codes).** Each of the {inr(rc['flagged_loans'])} Red + Amber files carries up to three reasons: the signal groups that raise its log-odds most versus the average Aug–Sep applicant (each adds ≥ {rc['min_log_odds_points']}). The logistic score is additive, so the reasons add up exactly to the score ([`notebooks/09_reason_codes_fairness.py`](notebooks/09_reason_codes_fairness.py)).

| Top-3 reason (share of files) | Red | Amber |
|---|---|---|
""" + "".join(f"| {g} | {v:.0f}% | {rc['amber_top3_pct'][g]:.0f}% |\n" for g, v in red[:6]) + f"""
Red files are flagged mostly for LTV / loan size and an adverse bureau or repayment record; Amber files mostly for a thin credit history ({rc['amber_top3_pct']['Credit history depth']:.0f}%) and LTV. The riskiest October file: {'; '.join(f"{r['reason_group']} ({r['evidence']})" for r in rc['example_riskiest'])}. KYC and vehicle make are reasons to verify, never reasons to decline on their own.

**Is a flag fair across ages?** Age is not a model input, so this is checked from outside (report-only, every month):

| Age band | Loans | Default rate | Flagged | Defaulters caught | Flag precision | Pass ratio |
|---|---|---|---|---|---|---|
""" + "".join(f"| {b['age_band']} | {inr(b['loans'])} | {b['default_rate_pct']:.1f}% | {b['flag_rate_pct']:.1f}% | "
              f"{b['recall_pct']:.1f}% | {b['precision_pct']:.1f}% | {b['pass_rate_ratio']:.2f} |\n" for b in B) + f"""
- **A flag means similar risk at every age:** flag precision is {min(prec):.0f}–{max(prec):.0f}% in all five bands.
- **No band is singled out:** the lowest pass ratio (not-flagged rate vs the best band) is {worst['pass_rate_ratio']:.2f} ({worst['age_band']}). The review line is {fa['rules']['pass_rate_ratio_min']:.2f}, borrowed from the US four-fifths rule of thumb as a trigger, not a legal test; a second trigger is flag precision {fa['rules']['precision_gap_max_pp']:.0f}+ pp off the {fa['overall_precision_pct']:.1f}% average.
- **Gap to watch:** {young['age_band']} default the most ({young['default_rate_pct']:.1f}%) but the score catches only {young['recall_pct']:.1f}% of their defaulters, vs {old['recall_pct']:.1f}% for {old['age_band']}. Age stays out of the model on purpose; track this gap monthly.
"""

for name, heading in [("README.md", ""), ("impact.md", "## Trust: reason codes and fairness (champion, October)\n\n")]:
    p = ROOT / name
    t = p.read_text(encoding="utf-8")
    a, b = t.index("<!-- trust:start -->"), t.index("<!-- trust:end -->")
    t = t[:a] + "<!-- trust:start -->\n" + heading + block + t[b:]
    p.write_text(t, encoding="utf-8")
    print("wrote trust section into", name)
