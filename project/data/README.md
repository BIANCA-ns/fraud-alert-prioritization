# Data dictionary (synthetic)

**`raw/transactions.csv`**: 30,400 rows, one per payment event, including deliberate defects.

| Field | Meaning | Defects to handle |
|---|---|---|
| transaction_id | Payment key | 140 replayed duplicate rows |
| customer_id | Random pseudonymous id | 60 internal rows start with `QA-TEST` |
| timestamp | Payment time in UTC | Convert to Eastern Time before assigning dates |
| amount | US dollars | About 2% stored like `$1,234.50` |
| device_age_days | Days since the device was first seen | `-1` means unknown |
| country_match | 1 if device and account country match, else 0 | Blank means unknown |
| score | Risk score, 0 to 100 | None |
| decision | `ALERT` if score is at least 70, else `PASS` | Mixed case |

**`raw/outcomes.csv`**: 30,320 rows, one per payment.

| Field | Meaning | Defects to handle |
|---|---|---|
| transaction_id | Payment key | 35 duplicate rows, 25 rows with no matching payment |
| confirmed_fraud | 1 if confirmed as of Oct 28, 2026 | Understated for payments after June 30 |
| loss_amount | US dollars lost after recoveries | None |
| chargeback_date | Dispute date, if any | Some disputes are not fraud |

**`processed/payments_matured.csv`**: the 20,000 cleaned, matured payments used in the analysis.

The generator also plants a rise in account-takeover fraud from May. That is why performance falls in the later period.
