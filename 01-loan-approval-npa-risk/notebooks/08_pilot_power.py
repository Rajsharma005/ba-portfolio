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
        "baseline_default_rate": round(p0, 4),
        "break_even_prevent": round(be, 4),
        "n_per_arm_to_detect_break_even": need_be,
        "months_to_detect_break_even": round(need_be / per_arm_month, 2),
        "n_per_arm_to_detect_base_prevent_30pct": need_base,
        "months_to_detect_base_prevent": round(need_base / per_arm_month, 2),
        "mde_relative_after_months": {m: round(mde(p0, per_arm_month * m), 4) for m in (1, 2, 3)},
    }

(ROOT / "data" / "pilot_power.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps(out, indent=2, ensure_ascii=False))
