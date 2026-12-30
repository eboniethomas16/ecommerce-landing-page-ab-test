# Week 2: Building and orchestrating a data pipeline

This starter extends the existing Maven Analytics A/B test project. **Keep your Week 1 files** and add `pipeline.py`, `transforms.py`, `tests/test_transforms.py`, and `requirements-week2.txt` to the project's root. Ensure the three input CSVs are in `data/raw/`.

## Requirements

- Python 3.11+ (needed by current Prefect 3)
- An activated virtual environment

## Folder structure

```text
ab_test_week1/
├── pipeline.py
├── transforms.py
├── requirements-week2.txt
├── tests/
│   └── test_transforms.py
└── data/
    ├── raw/
    │   ├── website_sessions.csv
    │   ├── website_pageviews.csv
    │   └── orders.csv
    └── processed/  # Created on first run
```

## PowerShell commands

From your existing project root, with your virtual environment active:

```powershell
python --version
python -m pip install -r requirements-week2.txt
python -m pytest -v
python -m ruff check .
python -m ruff format .
python pipeline.py
```

The flow writes:

- `data/processed/ab_session_facts.csv`: one row per eligible test session
- `data/processed/ab_landing_page_summary.csv`: sessions, bounced sessions, conversions and rates by page
- `data/processed/ab_effect_estimate.csv`: estimated bounce-rate reduction and normal-approximation 95% CI

## Prefect monitoring and scheduling (optional)

PowerShell window A:

```powershell
prefect server start
```

PowerShell window B, same activated virtual environment and project folder:

```powershell
prefect config set PREFECT_API_URL="http://127.0.0.1:4200/api"
python pipeline.py
python pipeline.py --serve
```

Open `http://127.0.0.1:4200` to see runs, task states and logs. `--serve` registers a daily 09:00 cron deployment and stays active while the process runs. It requires the Prefect server and the machine to remain running; the time zone follows your scheduler configuration. As the source CSVs are historical, the schedule is only for practicing orchestration, not for fresh-data ingestion.

## Important experiment assumptions

- Target only `gsearch` / `nonbrand` traffic and `/home` vs `/lander-1`.
- Start at the session that generated the first `/lander-1` pageview; end before `2012-07-28`.
- Each session's first pageview is its landing page; a single pageview is a bounce.
- A session is counted as converted if it has at least one order.
- The normal-approximation confidence interval should be compared with the method used in your Week 1 notebook; exact values may differ if its test window or statistical method differs.
- Confirm the outputs reproduce your original Week 1 analysis before using the results in Power BI.

## Week 2 checkpoint

1. Test suite passes.
2. Ruff check passes and formatting is clean (`python -m ruff format --check .`).
3. Pipeline completes using original Maven CSV files.
4. Running again produces identical data (idempotency).
5. Removing a required input column produces a clear failure.
6. Task runs and failures can be viewed in Prefect.
7. GitHub README explains architecture, assumptions, execution commands and output data.
