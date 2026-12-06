"""Project 01 — Day 1: build data_dictionary.md from data/profile.json.

Every count / % is read from profile.json (produced by 01_data_profile.py), so the document
cannot drift from the data. Meanings come from the dataset's own data_dictionary.csv;
the Role/Notes columns are our analysis decisions (see cleaning_log.md).
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
p = json.loads((ROOT / "data" / "profile.json").read_text(encoding="utf-8"))
n = p["train_shape"][0]
dq, bu, dt = p["quality"], p["bureau"], p["dates"]

ID, LEAK = "ID — drop", "High-cardinality ID"
DESC = {
    "UniqueID": (ID, "Loan identifier", "Unique; no overlap with test IDs."),
    "disbursed_amount": ("Numeric", "Amount of loan disbursed", "Unit not stated; values fit ₹ for two-wheeler loans — treat ₹ as an assumption."),
    "asset_cost": ("Numeric", "Cost of the asset (vehicle)", f"Disbursed > asset cost in {dq['disbursed_gt_asset_cost']} rows."),
    "ltv": ("Numeric (%)", "Loan-to-value of the asset", f"Range {dq['ltv_min_max'][0]}–{dq['ltv_min_max'][1]}."),
    "branch_id": (LEAK, "Branch where the loan was disbursed", f"{p['nunique']['branch_id']} branches. Use as segment, consider target encoding in CV only."),
    "supplier_id": (LEAK, "Vehicle dealer", f"{p['nunique']['supplier_id']} dealers → overfitting risk."),
    "manufacturer_id": ("Categorical (ID)", "Vehicle manufacturer (anonymised)", f"{p['nunique']['manufacturer_id']} values; top 2 cover most rows."),
    "Current_pincode_ID": (LEAK, "Customer's current pincode (anonymised). Source dictionary calls it `Current_pincode`.", f"{p['nunique']['Current_pincode_ID']} values. Fairness/geo-redlining risk → not a driver."),
    "Date.of.Birth": ("Date (dd-mm-yy)", "Customer date of birth", f"2-digit year: {dt['dob_parsed_after_disbursal']} rows ({dt['dob_parsed_after_disbursal_pct']}%) parse after disbursal → subtract 100 years. Fairness-sensitive (age)."),
    "Employment.Type": ("Categorical", "Salaried / Self employed", "Only column with missing values."),
    "DisbursalDate": ("Date (dd-mm-yy)", "Date of disbursement", f"Train {dt['train_disbursal_min']} → {dt['train_disbursal_max']}; test {dt['test_disbursal_min']} → {dt['test_disbursal_max']}."),
    "State_ID": ("Categorical (ID)", "State of disbursement (anonymised)", f"{p['nunique']['State_ID']} states."),
    "Employee_code_ID": (LEAK, "Employee who logged the disbursement", f"{p['nunique']['Employee_code_ID']} employees. Process/ops signal, not a customer trait → exclude from the scoring model."),
    "MobileNo_Avl_Flag": ("Flag — drop", "1 if mobile number shared", "Constant (always 1) → no information."),
    "Aadhar_flag": ("Flag", "1 if Aadhaar shared", "KYC document flag."),
    "PAN_flag": ("Flag", "1 if PAN shared", "KYC document flag."),
    "VoterID_flag": ("Flag", "1 if Voter ID shared", "KYC document flag."),
    "Driving_flag": ("Flag", "1 if driving licence shared", "KYC document flag."),
    "Passport_flag": ("Flag", "1 if passport shared", "KYC document flag."),
    "PERFORM_CNS.SCORE": ("Numeric", "Bureau score", f"0 = no bureau history ({bu['score_zero']} rows, {bu['score_zero_pct']}%) — NOT a real score. Scored range {bu['score_range_when_scored'][0]}–{bu['score_range_when_scored'][1]}."),
    "PERFORM_CNS.SCORE.DESCRIPTION": ("Categorical", "Bureau risk band (A–M) or 'Not Scored' reason", f"{p['nunique']['PERFORM_CNS.SCORE.DESCRIPTION']} values."),
    "PRI.NO.OF.ACCTS": ("Count", "Total loans taken (primary = own loans) at disbursement", ""),
    "PRI.ACTIVE.ACCTS": ("Count", "Active primary loans", ""),
    "PRI.OVERDUE.ACCTS": ("Count", "Primary accounts in default at disbursement", "Source calls these 'default accounts'."),
    "PRI.CURRENT.BALANCE": ("Numeric", "Principal outstanding on active primary loans", f"{dq['negative_PRI.CURRENT.BALANCE']} negative values."),
    "PRI.SANCTIONED.AMOUNT": ("Numeric", "Total sanctioned on all primary loans", ""),
    "PRI.DISBURSED.AMOUNT": ("Numeric", "Total disbursed on all primary loans", ""),
    "SEC.NO.OF.ACCTS": ("Count", "Loans where customer is co-applicant/guarantor (secondary)", ""),
    "SEC.ACTIVE.ACCTS": ("Count", "Active secondary loans", ""),
    "SEC.OVERDUE.ACCTS": ("Count", "Secondary accounts in default", ""),
    "SEC.CURRENT.BALANCE": ("Numeric", "Principal outstanding on secondary loans", f"{dq['negative_SEC.CURRENT.BALANCE']} negative values."),
    "SEC.SANCTIONED.AMOUNT": ("Numeric", "Total sanctioned on secondary loans", ""),
    "SEC.DISBURSED.AMOUNT": ("Numeric", "Total disbursed on secondary loans", ""),
    "PRIMARY.INSTAL.AMT": ("Numeric", "EMI amount of primary loans", ""),
    "SEC.INSTAL.AMT": ("Numeric", "EMI amount of secondary loans", ""),
    "NEW.ACCTS.IN.LAST.SIX.MONTHS": ("Count", "New loans in the 6 months before disbursal", ""),
    "DELINQUENT.ACCTS.IN.LAST.SIX.MONTHS": ("Count", "Loans defaulted in the last 6 months", ""),
    "AVERAGE.ACCT.AGE": ("Text duration", "Average loan tenure, e.g. '1yrs 11mon'", f"Parse to months ({p['durations']['AVERAGE.ACCT.AGE']['unparsed']} unparseable)."),
    "CREDIT.HISTORY.LENGTH": ("Text duration", "Time since first loan", f"Parse to months ({p['durations']['CREDIT.HISTORY.LENGTH']['unparsed']} unparseable)."),
    "NO.OF_INQUIRIES": ("Count", "Loan enquiries by the customer", ""),
    "loan_default": ("Target", "1 = payment default on the FIRST EMI due date", "Early-default signal — NOT the same as NPA (90+ days overdue)."),
}
missing_cols = set(p["columns"]) - set(DESC)
assert not missing_cols, missing_cols

lines = [
    "# Data Dictionary — Project 01 (L&T Vehicle Loan: First-EMI Default Risk)",
    "",
    "_Auto-generated by `notebooks/02_write_data_dictionary.py` from `data/profile.json`. Do not edit numbers by hand._",
    "",
    "- **Source:** Kaggle `mamtadhaker/lt-vehicle-loan-default-prediction` (L&T Financial Services × Analytics Vidhya FinHack). Licence on Kaggle: *Other (specified in description)* — check before making the repo public.",
    f"- **Train:** `train.csv` — {p['train_shape'][0]:,} rows × {p['train_shape'][1]} columns. **Test:** `test.csv` — {p['test_shape'][0]:,} rows, "
    f"{'has' if p['test_has_target'] else '**no**'} target → evaluate on a held-out part of train.",
    f"- **UniqueID unique:** {p['id_unique']} · **Train/test ID overlap:** {p['id_overlap_train_test']} · **Duplicate rows (excl. ID):** {p['duplicate_rows_excl_id']}",
    f"- **Rows with any missing value:** {p['rows_with_any_missing']:,} ({p['rows_with_any_missing']/n*100:.2f}%) — all in `Employment.Type`.",
    f"- **Target:** default (1) {p['target_counts']['1']:,} ({p['target_pct']['1']}%) · no default (0) {p['target_counts']['0']:,} ({p['target_pct']['0']}%) → imbalanced; headline recall / PR-AUC, not accuracy.",
    f"- **Time window:** train disbursals {dt['train_disbursal_min']} → {dt['train_disbursal_max']} "
    + "— by month: "
    + " · ".join(f"{m}: {c:,} rows, {dt['default_pct_by_month'][m]}% default" for m, c in dt["train_rows_by_month"].items())
    + f". Test = {dt['test_disbursal_min']} → {dt['test_disbursal_max']} (later month → out-of-time).",
    "",
    "| Column | Role | Meaning | Missing | Unique | Notes |",
    "|---|---|---|---|---|---|",
]
for c in p["columns"]:
    role, meaning, note = DESC[c]
    lines.append(f"| `{c}` | {role} | {meaning} | {p['missing'][c]:,} ({p['missing_pct'][c]}%) | {p['nunique'][c]:,} | {note} |")

lines += ["", "## Bureau score description (counts)", ""]
lines += [f"- {k}: {v:,}" for k, v in bu["description_counts"].items()]
lines += ["", "## Category counts (incl. missing)", ""]
for c, d in p["categories"].items():
    lines.append(f"- **{c}:** " + " · ".join(f"{k} = {v:,}" for k, v in d.items()))
lines += ["", "## Numeric summary", "", "| Column | Mean | Median | P95 | P99 | Max | Zeros |", "|---|---|---|---|---|---|---|"]
for c, d in p["numeric"].items():
    lines.append(f"| `{c}` | {d['mean']:,} | {d['50%']:,} | {d['95%']:,} | {d['99%']:,} | {d['max']:,} | {p['zero_counts'][c]:,} |")

(ROOT / "data_dictionary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("wrote data_dictionary.md")
