"""Auto-download every project's Kaggle dataset into <project>/data/raw/.

No Kaggle token needed: uses Kaggle's public download endpoint via curl.

Usage (from ba-portfolio folder):
    .venv\\Scripts\\python.exe tools\\fetch_datasets.py              # all non-heavy datasets
    .venv\\Scripts\\python.exe tools\\fetch_datasets.py --project 4  # one project (heavy ones too)
    .venv\\Scripts\\python.exe tools\\fetch_datasets.py --all        # everything, incl. heavy
    .venv\\Scripts\\python.exe tools\\fetch_datasets.py --check      # just show what's downloaded

Already-downloaded projects are skipped (a SOURCE.md in data/raw marks them done).
Each download goes to an empty temp folder first, is checked to be a real zip, and only
plain file names are extracted (no paths like ../), then a SOURCE.md records ref, licence,
file sizes and SHA-256 so every number later can be traced back to the exact file.
"""
import argparse, datetime, hashlib, json, shutil, subprocess, sys, tempfile, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = json.loads((ROOT / "datasets.json").read_text(encoding="utf-8"))["projects"]
UA = "Mozilla/5.0"
sys.stdout.reconfigure(encoding="utf-8")


def curl(args, out=None):
    cmd = ["curl", "-s", "-L", "--fail", "-A", UA] + args + (["-o", str(out)] if out else [])
    r = subprocess.run(cmd, capture_output=True, check=True).stdout
    return r if out else r.decode("utf-8", "replace")


def licence(ref):
    try:
        return json.loads(curl([f"https://www.kaggle.com/api/v1/datasets/view/{ref}"])).get("licenseName") or "Unknown"
    except Exception:
        return "Unknown (check Kaggle page)"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(p):
    raw = ROOT / p["folder"] / "data" / "raw"
    marker = raw / "SOURCE.md"
    if p["kaggle"] is None:
        return "skip (simulated data)"
    if marker.exists():
        return "already downloaded"
    raw.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        z = Path(tmp) / "data.zip"
        curl([f"https://www.kaggle.com/api/v1/datasets/download/{p['kaggle']}"], out=z)
        if not zipfile.is_zipfile(z):
            raise RuntimeError("download was not a zip (dataset may need login)")
        rows = []
        with zipfile.ZipFile(z) as zf:
            for info in zf.infolist():
                if info.is_dir():
                    continue
                name = Path(info.filename).name  # flatten; never trust paths inside the zip
                if not name or name.startswith("."):
                    continue
                dest = raw / name
                with zf.open(info) as src, open(dest, "wb") as dst:
                    shutil.copyfileobj(src, dst)
                rows.append((name, dest.stat().st_size, sha(dest)))
    lic = licence(p["kaggle"])
    lines = [f"# Source — Project {p['n']:02d}", "",
             f"- **Kaggle:** https://www.kaggle.com/datasets/{p['kaggle']}",
             f"- **Licence (as listed on Kaggle):** {lic}",
             f"- **Downloaded:** {datetime.date.today().isoformat()} by `tools/fetch_datasets.py`"]
    if p.get("swap_note"):
        lines.append(f"- **Note:** {p['swap_note']}")
    lines += ["", "| File | Bytes | SHA-256 |", "|---|---|---|"]
    lines += [f"| `{n}` | {s:,} | `{h[:16]}…` |" for n, s, h in rows]
    marker.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return f"OK — {len(rows)} files, {sum(r[1] for r in rows)/1e6:.1f} MB, licence: {lic}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", type=int)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    for p in MANIFEST:
        if a.project and p["n"] != a.project:
            continue
        tag = f"#{p['n']:02d} {p['folder']}"
        done = (ROOT / p["folder"] / "data" / "raw" / "SOURCE.md").exists()
        if a.check:
            print(f"{tag}: {'downloaded' if done else ('heavy — on demand' if p.get('heavy') else 'pending')}")
            continue
        if p.get("heavy") and not (a.all or a.project) and not done:
            print(f"{tag}: heavy — run with --project {p['n']} when you start it")
            continue
        try:
            print(f"{tag}: {fetch(p)}", flush=True)
        except Exception as e:
            print(f"{tag}: FAILED — {e}", flush=True)


if __name__ == "__main__":
    main()
