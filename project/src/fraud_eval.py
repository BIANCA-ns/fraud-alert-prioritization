"""Reusable cleaning, metric and cost functions for the alert-threshold evaluation."""
from dataclasses import dataclass, replace
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TZ = "America/New_York"
AS_OF = pd.Timestamp("2026-10-28")
MATURITY_DAYS = 120
SAMPLE_RATE = 1 / 50           # assumption: file is a 1-in-50 random sample of payments
DAILY_REVIEW_CAPACITY = 135    # assumption: reviews/day the team can finish
BANDS = [0, 25, 100, 250, np.inf]
BAND_LABELS = ["Under $25", "$25-$99", "$100-$249", "$250+"]


@dataclass(frozen=True)
class Costs:
    """US dollars. Every value is an assumption; see README for the basis."""
    review: float = 8.21          # 8 min x $43.10 BLS mean wage / 0.70 wage share of compensation
    false_positive: float = 15.0  # friction, support contact and churn from a wrongful hold
    dispute: float = 25.0         # handling cost added to each fraud that gets through
    catch_rate: float = 0.90      # share of alerted fraud the reviewer actually stops


def load_clean():
    """Return (all clean payments, matured payments, row-count waterfall)."""
    tx = pd.read_csv(ROOT / "data/raw/transactions.csv", dtype=str, keep_default_na=False)
    oc = pd.read_csv(ROOT / "data/raw/outcomes.csv", dtype=str, keep_default_na=False)
    steps = [("Raw transaction rows", len(tx))]
    tx = tx.drop_duplicates()
    assert tx.transaction_id.is_unique, "conflicting duplicate transaction ids"
    steps.append(("After removing replayed duplicates", len(tx)))
    tx = tx[~tx.customer_id.str.startswith("QA-TEST")]
    steps.append(("After removing internal QA traffic", len(tx)))

    tx["ts"] = pd.to_datetime(tx.timestamp, utc=True).dt.tz_convert(TZ)  # report in Eastern Time
    tx["amount"] = tx.amount.str.replace(r"[$,]", "", regex=True).astype(float)
    tx["score"] = tx.score.astype(int)
    tx["device_age_days"] = pd.to_numeric(tx.device_age_days).replace(-1, np.nan)
    tx["country_match"] = pd.to_numeric(tx.country_match, errors="coerce")
    tx["decision"] = tx.decision.str.upper()

    oc = oc.drop_duplicates()
    assert oc.transaction_id.is_unique, "conflicting duplicate outcomes"
    oc = oc.astype({"confirmed_fraud": int, "loss_amount": float})
    df = tx.merge(oc, on="transaction_id", how="left", validate="one_to_one")
    assert df.confirmed_fraud.notna().all(), "payment without an outcome row"
    df["confirmed_fraud"] = df.confirmed_fraud.astype(int)
    df["chargeback_date"] = pd.to_datetime(df.chargeback_date, errors="coerce")
    df["date"] = df.ts.dt.tz_localize(None).dt.normalize()
    df["month"] = df.date.dt.strftime("%Y-%m")
    df["band"] = pd.cut(df.amount, BANDS, right=False, labels=BAND_LABELS)
    df = df.sort_values(["ts", "transaction_id"], ignore_index=True)
    mature = df[df.date + pd.Timedelta(days=MATURITY_DAYS) <= AS_OF].reset_index(drop=True)
    steps.append(("After keeping only matured outcomes (120+ days)", len(mature)))
    return df, mature, pd.DataFrame(steps, columns=["step", "rows"])


def confusion(df, flag):
    f, y = np.asarray(flag, bool), df.confirmed_fraud.to_numpy() == 1
    return dict(TP=int((f & y).sum()), FP=int((f & ~y).sum()),
                FN=int((~f & y).sum()), TN=int((~f & ~y).sum()))


def evaluate(df, flag, costs=Costs()):
    """Confusion matrix, rates and modeled cost of one alerting policy."""
    f = np.asarray(flag, bool)
    c = confusion(df, f)
    n, fraud, alerts = len(df), c["TP"] + c["FN"], c["TP"] + c["FP"]
    loss = df.loss_amount.to_numpy()
    y = df.confirmed_fraud.to_numpy()
    exposure = loss + costs.dispute * y
    missed = exposure[~f].sum()
    slipped = (1 - costs.catch_rate) * exposure[f].sum()
    review, friction = costs.review * alerts, costs.false_positive * c["FP"]
    days = df.date.nunique()
    return {**c, "alerts": alerts,
            "precision": c["TP"] / alerts if alerts else np.nan,
            "recall": c["TP"] / fraud,
            "fpr": c["FP"] / (n - fraud),
            "accuracy": (c["TP"] + c["TN"]) / n,
            "dollar_recall": loss[f].sum() / loss.sum(),
            "missed_loss": loss[~f].sum(),
            "alerts_per_day_full_volume": alerts / SAMPLE_RATE / days,
            "cost_missed_fraud": missed, "cost_fraud_past_review": slipped,
            "cost_review": review, "cost_false_positive": friction,
            "total_cost": missed + slipped + review + friction}


def sweep(df, thresholds, costs=Costs()):
    return pd.DataFrame([{"threshold": t, **evaluate(df, df.score >= t, costs)} for t in thresholds])


def best_threshold(df, thresholds, costs=Costs(), capacity=None):
    """Cheapest threshold; with capacity, only among those the team can staff."""
    s = sweep(df, thresholds, costs)
    if capacity:
        s = s[s.alerts_per_day_full_volume <= capacity]
    return int(s.loc[s.total_cost.idxmin(), "threshold"])


def top_k(values, k):
    """Flag the k highest values; stable tie-break on row order (time)."""
    flag = np.zeros(len(values), bool)
    flag[np.argsort(-np.asarray(values), kind="stable")[:k]] = True
    return flag


def bootstrap(df, flags, stat, n=2000, seed=7):
    """95% percentile interval; stat receives resampled row positions."""
    rng = np.random.default_rng(seed)
    v = [stat(rng.integers(0, len(df), len(df))) for _ in range(n)]
    return np.nanpercentile(v, [2.5, 97.5])
