"""Re-run Project 01 end to end, in order, and finish with the number check.

Usage (from the ba-portfolio folder, after `pip install -r requirements.txt`):
    python tools/fetch_datasets.py --project 1          # raw data, once (not in git)
    python 01-vehicle-loan-early-default/run_all.py      # everything below

Notebooks are executed into a temporary folder, so the committed notebooks are not rewritten;
their result files (data/*.json, report/figures, data/clean) are rewritten in place.
The Power BI dashboard is not rebuilt here: Power BI Desktop must be closed and the report
re-installed with powerbi/build_report.py --install (see powerbi/DASHBOARD_SPEC.md).
"""
import subprocess
import sys
import tempfile
import time
from pathlib import Path

P = Path(__file__).resolve().parent
ROOT = P.parent
PY = sys.executable

STEPS = [
    ("Data profile", ["notebooks/01_data_profile.py"]),
    ("Data dictionary", ["notebooks/02_write_data_dictionary.py"]),
    ("EDA + cleaning", ["notebooks/03_eda.ipynb"]),
    ("Baselines + logistic", ["notebooks/04_baseline.ipynb"]),
    ("Tuning: logistic + XGBoost", ["notebooks/05_model_tuning.ipynb"]),
    ("Business impact (₹)", ["notebooks/06_business_impact.ipynb"]),
    ("Power BI tables + expected values", ["notebooks/07_export_powerbi.py"]),
    ("Pilot power + champion ₹ tables", ["notebooks/08_pilot_power.py"]),
    ("Reason codes + fairness + calibration", ["notebooks/09_reason_codes_fairness.py"]),
    ("Trust section in README / impact.md", ["report/write_trust_section.py"]),
    ("PDF report", ["report/build_pdf.py"]),
    ("Number check (README + golden tests)", ["report/check_readme.py"]),
]


def run(path, tmp):
    f = P / path
    if f.suffix == ".ipynb":
        cmd = [PY, "-m", "jupyter", "nbconvert", "--to", "notebook", "--execute", str(f),
               "--output-dir", tmp, "--ExecutePreprocessor.timeout=-1"]
        cwd = f.parent
    else:
        cmd, cwd = [PY, str(f)], ROOT
    return subprocess.run(cmd, cwd=cwd).returncode


if not (P / "data" / "raw" / "train.csv").exists():
    sys.exit("data/raw/train.csv missing: run  python tools/fetch_datasets.py --project 1  first")

with tempfile.TemporaryDirectory() as tmp:
    t0 = time.time()
    for i, (name, (path,)) in enumerate(STEPS, 1):
        t = time.time()
        print(f"\n[{i}/{len(STEPS)}] {name}  ({path})", flush=True)
        if run(path, tmp) != 0:
            sys.exit(f"FAILED at step {i}: {path}")
        print(f"    done in {time.time() - t:.0f}s", flush=True)
print(f"\nAll {len(STEPS)} steps passed in {(time.time() - t0) / 60:.1f} min.")
