# Risk note: safeguards and limitations

## Safeguards before go-live

| Risk | Safeguard |
|---|---|
| A score is treated as proof | A trained person reviews every alert before a payment is declined or an account restricted. Record the reason for the decision, not only the score. |
| Legitimate customers are held | Set a maximum hold time, notify the customer, and offer a quick way to verify and appeal. Track holds later found to be wrong. |
| Uneven impact on customers | At threshold 70, 11.4% of legitimate payments with a country mismatch are alerted, against 0.9% with a match. Travelers and immigrants may be over-represented. Have compliance and legal review this before launch, and monitor it monthly. |
| Personal data exposure | Use pseudonymous ids in analysis. Keep names, card numbers and addresses out of extracts. The dashboard file holds scores, amounts and outcomes for single payments, with no ids or dates. With real data, use aggregates or restrict access to it. |
| Excess access | Grant role-based access, log every case view, and set a retention limit. Keep threshold settings internal because publishing them helps fraudsters. |
| Unreviewed rule changes | Require two-person approval, keep a version history, and have a rollback plan. |

US consumer rules still apply whatever the model says. For example, [Regulation E, section 1005.6](https://www.consumerfinance.gov/rules-policy/regulations/1005/6/) limits consumer liability for unauthorized electronic transfers. This note is not legal advice.

## Limitations

- **Synthetic data.** The confusion matrix at 70 was fixed by the case brief. Score shape, amounts, segment gaps and the May shift were designed in the generator, so finding them shows that the method works, not that real wallets behave this way.
- **High fraud rate.** Fraud is 1% of payments here by design. At a lower rate, the same recall and false-positive rate would give lower precision.
- **Assumed costs.** The conclusion is most sensitive to the cost of a false alert.
- **Small samples.** 200 frauds overall (95% interval for recall at 70: 69% to 81%), 63 in the test period, and 13 under $25.
- **The threshold minimum was found on the same data it is reported on.** Chosen on January to April alone, the result was also 74. On May and June, 70 was cheaper than 74 ($8,785 against $9,110).
- **Shadow mode ends at launch.** Once payments are held, the outcome of a held payment is partly unknown. Let a small random sample of lower-risk alerts through, with a loss cap, to keep measuring fairly.
- **Capacity uses averages.** Daily peaks and federal holidays need real volume data.

## Monitor after launch

Review weekly: alerts per day, backlog, review time and confirmed-fraud share of reviewed alerts. Review monthly, on matured payments only: recall, dollar recall, false-positive rate by payment value and country match, and average precision against the 0.58 forward-test baseline.
