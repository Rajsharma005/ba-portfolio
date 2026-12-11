"""Project 01 — Day 7: pilot power calculation (how many files and months the review pilot needs).

Design: each month, the champion (logistic) ranks new loans. Files in the pilot band are randomised 50/50:
"reviewed" vs "standard process". Outcome = first-EMI default (intention-to-treat: every randomised file counts,
including ones the review declines or changes).

Mapping used (an ASSUMPTION, stated in impact.md): a review that "prevents" x% of a flagged defaulter's loss is
tested here as an x% relative drop in the first-EMI default rate of reviewed files. If reviews act by cutting the
loss on loans that still default (e.g. lower LTV), the default-rate test understates them — track ₹ loss too.

Test: two-sided two-proportion z-test, alpha 0.05, power 0.80 (pooled-variance formula).
Volumes = October 2018 in this dataset (98,364 loans). Real monthly volume at the lender will differ.

Writes data/pilot_power.json. Run from the project folder:  ..\\.venv\\Scripts\\python.exe notebooks\\08_pilot_power.py
"""
import json
import math
from pathlib import Path

import pandas as pd
from scipy.stats import norm

ROOT = Path(__file__).resolve().parents[1]
o = pd.read_csv(ROOT / "powerbi" / "data" / "fact_oct_scores.csv")
a = {k: v["base"] for k, v in json.loads((ROOT / "data" / "impact_results.json").read_text(encoding="utf-8"))["assumptions"].items()}
n = len(o)
ALPHA, POWER = 0.05, 0.80
za, zb = norm.ppf(1 - ALPHA / 2), norm.ppf(POWER)


def n_per_arm(p0, rel):
    p1 = p0 * (1 - rel)
    pbar = (p0 + p1) / 2
    num = za * math.sqrt(2 * pbar * (1 - pbar)) + zb * math.sqrt(p0 * (1 - p0) + p1 * (1 - p1))
    return math.ceil(num ** 2 / (p0 - p1) ** 2)


def mde(p0, m):
    """Smallest relative drop detectable with m files per arm (bisection on n_per_arm)."""
    lo, hi = 1e-4, 0.99
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if n_per_arm(p0, mid) > m else (lo, mid)
    return hi


def break_even(g):
    """Prevent share at which review of group g has net ₹ = 0 (base levers)."""
    gain = (g["disbursed_amount"] * g["loan_default"]).sum() * a["lgd"]
    cost = (g["disbursed_amount"] * (1 - g["loan_default"])).sum() * a["margin"] * a["lost_good"] + len(g) * a["review_cost"]
    return cost / gain


out = {"alpha": ALPHA, "power": POWER, "split": "50/50", "volume_source": "October 2018, this dataset", "pilots": {}}
for name, cap in [("Red 5% (month 1)", 0.05), ("Red + Amber 20% (full pilot)", 0.20)]:
    g = o[o["risk_rank_lr"] <= round(n * cap)]
    p0, files = g["loan_default"].mean(), len(g)
    per_arm_month = files // 2
    be = break_even(g)
    need_be, need_base = n_per_arm(p0, be), n_per_arm(p0, a["prevent"])
    out["pilots"][name] = {
        "files_per_month": files,
        "baseline_default_rate_exact": p0, "break_even_prevent_exact": be,
        "baseline_default_rate": round(p0, 4),
        "break_even_prevent": round(be, 4),
        "n_per_arm_to_detect_break_even": need_be,
        "months_to_detect_break_even": round(need_be / per_arm_month, 2),
        "n_per_arm_to_detect_base_prevent_30pct": need_base,
        "months_to_detect_base_prevent": round(need_base / per_arm_month, 2),
        "mde_relative_after_months": {m: round(mde(p0, per_arm_month * m), 4) for m in (1, 2, 3)},
    }

# --- Go/no-go rule: GO only if the lower 95% confidence limit of prevent is above break-even ----------------
# prevent = 1 - RR (RR = default rate reviewed / standard). LCL(prevent) > b  <=>  upper 95% limit of RR < 1 - b.
# One-sided test on log RR (Katz CI), alpha 0.025 one-sided = two-sided 95% CI. Needed files per arm when the TRUE
# prevent is theta (> b). If theta == b the rule passes only ~2.5% of the time, by design.
za1 = norm.ppf(0.975)


def n_rule(p0, b, theta):
    p1 = p0 * (1 - theta)
    var1 = (1 - p0) / p0 + (1 - p1) / p1          # n * Var(log RR_hat)
    return math.ceil((za1 + zb) ** 2 * var1 / (math.log(1 - theta) - math.log(1 - b)) ** 2)


for name, cap in [("Red 5% (month 1)", 0.05), ("Red + Amber 20% (full pilot)", 0.20)]:
    pr = out["pilots"][name]
    p0, b, per_arm_month = pr["baseline_default_rate_exact"], pr["break_even_prevent_exact"], pr["files_per_month"] // 2
    pr["go_rule"] = "GO only if lower 95% confidence limit of prevent > break-even"
    pr["go_rule_n_per_arm"] = {f"true_prevent_{int(th*100)}pct": n_rule(p0, b, th) for th in (0.15, 0.20, 0.30)}
    pr["go_rule_months_of_cohorts"] = {k: round(v / per_arm_month, 2) for k, v in pr["go_rule_n_per_arm"].items()}
    del pr["baseline_default_rate_exact"], pr["break_even_prevent_exact"]

# --- Champion (logistic) sensitivity at 20%: one lever at a time + all pessimistic (for INTERVIEW_PREP) -----------
A = json.loads((ROOT / "data" / "impact_results.json").read_text(encoding="utf-8"))["assumptions"]
g20 = o[o["risk_rank_lr"] <= round(n * 0.20)]


def net(lv):
    return ((g20["disbursed_amount"] * g20["loan_default"]).sum() * lv["lgd"] * lv["prevent"]
            - (g20["disbursed_amount"] * (1 - g20["loan_default"])).sum() * lv["margin"] * lv["lost_good"]
            - len(g20) * lv["review_cost"]) / 1e7


bad = {k: (v["high"] if k in ("margin", "lost_good", "review_cost") else v["low"]) for k, v in A.items()}
out["champion_sensitivity_20pct_cr"] = {"base": round(net(a), 2), "all_pessimistic": round(net(bad), 2),
                                        **{k: [round(net({**a, k: A[k]["low"]}), 2), round(net({**a, k: A[k]["high"]}), 2)] for k in A}}

(ROOT / "data" / "pilot_power.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps(out, indent=2, ensure_ascii=False))
