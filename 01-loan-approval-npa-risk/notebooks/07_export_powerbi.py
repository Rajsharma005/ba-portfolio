"""Project 01 — Day 6 prep: export Power BI-ready tables + expected values for validation.

Writes to powerbi/data/:
  fact_loans.csv        all 2,33,154 loans (descriptive pages)            — not in git (size)
  fact_oct_scores.csv   October loans with scores, risk_rank (XGB), band, risk_rank_lr (champion) — not in git (size)
  ref_*.csv             small reference tables from the results JSONs     — in git
  expected_values.json  numbers the dashboard MUST reproduce (DAX check)

Run (from the project folder):  ..\\.venv\\Scripts\\python.exe notebooks\\07_export_powerbi.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "powerbi" / "data"
OUT.mkdir(parents=True, exist_ok=True)
J = lambda n: json.loads((ROOT / "data" / n).read_text(encoding="utf-8"))
model, impact, eda = J("model_results.json"), J("impact_results.json"), J("eda_results.json")

# --- fact_loans -------------------------------------------------------------------
df = pd.read_csv(ROOT / "data" / "clean" / "loans_clean.csv")
df["amount_quintile"] = pd.qcut(df["disbursed_amount"], 5, labels=["Q1 (smallest)", "Q2", "Q3", "Q4", "Q5 (largest)"])
keep = ["uniqueid", "disbursal_month", "split", "loan_default", "disbursed_amount", "asset_cost", "ltv", "ltv_band",
        "bureau_band", "has_bureau_score", "enquiries_capped", "employment_type", "state_id", "branch_id",
        "manufacturer_id", "age_band", "any_overdue_acct", "any_delinquent_6m", "amount_quintile"]
fact = df[keep].copy()
fact["state"] = "State " + fact["state_id"].astype(str)
fact["branch"] = "Branch " + fact["branch_id"].astype(str)
fact.to_csv(OUT / "fact_loans.csv", index=False)

# --- fact_oct_scores: same stable ordering as notebooks 05/06 -------------------------
sc = pd.read_csv(ROOT / "data" / "clean" / "oct_scores.csv")
order = np.argsort(-sc["score_xgb"].values, kind="stable")
sc = sc.iloc[order].reset_index(drop=True)
sc["risk_rank"] = np.arange(1, len(sc) + 1)                  # 1 = riskiest; integer → exact match with Python capacity cut
n = len(sc)
# Champion (logistic) rank: stable sort on score_lr over the XGB-ordered frame (ties keep the XGB order)
sc["risk_rank_lr"] = 0
sc.loc[np.argsort(-sc["score_lr"].values, kind="stable"), "risk_rank_lr"] = np.arange(1, n + 1)
# Bands follow the deployed champion (logistic) since 11 Dec 2026 — the pilot reviews Red/Amber by this rank
sc["band"] = np.select([sc["risk_rank_lr"] <= round(n * 0.05), sc["risk_rank_lr"] <= round(n * 0.20)], ["Red", "Amber"], "Green")
sc[["uniqueid", "loan_default", "disbursed_amount", "score_xgb", "score_lr", "score_rule", "risk_rank", "band", "risk_rank_lr"]].to_csv(
    OUT / "fact_oct_scores.csv", index=False)

# --- reference tables ---------------------------------------------------------------
pd.DataFrame(model["oot_results"]).to_csv(OUT / "ref_model_comparison.csv", index=False)
pd.DataFrame(model["capacity_table"]).to_csv(OUT / "ref_capacity_table.csv", index=False)
pd.Series(model["grouped_permutation_importance_pr_auc_drop"], name="pr_auc_drop").rename_axis("signal_group").reset_index() \
    .to_csv(OUT / "ref_grouped_importance.csv", index=False)
pd.DataFrame(eda["signal_ranking"]).to_csv(OUT / "ref_signal_ranking.csv", index=False)
# Dashboard tables show readable lever names (no measure or table depends on the raw keys)
LEVER_NAME = {"lgd": "Loss given default (LGD)", "prevent": "Loss a review prevents", "margin": "Margin on a good loan",
              "lost_good": "Good borrowers lost to friction", "review_cost": "Cost per review (₹)"}
pd.DataFrame([{"lever": LEVER_NAME[k], **v} for k, v in impact["assumptions"].items()]).to_csv(OUT / "ref_assumptions.csv", index=False)
# Sensitivity table = deployed champion (logistic), top 20%, one lever at a time (Day 5 table was XGBoost)
_A = impact["assumptions"]; _b = {k: v["base"] for k, v in _A.items()}
_def = (sc["disbursed_amount"] * sc["loan_default"]).values; _good = (sc["disbursed_amount"] * (1 - sc["loan_default"])).values
_ord = np.argsort(sc["risk_rank_lr"].values)
_cdef, _cgood = np.concatenate([[0], np.cumsum(_def[_ord])]), np.concatenate([[0], np.cumsum(_good[_ord])])


def _net(lv, cap):
    k = int(round(n * cap / 100))
    return (_cdef[k] * lv["lgd"] * lv["prevent"] - _cgood[k] * lv["margin"] * lv["lost_good"] - k * lv["review_cost"]) / 1e7


rows = []
for key in _A:
    lo, hi = {**_b, key: _A[key]["low"]}, {**_b, key: _A[key]["high"]}
    rows.append({"lever": LEVER_NAME[key], "net_cr_low": round(_net(lo, 20), 2), "net_cr_high": round(_net(hi, 20), 2),
                 "swing_cr": round(abs(_net(hi, 20) - _net(lo, 20)), 2),
                 "best_cap_pct_if_low": int(max(range(101), key=lambda c: _net(lo, c))),
                 "best_cap_pct_if_high": int(max(range(101), key=lambda c: _net(hi, c)))})
pd.DataFrame(rows).sort_values("swing_cr", ascending=False).to_csv(OUT / "ref_sensitivity.csv", index=False)

# --- expected values: recompute independently from the exported files -----------------
f = pd.read_csv(OUT / "fact_loans.csv")
o = pd.read_csv(OUT / "fact_oct_scores.csv")
chk = o.merge(f[["uniqueid", "loan_default", "disbursed_amount"]], on="uniqueid", how="left", suffixes=("", "_f"))
assert len(o) == n and (chk["loan_default"] == chk["loan_default_f"]).all() and (chk["disbursed_amount"] == chk["disbursed_amount_f"]).all()
k20 = int(round(n * 0.20))
top = o[o["risk_rank_lr"] <= k20]        # Page 3 shows the deployed logistic champion (since 11 Dec 2026)
top_x = o[o["risk_rank"] <= k20]         # XGBoost challenger, shown only as the comparison line
a = {k: v["base"] for k, v in impact["assumptions"].items()}
net20 = ((top["disbursed_amount"] * top["loan_default"]).sum() * a["lgd"] * a["prevent"]
         - (top["disbursed_amount"] * (1 - top["loan_default"])).sum() * a["margin"] * a["lost_good"]
         - k20 * a["review_cost"]) / 1e7
exp = {
    "Page 1 — Total loans": int(len(f)),
    "Page 1 — First-EMI default rate %": round(f["loan_default"].mean() * 100, 2),
    "Page 1 — Exposure to defaulters ₹ cr (₹ assumed)": round((f["disbursed_amount"] * f["loan_default"]).sum() / 1e7, 2),
    "Page 1 — Default % Aug / Sep / Oct": [round(v * 100, 2) for v in f.groupby("disbursal_month")["loan_default"].mean()],
    "Page 2 — Default % No history": round(f.loc[f["bureau_band"] == "No history", "loan_default"].mean() * 100, 2),
    "Page 2 — Default % LTV ≤60 / 85–90": [round(f.loc[f["ltv_band"] == b, "loan_default"].mean() * 100, 2) for b in ["≤60", "85–90"]],
    "Page 3 — Oct loans": n,
    "Page 3 — Flagged at 20%": k20,
    "Page 3 — Defaulters caught at 20%": int(top["loan_default"].sum()),
    "Page 3 — Recall at 20% %": round(top["loan_default"].sum() / o["loan_default"].sum() * 100, 2),
    "Page 3 — Net ₹ cr at 20%, base assumptions": round(float(net20), 2),
    "Page 3 — Challenger (XGBoost) defaulters caught at 20%": int(top_x["loan_default"].sum()),
    # Expected value of reviewing a RANDOM 20% (DAX formula; the notebook's single seeded draw gave 0.78)
    "Page 3 — Net ₹ cr random 20% (expected value)": round(float((0.20 * ((o["disbursed_amount"] * o["loan_default"]).sum() * a["lgd"] * a["prevent"]
                                                                   - (o["disbursed_amount"] * (1 - o["loan_default"])).sum() * a["margin"] * a["lost_good"])
                                                                  - k20 * a["review_cost"]) / 1e7), 2),
    "Page 3 — Red / Amber / Green loans": [int((o["band"] == b).sum()) for b in ["Red", "Amber", "Green"]],
    "Page 3 — Red / Amber / Green default %": [round(o.loc[o["band"] == b, "loan_default"].mean() * 100, 2) for b in ["Red", "Amber", "Green"]],
}
# Cross-check against the notebook results (must be identical)
lr_oot = next(r for r in model["oot_results"] if r["model"].startswith("C."))
assert exp["Page 3 — Defaulters caught at 20%"] == lr_oot["defaulters_caught"]
assert exp["Page 3 — Recall at 20% %"] == round(lr_oot["recall_top20"] * 100, 2)
assert exp["Page 3 — Challenger (XGBoost) defaulters caught at 20%"] == next(
    r["defaulters_caught"] for r in model["capacity_table"] if r["capacity_pct"] == 20)
assert exp["Page 1 — First-EMI default rate %"] == eda["overall_default_pct"]
(OUT / "expected_values.json").write_text(json.dumps(exp, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps(exp, indent=1, ensure_ascii=False))
print({p.name: f"{p.stat().st_size/1e6:.1f} MB" for p in sorted(OUT.glob("*.csv"))})
