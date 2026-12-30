# Payment alert prioritization: one-page summary

*Harborlight Wallet (fictional). Synthetic data: 20,000 matured payments, January to June 2026. For the Head of Fraud Operations.*

**Recommendation: keep the alert threshold at 70, and pilot a review queue ordered by expected loss.**

## Findings

| Threshold | Alerts | Frauds caught | False alerts | Precision | Alerts/day | Modeled cost |
|---:|---:|---:|---:|---:|---:|---:|
| 60 | 810 | 168 of 200 | 642 | 20.7% | 224 | $32,795 |
| **70 (current)** | **400** | **150 of 200** | **250** | **37.5%** | **110** | **$27,658** |
| 74 (lowest cost) | 291 | 143 of 200 | 148 | 49.1% | 80 | $27,344 |
| 80 | 184 | 127 of 200 | 57 | 69.0% | 51 | $28,535 |

1. **A quarter of frauds get through, and they are the expensive ones.** Payments of $250 or more make up 76% of the missed loss.
2. **Threshold 70 is a reasonable setting.** Moving to 74 saves 1.1% in modeled cost and misses 7 more frauds. Moving to 60 exceeds the assumed capacity of 135 reviews a day.
3. **Accuracy hides the problem.** The rule is 98.5% accurate. Never alerting would be 99.0% accurate.
4. **Performance weakened.** Recall fell from 77% in January to April to 71% in May and June, and precision from 41% to 32%.
5. **Queue order helps.** Tested on May and June, ordering by expected loss cut modeled cost 15% with 22 fewer alerts. It also flagged 7.6% of legitimate payments of $250 or more, up from 3.8%.

## What to do next

1. **Measure the cost of a false alert** through support contacts and account closures after a hold. At $60 instead of the assumed $15, the best threshold moves to 84.
2. **Run a four-week pilot** of expected-loss ordering on a random half of alerts. Stop it if holds on legitimate high-value payments exceed a limit agreed in advance.
3. **Add weekend cover.** Average weekend volume is about 132 alerts a day, almost all of the assumed capacity.
4. **Review thresholds monthly**, using only payments at least 120 days old.

## Limits

The data is synthetic, so these results demonstrate a method and are not evidence about real fraud. Cost and capacity inputs are assumptions. The May and June test contains only 63 frauds, so its estimates are uncertain. A score is a reason for human review, not proof of fraud.
