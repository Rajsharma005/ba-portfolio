"""Project 01 · Day 7 — champion explainability and fairness.

1. Refit the logistic champion exactly as notebook 05 (train = Aug–Sep, C from model_results.json) and prove the
   October scores match oct_scores.csv, so everything below describes the deployed score.
2. Grouped permutation importance for the CHAMPION (notebook 05 computed it for XGBoost).
3. Reason codes: for every October loan in Red/Amber, the 3 signal groups that push its log-odds up the most
   versus the average training applicant. Logistic is additive in log-odds, so the contributions add up exactly.
4. Fairness (report-only): flag rate, recall, precision and false-flag rate by age band. Age is NOT a model input.

Writes data/explain_results.json and powerbi/data/fact_reason_codes.csv, ref_reason_summary.csv,
ref_fairness_age.csv, and refreshes ref_grouped_importance.csv with the champion's numbers.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "powerbi" / "data"
SEED = 42
base = json.loads((ROOT / "data" / "baseline_results.json").read_text(encoding="utf-8"))
model = json.loads((ROOT / "data" / "model_results.json").read_text(encoding="utf-8"))
NUM, CAT = base["features"]["numeric"], base["features"]["categorical"]

df = pd.read_csv(ROOT / "data" / "clean" / "loans_clean.csv", parse_dates=["disbursal_date"])
df["manufacturer_id"] = df["manufacturer_id"].astype(str)
trn = df[df["split"] == "train"]
oct_ = df[df["split"] == "oot_test"].reset_index(drop=True)
X = lambda d: d[NUM + CAT]

# ---------------------------------------------------------------- 1. refit the champion (copy of notebook 05) --------
SKEWED = [c for c in NUM if c.endswith(("_amount", "_balance", "_amt", "_cost")) and c != "ltv"]


def make_pre():
    signed_log = FunctionTransformer(lambda X: np.sign(X) * np.log1p(np.abs(X)), feature_names_out="one-to-one")
    return ColumnTransformer([
        ("log_num", Pipeline([("log", signed_log), ("sc", StandardScaler())]), SKEWED),
        ("num", StandardScaler(), [c for c in NUM if c not in SKEWED]),
        ("cat", OneHotEncoder(handle_unknown="infrequent_if_exist", min_frequency=1000, sparse_output=False), CAT)])


lr = Pipeline([("pre", make_pre()), ("clf", LogisticRegression(C=model["lr_best_C"], max_iter=3000))]) \
    .fit(X(trn), trn["loan_default"].values)
s_lr = lr.predict_proba(X(oct_))[:, 1]
saved = pd.read_csv(ROOT / "data" / "clean" / "oct_scores.csv")
assert (saved["uniqueid"].values == oct_["uniqueid"].values).all()
max_diff = float(np.abs(saved["score_lr"].values - s_lr).max())
assert max_diff < 1e-6, f"refit does not reproduce the champion (max diff {max_diff})"
print(f"refit reproduces the champion: max score difference {max_diff:.2e}")

y = oct_["loan_default"].values
R = {"refit_max_score_diff": max_diff, "oct_loans": len(oct_), "oct_defaulters": int(y.sum())}

# champion's own calibration and train-vs-October gap (notebook 05 reported these for XGBoost)
from sklearn.metrics import brier_score_loss
y_tr = trn["loan_default"].values
dec = pd.qcut(pd.Series(s_lr).rank(method="first"), 10, labels=range(1, 11))
cal = pd.DataFrame({"decile": dec, "pred": s_lr, "actual": y}).groupby("decile", observed=True).agg(
    n=("actual", "size"), mean_pred_pct=("pred", "mean"), actual_pct=("actual", "mean"))
cal[["mean_pred_pct", "actual_pct"]] = (cal[["mean_pred_pct", "actual_pct"]] * 100).round(2)
gap = (cal["actual_pct"] - cal["mean_pred_pct"]).round(2)
R["champion_calibration"] = {"deciles": cal.reset_index().astype({"decile": int}).to_dict("records"),
                             "under_prediction_pp_min": float(gap.min()), "under_prediction_pp_max": float(gap.max()),
                             "train_default_pct": round(y_tr.mean() * 100, 2), "oct_default_pct": round(y.mean() * 100, 2),
                             "brier": round(float(brier_score_loss(y, s_lr)), 4)}
from sklearn.metrics import roc_auc_score
R["roc_auc_champion"] = round(float(roc_auc_score(y, s_lr)), 4)
R["xgb_train_vs_oct_pr_auc"] = model["xgb_train_vs_test_pr_auc"]      # copied from notebook 05 for the comparison text
R["champion_train_vs_oct_pr_auc"] = {"train": round(float(average_precision_score(y_tr, lr.predict_proba(X(trn))[:, 1])), 4),
                                     "oct": round(float(average_precision_score(y, s_lr)), 4)}

# ---------------------------------------------------------------- 2. grouped permutation importance (champion) -------
GROUPS = {   # identical to notebook 05
    "LTV & loan size": ["ltv", "disbursed_amount", "asset_cost"],
    "Bureau score / band": ["perform_cns_score", "has_bureau_score", "bureau_band"],
    "Credit history depth": ["pri_no_of_accts", "pri_active_accts", "pri_current_balance", "pri_sanctioned_amount", "pri_disbursed_amount",
                             "primary_instal_amt", "average_acct_age_months", "credit_history_length_months", "neg_balance_flag"],
    "Co-applicant / guarantor loans": ["sec_no_of_accts", "sec_active_accts", "sec_overdue_accts", "sec_current_balance",
                                       "sec_sanctioned_amount", "sec_disbursed_amount", "sec_instal_amt"],
    "Overdue & delinquency": ["pri_overdue_accts", "delinquent_accts_in_last_six_months", "any_overdue_acct", "any_delinquent_6m"],
    "Credit hunger (enquiries, new loans)": ["no_of_inquiries", "new_accts_in_last_six_months"],
    "KYC documents": ["aadhar_flag", "pan_flag", "voterid_flag", "driving_flag", "passport_flag"],
    "Employment type": ["employment_type"], "Manufacturer": ["manufacturer_id"],
}
assert sorted(sum(GROUPS.values(), [])) == sorted(NUM + CAT)
base_pr = average_precision_score(y, s_lr)
Xo = X(oct_)
rng = np.random.default_rng(SEED)
imp = {}
for g, cols in GROUPS.items():
    drops = []
    for _ in range(3):
        Xp = Xo.copy()
        idx = rng.permutation(len(Xp))
        Xp[cols] = Xo[cols].iloc[idx].values
        drops.append(base_pr - average_precision_score(y, lr.predict_proba(Xp)[:, 1]))
    imp[g] = round(float(np.mean(drops)), 4)
imp = dict(sorted(imp.items(), key=lambda kv: -kv[1]))
pos_total = sum(v for v in imp.values() if v > 0)
R["champion_grouped_importance_pr_auc_drop"] = imp
R["champion_top_group"] = {"group": next(iter(imp)), "share_of_total_drop": round(next(iter(imp.values())) / pos_total, 4)}
pd.Series(imp, name="pr_auc_drop").rename_axis("signal_group").reset_index().to_csv(OUT / "ref_grouped_importance.csv", index=False)

# ---------------------------------------------------------------- 3. reason codes ------------------------------------
pre, clf = lr.named_steps["pre"], lr.named_steps["clf"]
names = pre.get_feature_names_out()


def raw_feature(n):
    block, col = n.split("__", 1)
    if block != "cat":
        return col
    return next(c for c in CAT if col.startswith(c + "_"))


g_of = {f: g for g, fs in GROUPS.items() for f in fs}
col_group = np.array([g_of[raw_feature(n)] for n in names])
w = clf.coef_[0]
mu = pre.transform(X(trn)).mean(axis=0)              # the "average applicant" in model space
Z = pre.transform(Xo)
contrib_cols = (Z - mu) * w                           # log-odds points per model column, vs the average applicant
group_names = list(GROUPS)
contrib = pd.DataFrame({g: contrib_cols[:, col_group == g].sum(axis=1) for g in group_names})
# Additivity check: logit(score) = logit(average applicant) + sum of contributions
logit = np.log(s_lr / (1 - s_lr))
assert np.allclose(logit, clf.intercept_[0] + w @ mu + contrib.sum(axis=1).values, atol=1e-8)

bands = pd.read_csv(OUT / "fact_oct_scores.csv", usecols=["uniqueid", "band", "risk_rank_lr"])
oct_b = oct_.merge(bands, on="uniqueid", how="left")
assert oct_b["band"].notna().all() and (oct_b["uniqueid"].values == oct_["uniqueid"].values).all()


MIN_POINTS = 0.05   # a reason must add >= 0.05 log-odds (about 5% higher odds); smaller pushes are noise to a credit officer
yes = lambda v: "yes" if v == 1 else "no"
n_of = lambda v, one, many=None: f"{int(v)} {one if int(v) == 1 else (many or one + 's')}"
FEATURE_TEXT = {
    "ltv": lambda r: f"LTV {r.ltv:.0f}%", "disbursed_amount": lambda r: f"loan ₹{r.disbursed_amount:,.0f}",
    "asset_cost": lambda r: f"vehicle cost ₹{r.asset_cost:,.0f}",
    "perform_cns_score": lambda r: f"bureau score {int(r.perform_cns_score)}",
    "has_bureau_score": lambda r: "no bureau score" if r.has_bureau_score == 0 else "has a bureau score",
    "bureau_band": lambda r: "no bureau history" if r.bureau_band == "No history" else f"bureau band {r.bureau_band}",
    "pri_no_of_accts": lambda r: n_of(r.pri_no_of_accts, "past loan"), "pri_active_accts": lambda r: n_of(r.pri_active_accts, "active loan"),
    "pri_current_balance": lambda r: f"outstanding ₹{r.pri_current_balance:,.0f}",
    "pri_sanctioned_amount": lambda r: f"past sanctioned ₹{r.pri_sanctioned_amount:,.0f}",
    "pri_disbursed_amount": lambda r: f"past disbursed ₹{r.pri_disbursed_amount:,.0f}",
    "primary_instal_amt": lambda r: f"current EMIs ₹{r.primary_instal_amt:,.0f}",
    "average_acct_age_months": lambda r: f"average loan age {int(r.average_acct_age_months)} months",
    "credit_history_length_months": lambda r: f"{int(r.credit_history_length_months)} months of credit history",
    "neg_balance_flag": lambda r: "negative balance on file" if r.neg_balance_flag == 1 else "no negative balance",
    "pri_overdue_accts": lambda r: n_of(r.pri_overdue_accts, "overdue loan"),
    "delinquent_accts_in_last_six_months": lambda r: n_of(r.delinquent_accts_in_last_six_months, "account") + " delinquent in 6 months",
    "any_overdue_acct": lambda r: "an overdue loan" if r.any_overdue_acct == 1 else "no overdue loan",
    "any_delinquent_6m": lambda r: "delinquent in 6 months" if r.any_delinquent_6m == 1 else "no recent delinquency",
    "no_of_inquiries": lambda r: n_of(r.no_of_inquiries, "credit enquiry", "credit enquiries"),
    "new_accts_in_last_six_months": lambda r: n_of(r.new_accts_in_last_six_months, "new loan") + " in 6 months",
    "aadhar_flag": lambda r: "no Aadhaar on file" if r.aadhar_flag == 0 else "Aadhaar on file",
    "pan_flag": lambda r: f"PAN: {yes(r.pan_flag)}", "voterid_flag": lambda r: "voter ID used as KYC" if r.voterid_flag == 1 else "no voter ID",
    "driving_flag": lambda r: f"driving licence: {yes(r.driving_flag)}", "passport_flag": lambda r: f"passport: {yes(r.passport_flag)}",
    "employment_type": lambda r: f"{r.employment_type}", "manufacturer_id": lambda r: f"vehicle make id {r.manufacturer_id}",
}
FEATURE_TEXT.update({c: (lambda c: lambda r: f"{c.replace('_', ' ')} {getattr(r, c):,.0f}")(c)
                     for c in GROUPS["Co-applicant / guarantor loans"]})
assert set(FEATURE_TEXT) == set(NUM + CAT)
# continuous features: show the typical (training median) value so the direction is clear
MED = trn[NUM].median()
for c, unit in [("ltv", "%"), ("disbursed_amount", "₹"), ("asset_cost", "₹"), ("primary_instal_amt", "₹"),
                ("pri_current_balance", "₹"), ("credit_history_length_months", " months"), ("average_acct_age_months", " months")]:
    f0 = FEATURE_TEXT[c]
    typ = f"₹{MED[c]:,.0f}" if unit == "₹" else f"{MED[c]:.0f}{unit}"
    FEATURE_TEXT[c] = (lambda f0, typ: lambda r: f"{f0(r)} (typical {typ})")(f0, typ)
col_raw = np.array([raw_feature(n) for n in names])


def evidence(i, r, g):
    """Name the 1–2 raw features inside the group that push this loan's risk up the most."""
    feats = pd.Series(contrib_cols[i, col_group == g], index=col_raw[col_group == g]).groupby(level=0).sum()
    top = feats[feats > 0].sort_values(ascending=False).head(2)
    return " · ".join(FEATURE_TEXT[f](r) for f in top.index)


rows, top1 = [], {}
flag_idx = np.where(oct_b["band"].isin(["Red", "Amber"]))[0]
for i in flag_idx:
    c = contrib.iloc[i]
    pos = c[c >= MIN_POINTS].sort_values(ascending=False).head(3)
    r = oct_b.iloc[i]
    for rank, (g, v) in enumerate(pos.items(), 1):
        rows.append({"uniqueid": int(r.uniqueid), "band": r.band, "risk_rank_lr": int(r.risk_rank_lr), "reason_rank": rank,
                     "reason_group": g, "evidence": evidence(i, r, g), "log_odds_points": round(float(v), 4)})
rc = pd.DataFrame(rows).sort_values(["risk_rank_lr", "reason_rank"])
rc.to_csv(OUT / "fact_reason_codes.csv", index=False)

summary = []
for b in ["Red", "Amber"]:
    sub = rc[rc["band"] == b]
    n_b = int((oct_b["band"] == b).sum())
    for g in group_names:
        summary.append({"band": b, "reason_group": g, "band_loans": n_b,
                        "pct_top1": round((sub[(sub.reason_rank == 1) & (sub.reason_group == g)].shape[0]) / n_b * 100, 2),
                        "pct_top3": round(sub[sub.reason_group == g]["uniqueid"].nunique() / n_b * 100, 2)})
summ = pd.DataFrame(summary).sort_values(["band", "pct_top3"], ascending=[False, False])
summ.to_csv(OUT / "ref_reason_summary.csv", index=False)
n_reasons = rc.groupby("uniqueid").size()
R["reason_codes"] = {
    "method": "log-odds contribution vs the average Aug–Sep applicant, summed per signal group; top 3 groups adding >= 0.05 log-odds",
    "loans_with_codes": int(rc["uniqueid"].nunique()), "flagged_loans": int(len(flag_idx)),
    "red_loans": int((oct_b["band"] == "Red").sum()), "amber_loans": int((oct_b["band"] == "Amber").sum()),
    "min_log_odds_points": MIN_POINTS,
    "loans_with_fewer_than_3_reasons": int(len(flag_idx) - (n_reasons == 3).sum()),
    "loans_with_no_reason": int(len(flag_idx) - len(n_reasons)),
    "red_top3_pct": summ[summ.band == "Red"].set_index("reason_group")["pct_top3"].to_dict(),
    "red_top1_pct": summ[summ.band == "Red"].set_index("reason_group")["pct_top1"].to_dict(),
    "amber_top3_pct": summ[summ.band == "Amber"].set_index("reason_group")["pct_top3"].to_dict(),
    "example_riskiest": rc[rc["risk_rank_lr"] == rc["risk_rank_lr"].min()][["reason_rank", "reason_group", "evidence", "log_odds_points"]].to_dict("records"),
}

# ---------------------------------------------------------------- 4. fairness by age band (report-only) ---------------
AIR_MIN, PREC_GAP_PP, MIN_N = 0.80, 5.0, 1000      # decisions (not regulation): see impact.md
flag = oct_b["band"].isin(["Red", "Amber"]).values
overall_prec = y[flag].mean()
fair = []
for a, g in oct_b.assign(flag=flag).groupby("age_band", sort=True):
    yy, ff = g["loan_default"].values, g["flag"].values
    fair.append({"age_band": a, "loans": len(g), "default_rate_pct": round(yy.mean() * 100, 3),
                 "flag_rate_pct": round(ff.mean() * 100, 3), "red_rate_pct": round((g["band"] == "Red").mean() * 100, 3),
                 "recall_pct": round(ff[yy == 1].mean() * 100, 3), "precision_pct": round(yy[ff].mean() * 100, 3),
                 "false_flag_rate_pct": round(ff[yy == 0].mean() * 100, 3)})
fa = pd.DataFrame(fair)
best_pass = (100 - fa["flag_rate_pct"]).max()
fa["pass_rate_ratio"] = ((100 - fa["flag_rate_pct"]) / best_pass).round(3)
fa["precision_gap_pp"] = (fa["precision_pct"] - overall_prec * 100).round(3)
fa["flag_vs_default_ratio"] = ((fa["flag_rate_pct"] / (flag.mean() * 100)) / (fa["default_rate_pct"] / (y.mean() * 100))).round(3)
fa["status"] = np.where(fa["loans"] < MIN_N, "small sample",
                np.where((fa["pass_rate_ratio"] < AIR_MIN) | (fa["precision_gap_pp"].abs() > PREC_GAP_PP), "review", "ok"))
fa.to_csv(OUT / "ref_fairness_age.csv", index=False)
R["fairness_age"] = {"rules": {"pass_rate_ratio_min": AIR_MIN, "precision_gap_max_pp": PREC_GAP_PP, "min_segment_n": MIN_N},
                     "overall_flag_rate_pct": round(flag.mean() * 100, 2), "overall_precision_pct": round(overall_prec * 100, 2),
                     "by_band": fa.to_dict("records"), "any_review": bool((fa["status"] == "review").any())}

(ROOT / "data" / "explain_results.json").write_text(json.dumps(R, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps({k: v for k, v in R.items() if k != "reason_codes"}, indent=1, ensure_ascii=False))
print(json.dumps(R["reason_codes"], indent=1, ensure_ascii=False))
print(summ.to_string(index=False))
