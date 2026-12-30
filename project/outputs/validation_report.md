# Independent validation

Standard-library recount from the raw CSVs, compared with the case reference figures and the notebook exports.

| Check | Independent result | Expected | Status |
|---|---:|---:|---|
| Matured payments | 20000 | 20000 | PASS |
| Confirmed frauds | 200 | 200 | PASS |
| Alerts at 70 | 400 | 400 | PASS |
| True positives | 150 | 150 | PASS |
| False positives | 250 | 250 | PASS |
| False negatives | 50 | 50 | PASS |
| True negatives | 19550 | 19550 | PASS |
| Precision % | 37.5 | 37.5 | PASS |
| Recall % | 75.0 | 75.0 | PASS |
| False-positive rate % | 1.26 | 1.26 | PASS |
| Accuracy % | 98.5 | 98.5 | PASS |
| Stored ALERT decisions | 400 | 400 | PASS |
| Loss never exceeds amount | 0 | 0 | PASS |
| Loss on legitimate payments | 0.0 | 0 | PASS |
| Dashboard payments | 20000 | 20000 | PASS |
| Dashboard frauds | 200 | 200 | PASS |
| Dashboard loss $ | 50890.51 | 50890.51 | PASS |
| Dashboard false alerts, 50 to 95 | 46 values | 46 values | PASS |
| Dashboard May-Jun frauds | 63 | 63 | PASS |
| Dashboard May-Jun alerts by score | 142 | 142 | PASS |
| Notebook TP/FP/FN/TN at 50 | (181, 1390, 19, 18410) | (181, 1390, 19, 18410) | PASS |
| Notebook cost at 50 | 44578.6 | 44578.6 | PASS |
| Notebook TP/FP/FN/TN at 60 | (168, 642, 32, 19158) | (168, 642, 32, 19158) | PASS |
| Notebook cost at 60 | 32794.7 | 32794.7 | PASS |
| Notebook TP/FP/FN/TN at 70 | (150, 250, 50, 19550) | (150, 250, 50, 19550) | PASS |
| Notebook cost at 70 | 27657.6 | 27657.6 | PASS |
| Notebook TP/FP/FN/TN at 74 | (143, 148, 57, 19652) | (143, 148, 57, 19652) | PASS |
| Notebook cost at 74 | 27343.5 | 27343.5 | PASS |
| Notebook TP/FP/FN/TN at 80 | (127, 57, 73, 19743) | (127, 57, 73, 19743) | PASS |
| Notebook cost at 80 | 28534.9 | 28534.9 | PASS |
| Notebook TP/FP/FN/TN at 95 | (58, 3, 142, 19797) | (58, 3, 142, 19797) | PASS |
| Notebook cost at 95 | 43210.2 | 43210.2 | PASS |

32 of 32 checks passed.
