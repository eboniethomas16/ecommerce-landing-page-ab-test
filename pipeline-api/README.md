# Week 1: pytest + Ruff for the Maven landing-page A/B test

This scaffold is based on the uploaded `Landing Page AB Page.ipynb`.

**What changed:** Statistical and data-preparation logic was extracted into
`ab_test.py` so it can be tested independently of Jupyter execution order.
The original notebook is preserved unchanged for comparison. A smaller
`Week1_Refactored_AB_Test.ipynb` calls the tested functions.

## Project files

```
ab_test_week1/
├── ab_test.py                       # reusable business logic
├── tests/test_ab_test.py            # synthetic pytest tests
├── pyproject.toml                   # pytest / Ruff settings
├── requirements-dev.txt            # project and dev dependencies
├── Week1_Refactored_AB_Test.ipynb   # example notebook calling the functions
├── Landing Page AB Page.ipynb       # your original notebook (unchanged)
├── data/README.md                   # where to put Maven CSVs
└── processed_data/                  # output folder
```

## 1. Install on Windows in PowerShell

From the project folder:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

You do **not** need to activate the environment. Instead you can invoke
its Python executable directly. To use it in Jupyter, select the `.venv`
kernel in VS Code / Jupyter.

## 2. Run tests (they need no CSVs)

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

Change `result["total_pageviews"] == 1` to `== 2` in `ab_test.py` temporarily
and rerun tests. You should see a failure. Restore `== 1` and rerun;
this demonstrates that the tests detect a real bug.

For one test:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_ab_test.py::test_session_summary_counts_bounces_and_avoids_partial_old_sessions -v
```

## 3. Ruff checks and auto-fixes

```powershell
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\ruff.exe format --check .
.\.venv\Scripts\ruff.exe check --fix .
.\.venv\Scripts\ruff.exe format .
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\ruff.exe format --check .
.\.venv\Scripts\python.exe -m pytest -v
```

The two `--check` commands inspect without modifying files. `check --fix`
fixes safe lint violations, and `format` rewrites file formatting.

**Important:** `pyproject.toml` excludes the **unmodified legacy notebook**
from Ruff. The new notebook and Python files are in scope. To include the
legacy notebook later, remove its name from `extend-exclude`, then fix
any issues Ruff reports. This avoids altering your original work during
Week 1.

## 4. Use the refactored notebook

1. Copy your Maven CSVs into `data/`.
2. Open `Week1_Refactored_AB_Test.ipynb` from the project directory.
3. Select the `.venv` Python environment / kernel and run all cells.
4. Inspect the bounce-rate table and confidence interval.

This new notebook reproduces the core bounce-rate and CI analysis and
exports a compact session-level CSV plus summary/statistics CSVs.
For the additional order/conversion attributes in your existing Power BI
export, keep using the original notebook until you refactor that portion.

## 5. Week 1 checkpoint

- [ ] Tests pass (`python -m pytest -v`).
- [ ] Lint passes (`ruff check .`).
- [ ] Format check passes (`ruff format --check .`).
- [ ] You can explain which test protects date boundaries, bounce counts,
      test eligibility, and the confidence interval.
- [ ] Commit changes to GitHub with a README describing the checks.

The original notebook reports: first `/lander-1` pageview 23504, 4,577
sessions, a 58.34% vs 53.24% bounce rate and a 95% CI of 2.22 to 7.97
percentage points for the difference. Those are **reference results from
notebook outputs**, not automated integration-test assertions because the
raw CSV files were not supplied with the notebook. When you add the CSVs,
compare the refactored run against these values and investigate differences.

### Why the eligible-session definition changed slightly

The notebook filters pageviews using `website_pageview_id >= 23504` and
then groups by session. That can keep only the *later* pageviews of a
session that started before the experiment. The extracted function instead
checks whether the **first pageview of the whole session** is at or after
the test start. This avoids a misleading bounce count for such sessions.
Validate experiment allocation and time boundaries against the Maven
brief before using it for a business decision.
