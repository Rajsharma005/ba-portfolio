"""Project 01 — Day 1: data understanding.

Profiles the raw Dream Housing Finance loan data. Every number written to
data_profile.json / the data dictionary comes from this script — nothing is typed by hand.

Run:  ..\\..\\.venv\\Scripts\\python.exe notebooks\\01_data_profile.py   (from the project folder)
"""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "profile.json"

train = pd.read_csv(RAW / "train_u6lujuX_CVtuZ9i.csv")
test = pd.read_csv(RAW / "test_Y3wMUE5_7gLdaTN.csv")

prof = {
    "train_shape": list(train.shape),
    "test_shape": list(test.shape),
    "test_has_target": "Loan_Status" in test.columns,
    "columns": list(train.columns),
    "dtypes": {c: str(t) for c, t in train.dtypes.items()},
    "loan_id_unique": bool(train["Loan_ID"].is_unique),
    "duplicate_rows_excl_id": int(train.drop(columns="Loan_ID").duplicated().sum()),
    "missing": {c: int(n) for c, n in train.isna().sum().items()},
    "missing_pct": {c: round(float(n) / len(train) * 100, 2) for c, n in train.isna().sum().items()},
    "rows_with_any_missing": int(train.isna().any(axis=1).sum()),
    "target_counts": {k: int(v) for k, v in train["Loan_Status"].value_counts().items()},
    "target_pct": {k: round(float(v) * 100, 2) for k, v in train["Loan_Status"].value_counts(normalize=True).items()},
}

cat_cols = ["Gender", "Married", "Dependents", "Education", "Self_Employed",
            "Credit_History", "Property_Area", "Loan_Amount_Term", "Loan_Status"]
prof["categories"] = {
    c: {str(k): int(v) for k, v in train[c].value_counts(dropna=False).items()} for c in cat_cols
}

num_cols = ["ApplicantIncome", "CoapplicantIncome", "LoanAmount"]
desc = train[num_cols].describe(percentiles=[.25, .5, .75, .95, .99]).round(2)
prof["numeric"] = {c: {k: float(v) for k, v in desc[c].items()} for c in num_cols}
prof["zero_counts"] = {c: int((train[c] == 0).sum()) for c in num_cols}

OUT.write_text(json.dumps(prof, indent=2))
print(json.dumps(prof, indent=2))
