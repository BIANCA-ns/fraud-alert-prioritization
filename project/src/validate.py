"""Independent check: recompute the headline figures from the raw CSVs with the standard
library only (no pandas, none of the project's own functions) and compare with the brief's
reference figures and with the exported results. Exits non-zero on any mismatch.
"""
import csv, json, sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
ET, AS_OF = ZoneInfo("America/New_York"), date(2026, 10, 28)
rows = {}
for r in csv.DictReader(open(ROOT / "data/raw/transactions.csv")):
    if not r["customer_id"].startswith("QA-TEST"):
        rows[r["transaction_id"]] = r
label = {r["transaction_id"]: r for r in csv.DictReader(open(ROOT / "data/raw/outcomes.csv"))}

mature = []
for tid, r in rows.items():
    d = datetime.strptime(r["timestamp"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).astimezone(ET).date()
    if d + timedelta(days=120) <= AS_OF:
        o = label[tid]
        amount = float(r["amount"].replace("$", "").replace(",", ""))
        mature.append((int(r["score"]), int(o["confirmed_fraud"]), float(o["loss_amount"]), r["decision"].upper(), amount, d))


def matrix(threshold):
    tp = sum(s >= threshold and f == 1 for s, f, *_ in mature)
    fp = sum(s >= threshold and f == 0 for s, f, *_ in mature)
    fn = sum(s < threshold and f == 1 for s, f, *_ in mature)
    return tp, fp, fn, len(mature) - tp - fp - fn


def cost(threshold):
    total = 0.0
    for s, f, loss, *_ in mature:
        exposure = loss + 25 * f
        total += 0.10 * exposure + 8.21 + 15 * (1 - f) if s >= threshold else exposure
    return total


tp, fp, fn, tn = matrix(70)
sweep = {int(r["threshold"]): r for r in csv.DictReader(open(ROOT / "outputs/threshold_tradeoff.csv"))}
dash = json.load(open(ROOT / "outputs/dashboard_data.json"))
checks = [
    ("Matured payments", len(mature), 20_000),
    ("Confirmed frauds", tp + fn, 200),
    ("Alerts at 70", tp + fp, 400),
    ("True positives", tp, 150), ("False positives", fp, 250),
    ("False negatives", fn, 50), ("True negatives", tn, 19_550),
    ("Precision %", round(100 * tp / (tp + fp), 1), 37.5),
    ("Recall %", round(100 * tp / (tp + fn), 1), 75.0),
    ("False-positive rate %", round(100 * fp / (fp + tn), 2), 1.26),
    ("Accuracy %", round(100 * (tp + tn) / len(mature), 1), 98.5),
    ("Stored ALERT decisions", sum(m[3] == "ALERT" for m in mature), 400),
    ("Loss never exceeds amount", sum(m[2] > m[4] for m in mature), 0),
    ("Loss on legitimate payments", sum(m[2] for m in mature if not m[1]), 0),
    ("Dashboard payments", dash["n"], len(mature)),
    ("Dashboard frauds", len(dash["frauds"]), 200),
    ("Dashboard loss $", round(sum(f[1] for f in dash["frauds"]), 2), round(sum(m[2] for m in mature), 2)),
    ("Dashboard false alerts, 50 to 95", dash["fp"], [matrix(t)[1] for t in range(50, 96)]),
    ("Dashboard May-Jun frauds", sum(h[2] for h in dash["hold"]), sum(m[1] for m in mature if m[5] >= date(2026, 5, 1))),
    ("Dashboard May-Jun alerts by score", sum(h[3] for h in dash["hold"]), sum(m[0] >= 70 for m in mature if m[5] >= date(2026, 5, 1))),
]
for t in (50, 60, 70, 74, 80, 95):
    a = matrix(t)
    checks.append((f"Notebook TP/FP/FN/TN at {t}", a, tuple(int(sweep[t][k]) for k in ("TP", "FP", "FN", "TN"))))
    checks.append((f"Notebook cost at {t}", round(cost(t), 1), round(float(sweep[t]["total_cost"]), 1)))

failed = 0
lines = ["| Check | Independent result | Expected | Status |", "|---|---:|---:|---|"]
for name, got, want in checks:
    ok = got == want or (isinstance(got, float) and abs(got - want) < 0.11 and "cost" in name)
    failed += not ok
    if isinstance(got, list):
        got, want = f"{len(got)} values", f"{len(want)} values"
    lines.append(f"| {name} | {got} | {want} | {'PASS' if ok else 'FAIL'} |")
text = "\n".join(lines) + f"\n\n{len(checks) - failed} of {len(checks)} checks passed.\n"
(ROOT / "outputs/validation_report.md").write_text("# Independent validation\n\nStandard-library recount from the raw CSVs, compared with the case reference figures and the notebook exports.\n\n" + text)
print(text)
sys.exit(bool(failed))
