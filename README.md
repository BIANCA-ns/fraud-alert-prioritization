# Which payment alerts deserve a human look first?

A fraud alert threshold and review queue analysis for **Harborlight Wallet**, a fictional US digital wallet. Built with **Python** (pandas, scikit-learn, matplotlib). All payment data is synthetic; the review cost uses US Bureau of Labor Statistics wage figures.

**[Open the interactive dashboard](https://bianca-ns.github.io/fraud-alert-prioritization/web/)** (runs in the browser, nothing to install)

[![What gets through: every confirmed fraud placed by risk score and sized by dollars lost, with the missed ones in red](project/figures/dashboard-1-what-gets-through.png)](https://bianca-ns.github.io/fraud-alert-prioritization/web/)

*Each mark is one confirmed fraud. Red marks only the fraud that gets through.*

**Question.** The scoring system flags more payments than analysts can comfortably review. At what risk score should a payment go to a person, and which alerts should be reviewed first?

**Answer.** The current rule, a score of 70 or more, catches 150 of 200 frauds but only 70% of the dollars lost. Of the 50 it misses, 19 are payments of $250 or more, and they account for 76% of the missed loss. A threshold of 74 is the cheapest on paper, but it saves only 1.1% and misses 7 more frauds.

**Recommendation.** Keep the threshold at 70 and pilot a queue ordered by expected loss, which weighs the size of a payment as well as its score. On later payments the method had not seen, it cut modeled cost by 15%. The catch: it flagged legitimate payments of $250 or more twice as often, 7.6% against 3.8%, so the pilot needs a limit on those holds.

## Where to look

| If you have | Open |
|---|---|
| 1 minute | [One-page summary (PDF)](project/reports/executive_summary.pdf) |
| 5 minutes | [Full write-up: scope, metric definitions, method, assumptions](project/README.md) |
| 10 minutes | [Risk note: safeguards and limitations](project/reports/risk_and_limitations.md) |
| Time for the code | [Notebook with outputs](project/notebooks/fraud_alert_analysis.ipynb) and [metric functions](project/src/fraud_eval.py) |

## Can the numbers be trusted?

- All 32 checks pass in a [separate recount](project/outputs/validation_report.md) from the raw files that uses none of the project's own functions.
- The queue rule was set on January to April and tested on May and June, so it was not graded on data it had already seen.
- Accuracy is not used to judge the rule. It is 98.5% accurate, but a rule that never alerts would be 99.0% accurate and catch nothing.
- The result depends most on the cost of a false alert, assumed to be $15. At $60, the best threshold moves from 74 to 84.

The May and June test has only 63 frauds, so the 15% is uncertain (95% interval: $432 to $2,697 saved on a base of $8,785). A score is a reason for human review, not proof of fraud.

## Folders

- `project/` has the analysis: Python, notebook, data, summary, risk note and figures.
- `web/` has the source of the [interactive dashboard](https://bianca-ns.github.io/fraud-alert-prioritization/web/), a single HTML file.

To rebuild everything, run the commands in [Reproduce](project/README.md#reproduce) from inside `project/`.
