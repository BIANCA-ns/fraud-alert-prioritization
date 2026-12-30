"""Generate the SYNTHETIC raw extract for the Harborlight Wallet case (fixed seed).

No real company, customer or payment is represented. The matured H1 2026 population is
constructed to contain the case-brief reference figures (20,000 payments, 200 confirmed
frauds, 400 alerts, 150 true positives at score >= 70). Everything else -- score shape, amounts,
fraud mix, drift, data-quality defects -- is an assumption written in this file.

Run:  python src/generate_data.py
"""
from pathlib import Path
import numpy as np
import pandas as pd

SEED = 90909
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
AS_OF = pd.Timestamp("2026-10-28 23:59:59", tz="America/New_York")  # Jun 30 + 120 days
N_MATURE, F_MATURE, ALERTS, TP = 20_000, 200, 400, 150
N_IMMATURE, F_IMMATURE = 10_200, 104
rng = np.random.default_rng(SEED)


def draw_times(n, start, end):
    """Local (ET) timestamps with a daytime peak; returned as tz-aware."""
    days = pd.date_range(start, end, freq="D")
    w = np.where(days.dayofweek >= 5, 1.15, 1.0)
    d = rng.choice(len(days), n, p=w / w.sum())
    hour_w = np.array([2, 1, 1, 1, 1, 2, 3, 5, 6, 7, 7, 8, 9, 8, 7, 7, 8, 9, 10, 10, 9, 7, 5, 3], float)
    h = rng.choice(24, n, p=hour_w / hour_w.sum())
    naive = days[d] + pd.to_timedelta(h * 3600 + rng.integers(0, 3600, n), unit="s")
    return naive.tz_localize("America/New_York", ambiguous=True, nonexistent="shift_forward")


def population(n, n_fraud, start, end):
    ts = draw_times(n, start, end)
    fraud = np.zeros(n, int)
    fraud[rng.choice(n, n_fraud, replace=False)] = 1
    late = np.asarray(ts.month >= 5)
    # Two assumed fraud types. "takeover" uses the customer's own long-known device and home
    # country, takes larger amounts, and becomes more common from May (planted drift).
    takeover = (fraud == 1) & (rng.random(n) < np.where(late, 0.45, 0.15))
    stolen = (fraud == 1) & ~takeover
    device = np.round(rng.gamma(1.1, 330, n)).astype(int)
    device = np.where(stolen, np.round(rng.gamma(0.7, 45, n)), device).astype(int)
    match = (rng.random(n) < np.where(stolen, 0.55, 0.965)).astype(int)
    amount = np.where(fraud == 1, rng.lognormal(5.15, 0.85, n), rng.lognormal(3.65, 0.95, n))
    probe = stolen & (rng.random(n) < 0.15)          # small "card-testing" payments
    amount = np.where(probe, rng.uniform(1, 20, n), amount)
    amount = np.where(takeover, amount * 1.7, amount).clip(1, 4500).round(2)
    night = np.asarray((ts.hour < 6) | (ts.hour == 23))
    z = 1.0 * (device < 30) + 1.3 * (match == 0) + 0.35 * night + rng.normal(0, 1, n)
    z = z - 0.55 * takeover
    return pd.DataFrame(dict(ts=ts, amount=amount, device_age_days=device, country_match=match,
                             fraud=fraud, z=z))


mature = population(N_MATURE, F_MATURE, "2026-01-01", "2026-06-30")
recent = population(N_IMMATURE, F_IMMATURE, "2026-07-01", "2026-09-30")

# Fix the cut so exactly 250 legitimate payments sit above it, then shift the fraud
# distribution by one constant so exactly 150 frauds do. Ranking stays natural.
legit = np.sort(mature.loc[mature.fraud == 0, "z"])[::-1]
cut = (legit[ALERTS - TP - 1] + legit[ALERTS - TP]) / 2
fr = np.sort(mature.loc[mature.fraud == 1, "z"])[::-1]
shift = cut - (fr[TP - 1] + fr[TP]) / 2
df = pd.concat([mature, recent], ignore_index=True)
latent = df.z + shift * df.fraud - cut
df["score"] = np.floor(100 / (1 + np.exp(-(0.95 * latent + np.log(0.7 / 0.3))))).astype(int)

n = len(df)
df["transaction_id"] = [f"T{i:07d}" for i in rng.choice(np.arange(1_000_000, 9_999_999), n, replace=False)]
df["customer_id"] = [f"C{i:06d}" for i in rng.integers(100_000, 118_000, n)]
df["decision"] = np.where(df.score >= 70, "ALERT", "PASS")

# Outcomes: every fraud is confirmed through a dispute 3-118 days after the payment.
lag = np.maximum(rng.lognormal(3.55, 0.65, n), 3).round().astype(int)
lag = np.where(lag > 118, np.random.default_rng(SEED + 2).integers(60, 119, n), lag)  # no pile-up at the limit
cb = (df.ts.dt.normalize() + pd.to_timedelta(lag, unit="D"))
nonfraud_dispute = (df.fraud == 0) & (rng.random(n) < 0.004)   # chargeback is not proof of fraud
known = cb <= AS_OF
out = pd.DataFrame({"transaction_id": df.transaction_id})
out["confirmed_fraud"] = np.where((df.fraud == 1) & known, 1, 0)
recovered = np.where(rng.random(n) < 0.15, rng.uniform(0.2, 0.8, n), 0)
out["loss_amount"] = np.where(out.confirmed_fraud == 1, (df.amount * (1 - recovered)).round(2), 0.0)
has_cb = ((df.fraud == 1) | nonfraud_dispute) & known
out["chargeback_date"] = cb.dt.strftime("%Y-%m-%d").where(has_cb, "")

# --- Raw-extract defects --------------------------------------------------------------
tx = df[["transaction_id", "customer_id", "ts", "amount", "device_age_days", "country_match",
         "score", "decision"]].copy()
tx["timestamp"] = tx.ts.dt.tz_convert("UTC").dt.strftime("%Y-%m-%dT%H:%M:%SZ")
tx["amount"] = tx.amount.map(lambda v: f"{v:.2f}")
m = rng.random(n) < 0.02
tx.loc[m, "amount"] = tx.loc[m, "amount"].astype(float).map(lambda v: f"${v:,.2f}")
tx["device_age_days"] = tx.device_age_days.astype(int)
tx.loc[rng.random(n) < 0.008, "device_age_days"] = -1
tx["country_match"] = tx.country_match.astype(str)
tx.loc[rng.random(n) < 0.015, "country_match"] = ""
m = rng.random(n) < 0.03
tx.loc[m, "decision"] = tx.loc[m, "decision"].str.lower()
tx = tx[["transaction_id", "customer_id", "timestamp", "amount", "device_age_days",
         "country_match", "score", "decision"]]

test = tx.sample(60, random_state=SEED).copy()          # internal QA traffic
test["transaction_id"] = [f"T00{i:05d}" for i in range(1, 61)]
test["customer_id"] = [f"QA-TEST-{i % 4 + 1}" for i in range(60)]
test["score"] = 99
test["decision"] = "ALERT"
dups = tx.sample(140, random_state=SEED + 1)             # replayed events
tx = pd.concat([tx, test, dups]).sample(frac=1, random_state=SEED)
orphans = pd.DataFrame({"transaction_id": [f"X{i:07d}" for i in range(25)], "confirmed_fraud": 0,
                        "loss_amount": 0.0, "chargeback_date": ""})
test_out = orphans.iloc[[0]].loc[[0] * 60].assign(transaction_id=test.transaction_id.values)
out = pd.concat([out, test_out, orphans, out.sample(35, random_state=SEED)]).sample(frac=1, random_state=SEED)

RAW.mkdir(parents=True, exist_ok=True)
tx.to_csv(RAW / "transactions.csv", index=False, lineterminator="\n")
out.to_csv(RAW / "outcomes.csv", index=False, lineterminator="\n")
print(f"transactions.csv {len(tx):,} rows | outcomes.csv {len(out):,} rows")
