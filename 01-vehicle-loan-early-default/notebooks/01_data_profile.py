"""Project 01 — Day 1: data understanding (L&T vehicle loan default).

Profiles the raw L&T Financial Services two-wheeler loan data. Every number written to
data/profile.json, the data dictionary and the README comes from this script — nothing is typed by hand.

Run (from the project folder):  ..\\.venv\\Scripts\\python.exe notebooks\\01_data_profile.py
"""
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "profile.json"
TARGET = "loan_default"

train = pd.read_csv(RAW / "train.csv")
test = pd.read_csv(RAW / "test.csv")
n = len(train)


def pct(x, base=n):
    return round(float(x) / base * 100, 2)


def months(s):
    """'1yrs 11mon' -> 23"""
    m = re.fullmatch(r"(\d+)yrs (\d+)mon", str(s))
    return int(m.group(1)) * 12 + int(m.group(2)) if m else None


prof = {
    "train_shape": list(train.shape),
    "test_shape": list(test.shape),
    "test_has_target": TARGET in test.columns,
    "columns": list(train.columns),
    "dtypes": {c: str(t) for c, t in train.dtypes.items()},
    "id_unique": bool(train["UniqueID"].is_unique),
    "id_overlap_train_test": len(set(train["UniqueID"]) & set(test["UniqueID"])),
    "duplicate_rows_excl_id": int(train.drop(columns="UniqueID").duplicated().sum()),
    "missing": {c: int(v) for c, v in train.isna().sum().items()},
    "missing_pct": {c: pct(v) for c, v in train.isna().sum().items()},
    "rows_with_any_missing": int(train.isna().any(axis=1).sum()),
    "target_counts": {str(k): int(v) for k, v in train[TARGET].value_counts().items()},
    "target_pct": {str(k): round(float(v) * 100, 2) for k, v in train[TARGET].value_counts(normalize=True).items()},
    "nunique": {c: int(v) for c, v in train.nunique().items()},
    "constant_columns": [c for c in train.columns if train[c].nunique(dropna=False) == 1],
}

# --- Dates -------------------------------------------------------------------
disb = pd.to_datetime(train["DisbursalDate"], format="%d-%m-%y")
disb_test = pd.to_datetime(test["DisbursalDate"], format="%d-%m-%y")
dob_naive = pd.to_datetime(train["Date.of.Birth"], format="%d-%m-%y")  # pandas: yy 00-68 -> 20yy
dob_after_disb = dob_naive > disb
dob_fixed = dob_naive.where(~dob_after_disb, dob_naive - pd.DateOffset(years=100))
age = ((disb - dob_fixed).dt.days / 365.25)
prof["dates"] = {
    "train_disbursal_min": str(disb.min().date()), "train_disbursal_max": str(disb.max().date()),
    "test_disbursal_min": str(disb_test.min().date()), "test_disbursal_max": str(disb_test.max().date()),
    "train_rows_by_month": {str(k): int(v) for k, v in disb.dt.to_period("M").value_counts().sort_index().items()},
    "default_pct_by_month": {str(k): round(float(v) * 100, 2)
                             for k, v in train.groupby(disb.dt.to_period("M"))[TARGET].mean().items()},
    "dob_parsed_after_disbursal": int(dob_after_disb.sum()),
    "dob_parsed_after_disbursal_pct": pct(dob_after_disb.sum()),
    "age_at_disbursal_after_fix": {k: round(float(v), 2) for k, v in
                                   age.describe(percentiles=[.01, .5, .99]).items()},
    "age_under_18_after_fix": int((age < 18).sum()),
}

# --- Bureau score ------------------------------------------------------------
score = train["PERFORM_CNS.SCORE"]
desc = train["PERFORM_CNS.SCORE.DESCRIPTION"]
not_scored = desc.str.startswith("No Bureau") | desc.str.startswith("Not Scored")
prof["bureau"] = {
    "score_zero": int((score == 0).sum()), "score_zero_pct": pct((score == 0).sum()),
    "no_bureau_history": int((desc == "No Bureau History Available").sum()),
    "no_bureau_history_pct": pct((desc == "No Bureau History Available").sum()),
    "not_scored_total_incl_no_history": int(not_scored.sum()),
    "not_scored_total_pct": pct(not_scored.sum()),
    "score_range_when_scored": [int(score[~not_scored].min()), int(score[~not_scored].max())],
    "description_counts": {k: int(v) for k, v in desc.value_counts().items()},
    "default_pct_scored_vs_not": {
        "scored": round(float(train.loc[~not_scored, TARGET].mean()) * 100, 2),
        "not_scored": round(float(train.loc[not_scored, TARGET].mean()) * 100, 2)},
}

# --- Text durations ----------------------------------------------------------
dur = {}
for c in ["AVERAGE.ACCT.AGE", "CREDIT.HISTORY.LENGTH"]:
    m = train[c].map(months)
    dur[c] = {"unparsed": int(m.isna().sum()), "zero_months": int((m == 0).sum()),
              "median_months": float(m.median()), "max_months": int(m.max())}
prof["durations"] = dur

# --- Data-quality flags --------------------------------------------------------
prof["quality"] = {
    "negative_PRI.CURRENT.BALANCE": int((train["PRI.CURRENT.BALANCE"] < 0).sum()),
    "negative_SEC.CURRENT.BALANCE": int((train["SEC.CURRENT.BALANCE"] < 0).sum()),
    "disbursed_gt_asset_cost": int((train["disbursed_amount"] > train["asset_cost"]).sum()),
    "ltv_min_max": [float(train["ltv"].min()), float(train["ltv"].max())],
}

# --- Exposure (unit assumed ₹ — not stated in source) ----------------------------
amt = train["disbursed_amount"]
prof["exposure"] = {
    "total_disbursed": int(amt.sum()),
    "disbursed_to_defaulters": int(amt[train[TARGET] == 1].sum()),
    "disbursed_to_defaulters_pct": round(float(amt[train[TARGET] == 1].sum() / amt.sum() * 100), 2),
    "median_disbursed": float(amt.median()),
}

# --- Categorical / ID columns --------------------------------------------------
prof["categories"] = {c: {str(k): int(v) for k, v in train[c].value_counts(dropna=False).items()}
                      for c in ["Employment.Type", "manufacturer_id", "Aadhar_flag", "PAN_flag",
                                "VoterID_flag", "Driving_flag", "Passport_flag", "MobileNo_Avl_Flag", TARGET]}
prof["default_pct_by"] = {c: {str(k): round(float(v) * 100, 2) for k, v in
                              train.groupby(train[c].astype("object").fillna("Missing"))[TARGET].mean().items()}
                          for c in ["Employment.Type", "Aadhar_flag", "VoterID_flag", "PAN_flag"]}

# --- Numeric summary -------------------------------------------------------------
num_cols = ["disbursed_amount", "asset_cost", "ltv", "PERFORM_CNS.SCORE",
            "PRI.NO.OF.ACCTS", "PRI.ACTIVE.ACCTS", "PRI.OVERDUE.ACCTS", "PRI.CURRENT.BALANCE",
            "PRI.SANCTIONED.AMOUNT", "PRI.DISBURSED.AMOUNT", "SEC.NO.OF.ACCTS", "SEC.CURRENT.BALANCE",
            "PRIMARY.INSTAL.AMT", "SEC.INSTAL.AMT", "NEW.ACCTS.IN.LAST.SIX.MONTHS",
            "DELINQUENT.ACCTS.IN.LAST.SIX.MONTHS", "NO.OF_INQUIRIES"]
d = train[num_cols].describe(percentiles=[.5, .95, .99]).round(2)
prof["numeric"] = {c: {k: float(v) for k, v in d[c].items()} for c in num_cols}
prof["zero_counts"] = {c: int((train[c] == 0).sum()) for c in num_cols}

OUT.write_text(json.dumps(prof, indent=2), encoding="utf-8")
print(json.dumps({k: prof[k] for k in ["train_shape", "test_shape", "target_counts", "target_pct",
                                        "constant_columns", "dates", "bureau", "durations", "quality",
                                        "default_pct_by"]}, indent=1)[:6000])
