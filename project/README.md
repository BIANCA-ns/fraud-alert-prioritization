# Prioritizing suspicious payment alerts

**Python | fraud risk | threshold and queue design**

Harborlight Wallet is a fictional US digital wallet. Its scoring system flags more payments than analysts can comfortably review. This project tests the current alert rule, prices its errors, and recommends where to set the threshold and which alerts to review first.

> **All payment data here is synthetic.** It comes from [`src/generate_data.py`](src/generate_data.py) with a fixed seed. No real customer, company or payment appears.

![What gets through: every fraud by risk score, sized by dollars lost](figures/dashboard-1-what-gets-through.png)

## The answer

**Keep the threshold at 70 for now, and pilot a queue ordered by expected loss.**

- **The rule catches 75% of frauds but only 70% of fraud dollars.** Of 50 missed frauds, the 19 worth $250 or more account for 76% of the missed loss.
- **Accuracy is the wrong scorecard.** The rule is 98.5% accurate. A rule that never alerts would be 99.0% accurate and catch nothing.
- **Threshold 74 is cheapest on paper, but only 1.1% cheaper than 70.** It also misses 7 more frauds. Any threshold from 69 to 80 costs within 5% of the minimum.
- **Weekends are tight.** Threshold 70 implies about 132 alerts a day on weekends, against an assumed capacity of 135.
- **Ordering by expected loss cut modeled cost by 15%** on later payments the method had not seen (95% interval: $432 to $2,697 saved on a base of $8,785). The catch: legitimate payments of $250 or more were flagged twice as often, 7.6% against 3.8%.

One-page summary: [Markdown](reports/executive_summary.md) or [PDF](reports/executive_summary.pdf). Safeguards: [risk note](reports/risk_and_limitations.md).

## Explore it

Open [`../web/index.html`](../web/index.html) in a browser. It is one self-contained file with three pages. Red marks only the fraud that gets through.

1. **What gets through.** Drag the alert line and watch which frauds are caught or missed.
2. **Where to draw the line.** See the cost at every threshold, and change what a false alert costs.
3. **Who to check first.** Switch between ranking by score and ranking by score and amount.

| Where to draw the line | Who to check first |
|---|---|
| ![Cost at every threshold](figures/dashboard-2-where-to-draw-the-line.png) | ![Alert boundary for both queue rules](figures/dashboard-3-who-to-check-first.png) |

## Scope and definitions

One row is one payment. The evaluation covers 20,000 payments from January 1 to June 30, 2026 (Eastern Time), with outcomes as of October 28, 2026.

| Term | Definition |
|---|---|
| Positive | Confirmed fraud. A dispute alone does not count: 70 of 270 disputes were not fraud. |
| Alert | Score at or above the threshold |
| Precision | TP / (TP + FP): share of alerts that are fraud |
| Recall | TP / (TP + FN): share of frauds alerted |
| False-positive rate | FP / (FP + TN): share of legitimate payments alerted |
| Dollar recall | Fraud loss on alerted payments / all fraud loss |
| Expected loss | P(fraud given score) x (amount + $25) |
| Matured | At least 120 days old, so disputes have had time to arrive |

Result at threshold 70:

| | Alerted | Not alerted |
|---|---:|---:|
| **Confirmed fraud** | 150 | 50 |
| **Legitimate** | 250 | 19,550 |

Precision 37.5%, recall 75.0%, false-positive rate 1.26%, accuracy 98.5%.

## Assumptions

The case brief supplies the population, the confusion matrix at one threshold and the field list. Everything below was added.

| Assumption | Value | Basis |
|---|---:|---|
| Review cost per alert | $8.21 | 8 minutes (assumed) at a $43.10 [BLS mean hourly wage](https://www.bls.gov/OES/current/oes132099.htm) for Financial Specialists, All Other (May 2023), divided by the 70.0% [wage share of compensation](https://www.bls.gov/opub/ted/2026/compensation-costs-for-private-industry-workers-averaged-46-89-per-hour-worked-in-june-2026.htm) (June 2026) |
| Cost of a false alert | $15 | Placeholder for friction, support and churn. Tested from $5 to $100. |
| Handling cost per missed fraud | $25 | Placeholder |
| Alerted fraud the reviewer stops | 90% | Placeholder. Tested at 70% and 100%. |
| Sampling rate | 1 in 50 | Turns the file into about 5,500 payments a day |
| Review capacity | 135 a day | Placeholder |
| Label maturity | 120 days | Typical [Visa and Mastercard dispute window](https://docs.adyen.com/risk-management/understanding-disputes/dispute-timeframes) |
| Shadow mode | Yes | The rule logged decisions but held nothing, so all outcomes are observed |

**The false-alert cost matters most.** At $15 the best threshold is 74. At $60 it is 84, and staying at 70 would cost 27% more than necessary. Full table: [`outputs/cost_sensitivity.csv`](outputs/cost_sensitivity.csv).

## Method

1. **Clean.** Remove 140 replayed rows and 60 internal test payments, parse mixed amount formats, convert UTC to Eastern Time, and mark unknown device age and country match as unknown.
2. **Mature the labels.** Exclude 10,200 payments from July to September. Only 78% of frauds are known 60 days after payment.
3. **Compare thresholds** 50 to 95 on error counts, dollars, cost and staffing.
4. **Test forward in time.** Choose on January to April, test on May and June. Average precision was 0.58, against a mean of 0.69 across 200 random splits. No random split scored that low, so a random split would have hidden the decline.
5. **Compare queue rules** with the same training alert count, frozen before the test period.

## Validation

[`src/validate.py`](src/validate.py) recounts the results from the raw CSVs using only the Python standard library, with none of the project's own functions. All 32 checks pass, including every reference figure in the brief. See the [validation report](outputs/validation_report.md).

## Reproduce

Needs Python 3.12 or later.

```bash
pip install -r requirements.txt
bash run_all.sh
```

## Files

| Path | Content |
|---|---|
| `notebooks/fraud_alert_analysis.ipynb` | Full analysis with outputs |
| `src/` | Data generator, metric functions, dashboard template and builder, validation. The IBM Plex Sans font is included under its own license. |
| `data/` | Raw and cleaned synthetic data, with a [data dictionary](data/README.md) |
| `outputs/` | Result tables |
| `figures/` | Charts and dashboard images |
| `reports/` | One-page summary and risk note |
