# Week 3 — Creating APIs with FastAPI

Add these files to the *existing* `ab_test_week1` project. Keep your original
`src/`, `tests/`, `pyproject.toml`, and `.venv` files. The starter files do not
replace your Week 1 or Week 2 code.

## Folder layout

```text
ab_test_week1/
├── .venv/                 # Existing Python environment (do not copy)
├── app/
│   ├── __init__.py
│   └── main.py
├── data/
│   └── experiment_metrics.json
├── tests/
│   ├── test_ab_test.py     # Existing, if present
│   └── test_api.py         # New for Week 3
├── pyproject.toml          # Existing, if present
└── requirements-week3.txt
```

## PowerShell commands

Open a terminal in VS Code, from your existing project root.

```powershell
cd "C:\Users\einob\OneDrive - King's College London\Documents\Data Analysis Practice\Maven+Fuzzy+Factory\ab_test_week1_starter\ab_test_week1"
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-week3.txt
python -m uvicorn app.main:app --reload
```

Visit http://127.0.0.1:8000/docs . Keep the server running in that terminal.

In a *second* PowerShell terminal, from the same folder with `.venv`
activated:

```powershell
python -m pytest tests/test_api.py -v
python -m ruff check app tests/test_api.py
python -m ruff format --check app tests/test_api.py
```

To auto-fix linting and formatting where possible:

```powershell
python -m ruff check app tests/test_api.py --fix
python -m ruff format app tests/test_api.py
```

To test the API from PowerShell:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
Invoke-RestMethod http://127.0.0.1:8000/metrics
Invoke-RestMethod http://127.0.0.1:8000/experiments
```

## Endpoints

- `GET /health`: HTTP 200, `{"status": "ok"}`.
- `GET /metrics`: HTTP 200, the current saved A/B-test metrics.
- `GET /experiments`: HTTP 200, a list containing the Home vs /lander-1 test.
- `POST /ask`: validates a `{"question": "..."}` body but deliberately
  returns HTTP 501 until the LLM integration week.
- Invalid POST bodies: HTTP 422.
- Metrics file missing/invalid: HTTP 503.

## Important note about the data

`data/experiment_metrics.json` is a **snapshot** of the numerical
results you supplied from Week 2 (not a live pipeline execution). The exact
date/campaign/landing-page labels should be checked against your pipeline.
As a follow-on exercise, modify the Week 2 pipeline to export this JSON every
time it runs. You can point the API to a different pipeline-generated file
using the `AB_TEST_METRICS_PATH` environment variable.

## Checkpoint

1. Launch the app; visit `/docs`.
2. Use Try it out on all endpoints.
3. Verify `/metrics` has 5.098677049 pp change and CI
   2.224830738–7.972523361 pp.
4. `POST /ask` with an empty string should return 422.
5. `POST /ask` with a valid question should return 501.
6. Run pytest and Ruff with passing results.
