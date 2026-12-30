#!/usr/bin/env bash
# Rebuild everything from the seed: data, notebook, dashboard, validation.
set -euo pipefail
cd "$(dirname "$0")"
python src/generate_data.py
jupyter nbconvert --to notebook --execute --inplace notebooks/fraud_alert_analysis.ipynb
python src/build_dashboard.py
python src/validate.py
